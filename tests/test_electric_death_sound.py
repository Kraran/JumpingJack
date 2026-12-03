import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from array import array
import unittest
from unittest.mock import patch
from jumpingjack.main import Game,STEP
from jumpingjack.hero_death import BEETLE_DURATION
from jumpingjack.savegame import capture,restore


class ElectricDeathSoundTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.game=Game(True)
    @classmethod
    def tearDownClass(cls):cls.game.close()
    def setUp(self):
        g=self.game;g.new_game();g.state='play';g.sound_on=True
        g.settings_path=None;g.settings.sound_volume=100;g.apply_sound_volume()

    def test_asset_matches_animation_and_has_clean_tail(self):
        sound=self.game.sounds['electric_death']
        self.assertAlmostEqual(sound.get_length(),BEETLE_DURATION,delta=.003)
        samples=array('h',sound.get_raw())
        self.assertLess(max(abs(s) for s in samples),20000)
        self.assertLess(max(abs(s) for s in samples[-128:]),64)

    def test_each_electrical_death_plays_once_at_start_including_last_life(self):
        g=self.game
        for lives in (1,3):
            for name,collection,level in (('beetle','beetle_motions',1),('vulture','vultures',1),
                                          ('scorpion','scorpions',3),('gyrosphere','gyrospheres',2)):
                with self.subTest(kind=name,lives=lives):
                    g.new_game();g.start_level(level);g.state='play';g.lives=lives
                    with patch.object(g,'sound') as sound:
                        g.kill_hero(**{name:getattr(g,collection)[0]})
                        self.assertEqual(g.hero_death.kind,name)
                        self.assertAlmostEqual(g.hero_death.duration,g.sounds['electric_death'].get_length(),delta=.003)
                        sound.assert_called_once_with('electric_death')
                        for _ in range(150):g.update(STEP,0,False,False)
                    self.assertEqual(sum(c.args==('electric_death',) for c in sound.call_args_list),1)

    def test_volume_mute_and_centered_playback(self):
        g=self.game;g.settings.sound_volume=40;g.apply_sound_volume()
        self.assertAlmostEqual(g.sounds['electric_death'].get_volume(),.4,delta=.01)
        with patch.object(g.spatial_audio,'play') as play:
            g.sound_on=False;g.kill_hero(beetle=g.beetle_motions[0]);play.assert_not_called()
            g.new_game();g.sound_on=True;g.kill_hero(beetle=g.beetle_motions[0])
            play.assert_called_once_with(g.sounds['electric_death'],None,g.hero.x)

    def test_non_electrical_death_and_saved_animation_do_not_trigger_shock(self):
        g=self.game
        with patch.object(g,'sound') as sound:g.kill_hero(pit=True)
        self.assertNotIn('electric_death',[c.args[0] for c in sound.call_args_list])
        g.new_game();g.kill_hero(beetle=g.beetle_motions[0])
        for _ in range(20):g.update(STEP,0,False,False)
        saved=capture(g)
        with patch.object(g,'sound') as sound:
            restore(g,saved);g.update(STEP,0,False,False)
        self.assertNotIn('electric_death',[c.args[0] for c in sound.call_args_list])
