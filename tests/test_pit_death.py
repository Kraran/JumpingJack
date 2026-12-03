import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,Hero,STEP
from support import finish_respawn
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.hero_death import PIT_DURATION
from array import array
import math


class PitDeathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()

    def test_fall_scream_has_fade_and_short_audible_reverb_tail(self):
        g=self.g;sound=g.sounds['pit_death']
        self.assertAlmostEqual(sound.get_length(),PIT_DURATION+.25,delta=.003)
        samples=array('h',sound.get_raw());rate,_,channels=pg.mixer.get_init()
        def rms(start,end):
            window=samples[round(start*rate)*channels:round(end*rate)*channels]
            return math.sqrt(sum(v*v for v in window)/len(window))
        self.assertGreater(rms(PIT_DURATION,.9),.5)
        self.assertLess(rms(.65,.75),rms(.05,.20)*.35)
        self.assertLess(max(abs(v) for v in samples[-128:]),64)

    def test_fall_sounds_once_at_start_for_both_directions_and_last_life(self):
        g=self.g;g.sound_on=True
        for lives in (1,3):
            for face in (-1,1):
                events=[]
                def hear(name,x=None,events=events):
                    if name=='pit_death':events.append(g.hero_death.elapsed)
                with patch.object(g,'sound',side_effect=hear):
                    self.collide(lives=lives,face=face);finish_respawn(g)
                self.assertEqual(events,[0.])

    def test_fall_volume_mute_and_saved_death_do_not_retrigger(self):
        g=self.g;g.settings.sound_volume=40;g.apply_sound_volume()
        self.assertAlmostEqual(g.sounds['pit_death'].get_volume(),.4,delta=.01)
        g.sound_on=False
        with patch.object(g.spatial_audio,'play') as play:
            self.collide();play.assert_not_called()
        g.sound_on=True;g.settings.sound_volume=100;g.apply_sound_volume()
        self.collide()
        for _ in range(24):g.update(STEP,0,False,False)
        saved=capture(g)
        with patch.object(g,'sound') as sound:
            restore(g,saved);g.update(STEP,0,False,False)
        self.assertNotIn('pit_death',[c.args[0] for c in sound.call_args_list])

    def collide(self,lives=3,face=1):
        g=self.g;g.new_game();g.start_level(3);g.state='play';g.lives=lives
        g.hero=Hero(1800.,600.);g.hero.vy=140.;g.hero.face=face;g.invuln=100
        for _ in range(80):
            g.update(STEP,0,False,False)
            if g.hero_death.active:break
        self.assertTrue(g.hero_death.active);self.assertEqual(g.hero_death.kind,'pit')
        self.assertLess(g.hero.y,640);self.assertFalse(g.resurrection.active)

    def test_visible_early_transition_continues_fall_and_locks_commands(self):
        g=self.g
        for face in (-1,1):
            self.collide(face=face);x,y=g.hero.x,g.hero.y;cam=g.cam
            for _ in range(30):g.update(STEP,1,True,True,fire=True,down=True)
            self.assertEqual(g.hero.x,x);self.assertGreater(g.hero.y,y);self.assertEqual(g.cam,cam)
            self.assertFalse(g.solar.active);self.assertFalse(g.hero.floating)
            self.assertEqual((g.lives,g.deaths),(2,1))
            finish_respawn(g);self.assertEqual((g.lives,g.deaths,g.state,g.energy.value),(2,1,'play',60))
        from jumpingjack import tower_level
        g.new_game();g.start_level(4);g.state='play'
        g.hero=Hero(400,tower_level.BASE_Y+3);g.hero.vy=140
        g.update(STEP,0,False,False);self.assertEqual(g.hero_death.kind,'pit')
        g.prev_cam_y=g.cam_y-5
        g.update(STEP,0,False,False)
        self.assertEqual(g.prev_cam_y,g.cam_y)
        finish_respawn(g)

    def test_last_life_waits_and_rumbles_until_hero_disappears(self):
        g=self.g
        with patch.object(g.gamepads,'rumble') as rumble:
            self.collide(lives=1);rumble.assert_called_once_with('death',duration=750)
            self.assertEqual(g.state,'play')
            finish_respawn(g);self.assertEqual(g.state,'game_over')
            self.assertAlmostEqual(g.hero_death.elapsed,.75)
            self.assertGreater(g.hero.y,720);self.assertEqual(rumble.call_args.args,('game_over',))

    def test_pause_save_restore_keep_the_panic_timeline(self):
        g=self.g;self.collide()
        for _ in range(25):g.update(STEP,0,False,False)
        g.enter_menu('pause');data=copy.deepcopy(capture(g))
        for _ in range(10):g.update(STEP,1,True,True)
        self.assertEqual(capture(g),data);restore(g,data);self.assertEqual(capture(g),data)
        bad=copy.deepcopy(data);bad['hero_death']['elapsed']=.8
        with self.assertRaises(ValueError):validate(bad)
        with patch.object(g.gamepads,'rumble') as rumble:
            g.resume_from_menu();self.assertEqual(rumble.call_args.args,('death',))
            self.assertLess(rumble.call_args.kwargs['duration'],750)
        finish_respawn(g);self.assertEqual((g.lives,g.deaths),(2,1))

    def test_preloaded_transition_loop_and_mirrors_are_read_only(self):
        g=self.g;self.collide()
        with patch.object(pg.image,'load',side_effect=AssertionError('runtime load')),\
             patch.object(pg.transform,'smoothscale',side_effect=AssertionError('runtime scale')),\
             patch.object(pg.transform,'flip',side_effect=AssertionError('runtime mirror')):
            for i in range(80):
                g.hero_death.elapsed=i/79*.75;g.hero_death.previous_elapsed=max(0,g.hero_death.elapsed-STEP)
                for face in (-1,1):
                    g.hero_death.hero_face=face;before=copy.deepcopy(capture(g))
                    g.pit_death_sprites.draw(g.canvas,g.hero_death,g.hero,400,620,1,g.animation_bank.clips['fall'][0])
                    self.assertEqual(capture(g),before)
