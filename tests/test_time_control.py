import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.gamepad import Gamepads,ControllerPad,PadSnapshot
from jumpingjack.input_bindings import Bindings
from jumpingjack.main import Game,STEP
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.time_control import HISTORY_SECONDS,SAMPLE_TIME
from tests.test_gamepad import _FakeController


class TemporalChordTests(unittest.TestCase):
    def test_requires_guide_and_real_dpad_on_same_device(self):
        raw=_FakeController();other=_FakeController();pads=Gamepads(False)
        other.id=8;pads.devices={7:ControllerPad(raw),8:ControllerPad(other)}
        pads.bindings=Bindings()
        raw.buttons[pg.CONTROLLER_BUTTON_DPAD_LEFT]=True
        self.assertEqual(pads.poll().time_direction,0)
        other.buttons[pg.CONTROLLER_BUTTON_GUIDE]=True
        self.assertEqual(pads.poll().time_direction,0)
        raw.buttons[pg.CONTROLLER_BUTTON_GUIDE]=True
        sample=pads.poll()
        self.assertEqual(sample.time_direction,-1);self.assertEqual(sample.axis,0)
        raw.buttons[pg.CONTROLLER_BUTTON_DPAD_LEFT]=False
        raw.axes[pg.CONTROLLER_AXIS_LEFTX]=-32767
        self.assertEqual(pads.poll().time_direction,0)
        raw.axes[pg.CONTROLLER_AXIS_LEFTX]=0
        raw.buttons[pg.CONTROLLER_BUTTON_DPAD_RIGHT]=True
        self.assertEqual(pads.poll().time_direction,1)
        raw.buttons[pg.CONTROLLER_BUTTON_GUIDE]=False
        self.assertEqual(pads.poll().time_direction,0)

    def test_chord_consumes_remapped_buttons_but_keeps_jump(self):
        raw=_FakeController();pads=Gamepads(False);pads.devices={7:ControllerPad(raw)}
        pads.bindings=Bindings();pads.bindings.data['pad']['restart']=['b:5']
        pads.bindings.data['pad']['fire']=['b:14']
        for button in (pg.CONTROLLER_BUTTON_GUIDE,pg.CONTROLLER_BUTTON_DPAD_RIGHT,pg.CONTROLLER_BUTTON_A):raw.buttons[button]=True
        sample=pads.poll()
        self.assertEqual(sample.time_direction,1);self.assertTrue(sample.jump_pressed)
        self.assertFalse(sample.back_pressed);self.assertFalse(sample.fire_pressed)
        self.assertEqual(sample.axis,0)
        raw.alive=False
        self.assertEqual(pads.poll().time_direction,0)


class TimeControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        self.g.new_game();self.g.state='play';self.g.pad=PadSnapshot();self.g.invuln=100.

    def record(self):self.g.timeline.record(self.g,SAMPLE_TIME)

    def rewind_one(self):
        self.g.pad=PadSnapshot(time_direction=-1)
        self.g.advance_simulation(SAMPLE_TIME/3)

    def test_rewinds_actors_camera_pickups_energy_score_and_rng(self):
        g=self.g;g.taken={0};g.score=123;g.energy.value=42;g.cam=27;self.record()
        expected=capture(g);rng=g.rng.getstate();actor_x=g.beetle_motions[0].x
        g.hero.x=600;g.score=789;g.taken={0,1};g.energy.value=7;g.cam=300
        g.beetle_motions[0].x+=20;g.rng.random();self.record();self.rewind_one()
        self.assertEqual(g.hero.x,expected['hero']['x']);self.assertEqual(g.score,123)
        self.assertEqual(g.taken,{0});self.assertEqual(g.energy.value,42);self.assertEqual(g.cam,27)
        self.assertEqual(g.beetle_motions[0].x,actor_x);self.assertEqual(g.rng.getstate(),rng)
        self.assertTrue(g.time_assisted)

    def test_keeps_geometry_art_and_animation_identity_without_mutating_history(self):
        g=self.g;p=g.platforms[0];g.hero.drop_support=p
        g.hero_animation.hero=g.hero;g.hero_animation.solar=g.solar;g.hero_animation.rest=g.rest
        effect,impact=g.solar.effect,g.solar.impact
        self.record();g.hero.x+=100;self.record();self.rewind_one()
        self.assertIs(g.hero.drop_support,p);self.assertIs(g.hero_animation.hero,g.hero)
        self.assertIs(g.hero_animation.solar,g.solar);self.assertIs(g.hero_animation.rest,g.rest)
        self.assertIs(g.solar.effect,effect);self.assertIs(g.solar.impact,impact)
        old=g.timeline.frames[-1][0]['hero'].x;g.hero.x+=17
        self.assertEqual(g.timeline.frames[-1][0]['hero'].x,old)
        self.assertIs(g.obelisk,g.obelisks[0])

    def test_rewinds_death_and_last_life_before_gameover_acknowledgement(self):
        g=self.g;g.lives=1;self.record()
        g.kill_hero(pit=True);self.record();g.state='game_over'
        self.rewind_one()
        self.assertEqual(g.state,'play');self.assertEqual(g.lives,1)
        self.assertFalse(g.hero_death.active)

    def test_fast_forward_uses_three_times_as_many_fixed_steps_and_release_is_normal(self):
        g=self.g;steps=[]
        with patch.object(g,'update',side_effect=lambda dt,*a,**kw:steps.append(dt)):
            g.pad=PadSnapshot(time_direction=1);g.advance_simulation(STEP*4)
            self.assertEqual(len(steps),12);self.assertTrue(all(dt==STEP for dt in steps))
            g.pad=PadSnapshot();g.advance_simulation(STEP*4)
            self.assertEqual(len(steps),16);self.assertEqual(g.timeline.mode,0)
        self.assertTrue(g.time_assisted)

    def test_fast_forward_retains_jump_and_rewind_cannot_confirm_or_restart(self):
        g=self.g
        g.handle_pad(PadSnapshot(time_direction=1,jump_pressed=True,jump_held=True))
        self.assertTrue(g.pending_jump)
        g.state='game_over'
        with patch.object(g,'continue_or_restart') as restart:
            g.handle_pad(PadSnapshot(time_direction=-1,jump_pressed=True,confirm_pressed=True,back_pressed=True))
        restart.assert_not_called();self.assertFalse(g.pending_jump)

    def test_history_is_bounded_and_future_is_discarded(self):
        g=self.g
        for index in range(600):g.score=index;self.record()
        self.assertLessEqual(g.timeline.available,HISTORY_SECONDS)
        self.assertEqual(len(g.timeline.frames),451)
        self.rewind_one();score=g.score
        g.pad=PadSnapshot();g.timeline.set_mode(g,0);g.score=1;self.record()
        self.rewind_one();self.assertEqual(g.score,score)

    def test_bosses_restore_health_guard_projectiles_minions_and_breakables(self):
        g=self.g
        for level in (4,8,12,16,20):
            with self.subTest(level=level):
                g.start_level(level);g.state='play';g.enter_sobek()
                g.invuln=100.;seen_minion=False;seen_attack=False
                for _ in range(3600):
                    g.update(STEP,0,False,False)
                    boss=g.sobek
                    seen_minion=seen_minion or any(e is not None for e in
                        [boss.minion,getattr(boss,'vulture',None),*getattr(boss,'gyros',[]),*getattr(boss,'scorpions',[])])
                    seen_attack=seen_attack or bool(boss.bolts) or level in (16,20) and boss.state=='volley'
                    if seen_minion and (seen_attack or level==12):break
                self.assertTrue(seen_minion)
                if level!=12:self.assertTrue(seen_attack)
                g.sobek.hp=5;g.sobek.guard='high';self.record()
                expected=copy.deepcopy(g.sobek.document())
                g.sobek.hp=2;g.sobek.guard='low';g.sobek.clock+=2
                if g.vases:g.vases[0].broken=True
                self.record();self.rewind_one()
                self.assertEqual(g.sobek.document(),expected)
                if g.vases:self.assertFalse(g.vases[0].broken)
                g.draw(present=False)

    def test_save_reload_and_earlier_clean_slot_keep_exclusion_for_this_run(self):
        g=self.g;clean=capture(g)
        g.pad=PadSnapshot(time_direction=1);g.advance_simulation(STEP)
        assisted=capture(g);self.assertTrue(validate(assisted)['time_assisted'])
        restore(g,clean);self.assertTrue(g.time_assisted)
        g.new_game();restore(g,assisted);self.assertTrue(g.time_assisted)
        self.assertEqual(len(g.timeline.frames),0)
        g.new_game();self.assertFalse(g.time_assisted)
        legacy=copy.deepcopy(clean);legacy.pop('time_assisted')
        self.assertFalse(validate(legacy)['time_assisted'])
        for bad in (1,'yes',None):
            invalid=copy.deepcopy(clean);invalid['time_assisted']=bad
            with self.assertRaises(ValueError):validate(invalid)

    def test_assisted_run_cannot_enter_or_submit_high_scores(self):
        g=self.g;g.time_assisted=True;g.state='game_over';g.score=10000
        with patch.object(g.high_scores,'qualifies') as qualifies:g.continue_or_restart()
        qualifies.assert_not_called()
        g.time_assisted=True;g.pending_high_score=dict(score=10000)
        with patch.object(g.high_scores,'submit') as submit:g.submit_high_score()
        submit.assert_not_called()

    def test_history_and_exclusion_are_independent_between_hotseat_players(self):
        g=self.g;g.new_game(2);g.state='play'
        clean_session=capture(g)
        first=g.run_id;self.record();g.pad=PadSnapshot(time_direction=1);g.advance_simulation(STEP)
        g.hotseat.next_turn(g);self.assertFalse(g.time_assisted)
        self.assertNotEqual(first,g.run_id);self.assertFalse(g.timeline.frames)
        g.hotseat.next_turn(g);self.assertEqual(first,g.run_id);self.assertTrue(g.time_assisted)
        saved=capture(g);validate(saved)
        # Loading an earlier session must also mark an assisted inactive run
        # before the other player saves it again.
        clean_session['hotseat']['active']=1
        older=copy.deepcopy(clean_session['hotseat']['runs'][1])
        older['hotseat']=clean_session['hotseat']
        restore(g,older)
        self.assertFalse(g.time_assisted)
        stored=capture(g);validate(stored)
        self.assertTrue(stored['hotseat']['runs'][0]['time_assisted'])

    def test_level_arena_and_menu_boundaries_disable_time_controls(self):
        g=self.g;self.record();g.start_level(4);self.assertFalse(g.timeline.frames)
        self.record();g.enter_sobek();self.assertFalse(g.timeline.frames)
        for state in ('pause','title','handoff','initials','travel','controls'):
            g.state=state;g.pad=PadSnapshot(time_direction=-1)
            self.assertEqual(g.timeline.requested_mode(g),0)
        g.state='play';g.is_attract=True
        try:
            self.assertEqual(g.timeline.requested_mode(g),0)
            self.record();self.assertFalse(g.timeline.frames)
        finally:g.is_attract=False
