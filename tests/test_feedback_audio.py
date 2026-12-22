import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch,call
from jumpingjack.main import Game
from jumpingjack.high_scores import HighScores
from jumpingjack.feedback_audio import CUES
from jumpingjack.savegame import capture,restore


class FeedbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)

    @classmethod
    def tearDownClass(cls):cls.g.close()

    def setUp(self):
        self.g.new_game(difficulties=['normal'])
        self.g.sound_on=True
        self.g.state='title'

    def test_pitch_and_volume(self):
        g=self.g
        self.assertTrue(set(CUES)<=set(g.sounds))
        for key in ('land_wood_0','menu_key','bong'):
            self.assertLess(g.sounds[key+'_high'].get_length(),g.sounds[key+'_low'].get_length())
            self.assertEqual(g.sounds[key].get_volume(),g.sounds[key+'_low'].get_volume())
        with patch.object(g.spatial_audio,'play') as play,patch('jumpingjack.feedback_audio._rng.choice',return_value='_low'):
            g.sound('menu_key')
            play.assert_called_once_with(g.sounds['menu_key_low'],None,g.hero.x)
            g.sound_on=False
            g.sound('secret_discovery')
            self.assertEqual(play.call_count,1)

    def test_name_and_difficulty(self):
        g=self.g
        g.ask_player_initials(1)
        with patch.object(g,'sound') as sound:
            for action in ('A','B','erase','submit'):g.initials_action(action)
            for direction in ('up','down','down'):g.menu_action(direction)
            self.assertEqual(sound.call_args_list,[call('menu_'+key) for key in
                ('key','key','erase','name_ok','difficulty_novice','difficulty_normal','difficulty_veteran')])

    def test_saved_veteran_medal_only(self):
        g=self.g
        g.energy.difficulty='veteran'
        g.score=1500
        g.player='JACK'
        with patch.object(g,'high_scores',HighScores()),patch.object(g,'sound') as sound:
            g.claim_high_score('game_over')
            sound.assert_called_once_with('veteran_medal')
            g.claim_high_score('game_over')
            g.energy.difficulty='normal'
            g.score+=1000
            g.claim_high_score('game_over')
            with patch.object(g.high_scores,'submit',side_effect=OSError):
                g.energy.difficulty='veteran'
                g.claim_high_score('game_over')
            self.assertEqual(sound.call_args_list.count(call('veteran_medal')),1)

    def test_quit_waits_only_for_a_successful_medal(self):
        g=self.g
        g.energy.difficulty='veteran'
        g.score=1500
        g.player='JACK'
        g.state='pause'
        with patch.object(g,'high_scores',HighScores()),patch.object(g,'sound') as sound:
            g.claim_high_score('quit')
            sound.assert_called_once_with('veteran_medal')
            self.assertTrue(g.quit_requested)
            self.assertIs(g.quit_medal,sound.return_value)
        g.quit_requested=False
        g.quit_medal=None

    def test_discovery_survives_reload_and_reentry(self):
        g=self.g
        g.start_level(3)
        g.state='play'
        with patch.object(g,'sound') as sound:
            self.assertTrue(g.enter_secret_cave())
            sound.assert_any_call('secret_discovery')
            restore(g,capture(g))
            g.reset()
            g.start_level(3)
            self.assertTrue(g.enter_secret_cave())
            self.assertEqual(sound.call_args_list.count(call('secret_discovery')),1)
