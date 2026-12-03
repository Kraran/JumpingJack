import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from array import array
import math
from unittest.mock import Mock,patch
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.solar import WINDUP
from jumpingjack.plasma_fx import FX_DURATION


class SolarWhooshTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.game=Game(True)
    @classmethod
    def tearDownClass(cls):cls.game.close()
    def setUp(self):
        game=self.game;game.new_game();game.state='play';game.settings_path=None
        game.sound_on=True;game.settings.sound_volume=100;game.apply_sound_volume()

    def test_whoosh_matches_visible_beam_duration_and_respects_effects_volume(self):
        game=self.game
        self.assertAlmostEqual(WINDUP+game.sounds['solar'].get_length(),FX_DURATION,delta=.003)
        game.settings.sound_volume=35;game.apply_sound_volume()
        self.assertAlmostEqual(game.sounds['solar'].get_volume(),.35,delta=.01)
        sound=Mock()
        with patch.dict(game.sounds,{'solar':sound}),patch.object(game.spatial_audio,'play') as play:
            game.sound_on=False;game.sound('solar');play.assert_not_called()
            game.sound_on=True;game.sound('solar');play.assert_called_once()
            self.assertIs(play.call_args.args[0],sound)

    def test_breath_is_sustained_in_the_latter_half_of_the_ray(self):
        import pygame as pg
        sound=self.game.sounds['solar'];samples=array('h',sound.get_raw())
        rate,_,channels=pg.mixer.get_init()
        def rms(start,end):
            window=samples[round(start*rate)*channels:round(end*rate)*channels]
            return math.sqrt(sum(value*value for value in window)/len(window))
        self.assertGreater(rms(.26,.36),rms(.08,.18)*.6)

    def test_whoosh_fires_once_at_emission_after_charge(self):
        game=self.game;emissions=[]
        with patch.object(game,'sound') as sound:
            for tick in range(70):
                before=sum(call.args==('solar',) for call in sound.call_args_list)
                game.update(STEP,0,False,False,fire=tick==0)
                after=sum(call.args==('solar',) for call in sound.call_args_list)
                if after>before:emissions.append((tick+1)*STEP)
        self.assertEqual(len(emissions),1)
        self.assertAlmostEqual(emissions[0],WINDUP,delta=STEP)

    def test_empty_energy_does_not_play_whoosh(self):
        game=self.game;game.energy.value=0
        with patch.object(game,'sound') as sound:
            for tick in range(65):game.update(STEP,0,False,False,fire=tick==0)
        self.assertNotIn(unittest.mock.call('solar'),sound.call_args_list)

    def test_gliding_blocks_the_whoosh_with_the_ray(self):
        game=self.game;game.hero=Hero(160,350);game.hero.vy=80
        with patch.object(game,'sound') as sound:
            for tick in range(40):game.update(STEP,0,True,False,fire=tick==0)
        self.assertNotIn(unittest.mock.call('solar'),sound.call_args_list)
