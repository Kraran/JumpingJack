import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import random
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.attract import AttractMode,IDLE_TIME,LEVEL_TIME,FADE_TIME,SEQUENCE_FADE_TIME,SEQUENCES,Pilot,BossPilot,input_event,startup_menu
from jumpingjack.gamepad import PadSnapshot
from jumpingjack.savegame import capture


class AttractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.private=tempfile.TemporaryDirectory(prefix='jj-attract-tests-');p=Path(cls.private.name)
        cls.g=Game(True,settings_path=p/'settings',saves_path=p/'saves',highscores_path=p/'scores')
    @classmethod
    def tearDownClass(cls):cls.g.close();cls.private.cleanup()
    def setUp(self):
        g=self.g;g.attract.wake();g.new_game();g.enter_menu('title')
        g.menu.origin='title';g.score_origin='title';g.attract=AttractMode(g,random.Random(14))

    def test_starts_after_twelve_seconds_and_switches_every_twelve_without_repeating(self):
        mode=self.g.attract
        self.assertEqual(IDLE_TIME,12.)
        mode.update(10);self.assertFalse(mode.active)
        mode.update(1.99);self.assertFalse(mode.active)
        mode.update(.01);self.assertTrue(mode.active);first=mode.selection
        self.assertEqual(mode.transition,'enter-out')
        mode.update(FADE_TIME);mode.update(FADE_TIME)
        mode.update(LEVEL_TIME-.01);self.assertEqual(mode.selection,first)
        mode.update(.01);self.assertEqual(mode.selection,first)
        self.assertEqual(mode.transition,'switch-out')
        mode.update(SEQUENCE_FADE_TIME);self.assertNotEqual(mode.selection,first)
        mode.update(SEQUENCE_FADE_TIME)
        self.assertEqual(mode.elapsed,0)

    def test_demo_choices_stay_in_one_world_and_exclude_only_the_immediate_predecessor(self):
        self.assertEqual(len(SEQUENCES),25);self.assertEqual(len(set(SEQUENCES)),25)
        self.assertEqual({i for kind,i in SEQUENCES if kind=='level'},set(range(1,21)))
        self.assertEqual({i for kind,i in SEQUENCES if kind=='boss'},{4,8,12,16,20})
        a=('level',4);b=('boss',4);pools=[]
        def choose(pool):
            pools.append(tuple(pool));return (a,b,a)[len(pools)-1]
        mode=self.g.attract
        with patch.object(mode.rng,'choice',side_effect=choose):
            mode.start();self.assertEqual(mode.selection,a);self.assertIsNone(mode.scene.sobek)
            mode.next_level();self.assertEqual(mode.selection,b);self.assertIsNotNone(mode.scene.sobek)
            mode.next_level();self.assertEqual(mode.selection,a);self.assertIsNone(mode.scene.sobek)
        # One world per passage: its four levels and its boss.
        self.assertEqual([len(pool) for pool in pools],[5,4,4])
        self.assertTrue(all(i in range(1,5) for pool in pools for kind,i in pool))
        self.assertNotIn(a,pools[1]);self.assertNotIn(b,pools[2]);self.assertIn(a,pools[2])

    def test_all_twenty_five_scenes_start_and_are_independent_of_live_run(self):
        g=self.g;g.start_players(2);g.enter_menu('title');before=copy.deepcopy(capture(g))
        mode=g.attract;mode.start()
        for choice in SEQUENCES:
            mode.show_selection(choice);scene=mode.scene
            self.assertEqual(scene.level_id,choice[1]);self.assertEqual(scene.cheats,[])
            if choice[0]=='boss':
                self.assertIsNotNone(scene.sobek);self.assertIsInstance(mode.pilot,BossPilot)
                scene.sobek.hp-=1
            else:self.assertIsNone(scene.sobek);self.assertIsInstance(mode.pilot,Pilot)
            mode.update(1/60)
            self.assertEqual(capture(g),before,choice)

    def test_finished_sequence_draws_another_and_wake_does_not_forget_last_choice(self):
        mode=self.g.attract;mode.start();first=mode.selection;mode.scene.state='game_over'
        mode.update(1/60);mode.update(SEQUENCE_FADE_TIME);self.assertNotEqual(mode.selection,first)
        last=mode.selection;mode.wake();mode.start();self.assertNotEqual(mode.selection,last)

    def test_boss_pilot_centres_before_turning_to_fire_at_the_boss(self):
        from jumpingjack.main import Hero
        mode=self.g.attract;mode.start();mode.show_selection(('boss',4));scene=mode.scene
        scene.sobek.state='idle';scene.sobek.guard='low'
        scene.hero=Hero(285,385);scene.hero.grounded=True;scene.hero.vx=-80;scene.hero.face=-1
        axis,held,jump,fire,down=mode.pilot.controls(scene)
        self.assertEqual(axis,-1);self.assertFalse(fire)
        scene.hero.x=166;scene.hero.vx=0
        self.assertEqual(mode.pilot.controls(scene)[0],1)
        scene.hero.face=1
        axis,held,jump,fire,down=mode.pilot.controls(scene)
        self.assertEqual(axis,0);self.assertTrue(fire)

    def test_only_startup_menus_can_start_demo_never_pause_or_its_submenus(self):
        g=self.g
        for origin in ('title','pause'):
            g.menu.origin=origin
            for page in ('settings','controls','languages','bezels','load'):
                g.state=page;self.assertEqual(startup_menu(g),origin=='title')
        for page in ('pause','save','overwrite','load_confirm','handoff','matchover','initials','play','win','game_over'):
            g.state=page;g.attract.update(30);self.assertFalse(g.attract.active,page)
        g.state='highscores';g.score_origin='game_over';g.attract.update(30);self.assertFalse(g.attract.active)
        g.state='title';g.attract.start();g.state='pause';g.attract.update(.1);self.assertFalse(g.attract.active)

    def test_demo_does_not_modify_live_hotseat_run_or_menu_and_input_is_consumed(self):
        g=self.g;g.start_players(2);g.score=1234;g.energy.value=41;g.enter_menu('title')
        before=copy.deepcopy(capture(g));energy=g.energy;solar=g.solar;animation=g.hero_animation
        selected=g.menu.selected.copy();g.attract.update(IDLE_TIME)
        self.assertIsNot(g.attract.scene.energy,g.energy);self.assertIsNot(g.attract.scene.hero_animation,g.hero_animation)
        for _ in range(60):g.attract.update(1/60)
        self.assertEqual(capture(g),before);self.assertEqual(g.menu.selected,selected)
        g.handle_pad(PadSnapshot(confirm_pressed=True,jump_held=True))
        self.assertEqual(g.attract.transition,'exit-out')
        g.attract.update(FADE_TIME);g.attract.update(FADE_TIME)
        self.assertFalse(g.attract.active);self.assertEqual(g.state,'title')
        self.assertIs(g.energy,energy);self.assertIs(g.solar,solar);self.assertIs(g.hero_animation,animation)

    def test_mouse_keyboard_and_controller_events_wake_without_opening_menu_items(self):
        g=self.g
        for event in (pg.event.Event(pg.KEYDOWN,key=pg.K_RETURN,unicode='\r'),
                      pg.event.Event(pg.MOUSEMOTION,pos=(500,500),rel=(2,0),buttons=(0,0,0)),
                      pg.event.Event(pg.MOUSEBUTTONDOWN,pos=(400,480),button=1),
                      pg.event.Event(pg.MOUSEWHEEL,x=0,y=1)):
            g.attract.start()
            with patch.object(g,'close'),patch.object(g.pacer,'wait'),patch('jumpingjack.main.pg.event.get',return_value=[event]),\
                 patch.object(g.gamepads,'poll',return_value=PadSnapshot()):g.run(frames=1)
            self.assertTrue(g.attract.transition.startswith('exit-'))
            g.attract.update(FADE_TIME);g.attract.update(FADE_TIME)
            self.assertFalse(g.attract.active);self.assertEqual(g.state,'title')
        self.assertFalse(input_event(pg.event.Event(pg.MOUSEMOTION,rel=(0,0))))

    def test_input_resets_idle_and_unfocused_window_never_starts_demo(self):
        mode=self.g.attract;mode.update(9);mode.update(.5,activity=True);self.assertEqual(mode.idle,0)
        mode.update(9);self.assertFalse(mode.active)
        mode.focused=False;mode.update(20);self.assertFalse(mode.active)

    def test_entry_and_exit_pass_through_black_and_audio_follows_the_fade(self):
        g=self.g;mode=g.attract;g.menu.selected['title']=4
        mode.start(fade=True);initial=(mode.scene.hero.x,mode.scene.hero.y,mode.scene.elapsed)
        mode.update(FADE_TIME/2)
        self.assertAlmostEqual(mode.opacity,.5)
        self.assertAlmostEqual(g.menu_music.mix_gain,.5)
        self.assertAlmostEqual(g.spatial_audio.gain,.5)
        mode.update(FADE_TIME/2);self.assertEqual(mode.opacity,1.)
        self.assertEqual(mode.transition,'enter-in')
        g.draw(present=False)
        self.assertEqual(pg.transform.average_color(g.capture())[:3],(0,0,0))
        self.assertEqual(initial,(mode.scene.hero.x,mode.scene.hero.y,mode.scene.elapsed))
        mode.update(FADE_TIME);self.assertIsNone(mode.transition)
        self.assertEqual(mode.opacity,0.);self.assertEqual(g.menu_music.mix_gain,1.)
        mode.wake(fade=True);mode.update(FADE_TIME)
        self.assertEqual(mode.transition,'exit-in');self.assertEqual(mode.opacity,1.)
        g.draw(present=False)
        self.assertEqual(pg.transform.average_color(g.capture())[:3],(0,0,0))
        mode.update(FADE_TIME);self.assertFalse(mode.active)
        self.assertEqual(g.menu.selected['title'],4);self.assertEqual(g.spatial_audio.gain,1.)

    def test_interrupting_entry_reverses_without_flashing_or_restarting_on_input(self):
        mode=self.g.attract;mode.start(fade=True);mode.update(.1)
        opacity=mode.opacity;mode.wake(fade=True)
        self.assertEqual(mode.transition,'exit-in');self.assertEqual(mode.opacity,opacity)
        mode.update(.05,activity=True);self.assertLess(mode.opacity,opacity)
        mode.update(.1,activity=True);self.assertFalse(mode.active)
        mode.update(100,activity=True);self.assertFalse(mode.active);self.assertEqual(mode.idle,0.)
        mode.update(0);self.assertFalse(mode.input_blocked)

    def test_held_controller_confirm_cannot_activate_a_menu_after_exit(self):
        g=self.g;mode=g.attract;g.menu.selected['title']=0;mode.start()
        held=PadSnapshot(confirm_pressed=True,confirm_held=True,jump_held=True)
        g.handle_pad(held);mode.update(FADE_TIME);mode.update(FADE_TIME)
        self.assertFalse(mode.active)
        for _ in range(3):g.handle_pad(held);mode.update(.1,activity=True)
        self.assertEqual(g.state,'title');self.assertEqual(g.menu.selected['title'],0)
        mode.update(0);g.handle_pad(PadSnapshot())
        g.handle_pad(PadSnapshot(confirm_pressed=True))
        self.assertEqual(g.state,'players')
