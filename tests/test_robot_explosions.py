import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from collections import Counter
from unittest.mock import Mock,patch
import unittest
import pygame as pg
from jumpingjack.main import Game,ROOT
from jumpingjack.robot_explosions import PROFILES,GAINS,load_sounds
from jumpingjack.savegame import capture,restore


class RobotExplosionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.game=Game(True)
    @classmethod
    def tearDownClass(cls):cls.game.close()
    def setUp(self):
        game=self.game;game.new_game();game.state='play';game.settings_path=None
        game.sound_on=True;game.settings.sound_volume=100;game.apply_sound_volume()

    def enable_beam(self):
        self.game.solar.elapsed=.2;self.game.solar.powered=True

    def test_all_variants_preload_and_increase_in_duration_and_gain(self):
        game=self.game;durations=[];gains=[]
        for kind,profile in PROFILES.items():
            sound=game.sounds[f'robot_{kind}']
            self.assertAlmostEqual(sound.get_length(),profile.duration,delta=.003)
            self.assertAlmostEqual(sound.get_volume(),profile.gain,delta=.01)
            durations.append(sound.get_length());gains.append(sound.get_volume())
        self.assertEqual(durations,sorted(set(durations)))
        self.assertEqual(gains,sorted(set(gains)))
        self.assertEqual(next(iter(PROFILES)),'gyrosphere')
        self.assertEqual(list(PROFILES)[-1],'scorpion')

    def test_global_volume_preserves_relative_gains_without_compounding(self):
        game=self.game
        for volume in (40,0,80,100):
            game.settings.sound_volume=volume
            for _ in range(2):game.apply_sound_volume()
            for name,gain in GAINS.items():
                self.assertAlmostEqual(game.sounds[name].get_volume(),volume/100*gain,delta=.01)
            self.assertAlmostEqual(game.sounds['jump'].get_volume(),volume/100,delta=.01)

    def test_muting_effects_silences_explosions_independently_of_music(self):
        game=self.game;game.settings.music=True;sound=Mock()
        with patch.dict(game.sounds,{'robot_scorpion':sound}),patch.object(game.spatial_audio,'play') as play:
            game.sound_on=False;game.sound('robot_scorpion');play.assert_not_called()
            game.sound_on=True;game.sound('robot_scorpion');play.assert_called_once()
            self.assertIs(play.call_args.args[0],sound)
        self.assertTrue(game.settings.music)

    def test_each_robot_destruction_plays_correct_variant_once(self):
        game=self.game
        for level in (1,3,4,5,7,8):
            with self.subTest(level=level):
                game.new_game();game.start_level(level);self.enable_beam()
                expected=Counter({'robot_gyrosphere':len(game.gyrospheres),
                                  'robot_beetle':len(game.beetle_motions),
                                  'robot_vulture':len(game.vultures),'robot_scorpion':len(game.scorpions)})
                expected=+expected
                with patch.object(game.solar,'bounds',return_value=pg.Rect(-1000,-1000,100000,100000)),\
                     patch.object(game,'sound') as sound:
                    game.solar_hits()
                    self.assertEqual(Counter(call.args[0] for call in sound.call_args_list if call.args[0].startswith('robot_')),expected)
                    sound.reset_mock();game.solar_hits();sound.assert_not_called()

    def test_organic_enemies_do_not_play_robot_explosions(self):
        game=self.game
        for level in (1,5):
            with self.subTest(level=level):
                game.new_game();game.start_level(level);self.enable_beam()
                game.beetle_motions=[];game.vultures=[];game.scorpions=[];game.gyrospheres=[]
                with patch.object(game.solar,'bounds',return_value=pg.Rect(-1000,-1000,100000,100000)),\
                     patch.object(game,'sound') as sound:
                    game.solar_hits()
                    self.assertFalse(any(c.args[0].startswith('robot_') for c in sound.call_args_list))
                    self.assertEqual(sum(c.args[0]=='hoplite_destruction' for c in sound.call_args_list),len(game.hoplites))
                self.assertTrue(all(not enemy.alive for enemy in game.crocodiles+game.hoplites))

    def test_loading_dead_robots_does_not_replay_explosions(self):
        game=self.game;game.start_level(3);self.enable_beam()
        with patch.object(game.solar,'bounds',return_value=pg.Rect(-1000,-1000,100000,100000)):
            game.solar_hits()
        saved=capture(game)
        with patch.object(game,'sound') as sound:
            restore(game,saved)
            with patch.object(game.solar,'bounds',return_value=pg.Rect(-1000,-1000,100000,100000)):
                game.solar_hits()
            sound.assert_not_called()

    def test_missing_audio_does_not_disable_existing_sound_system(self):
        self.assertEqual(load_sounds(ROOT/'assets/missing-audio-directory'),{})
        self.assertIn('solar',self.game.sounds)
