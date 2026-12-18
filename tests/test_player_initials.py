import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.high_scores import HighScores
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.settings import Settings


class PlayerInitialsTests(unittest.TestCase):
    """A new game asks the initials first; saves and high scores then carry them."""
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        g=self.g;g.high_scores=HighScores();g.settings_path=None;g.settings.last_player=''
        g.player=None;g.hotseat=None;g.new_game();g.enter_menu('title')

    def type(self,letters):
        for letter in letters:self.g.menu_key(getattr(pg,'K_'+letter.lower()),letter.lower())

    def start_solo(self,letters='FRK'):
        g=self.g;g.menu.selected['title']=0;g.menu_action('activate')
        g.menu.selected['players']=0;g.menu_action('activate')
        self.assertEqual((g.state,g.initials_mode),('initials','player'))
        self.type(letters);g.menu_key(pg.K_RETURN)

    def test_title_entry_is_a_new_game_that_asks_initials_first(self):
        from jumpingjack.menu import LABELS
        g=self.g;self.assertEqual(LABELS['title'][0],'Nouvelle partie')
        self.start_solo('FRK')
        self.assertEqual((g.state,g.player,g.settings.last_player),('travel','FRK','FRK'))
        g.finish_world_journey();self.assertEqual(g.state,'play')

    def test_last_player_is_offered_and_back_returns_to_player_count(self):
        g=self.g;g.settings.last_player='ZOE'
        g.menu.selected['title']=0;g.menu_action('activate');g.menu_action('activate')
        self.assertEqual(g.initials.text,'ZOE')
        g.menu_key(pg.K_ESCAPE);self.assertEqual(g.state,'players')

    def test_two_players_give_distinct_initials_and_back_returns_to_the_first(self):
        g=self.g;g.menu.selected['title']=0;g.menu_action('activate')
        g.menu.selected['players']=1;g.menu_action('activate')
        self.type('ANA');g.menu_key(pg.K_RETURN)
        self.assertEqual((g.state,g.new_names),('initials',['ANA']))
        self.type('ANA');g.menu_key(pg.K_RETURN)
        self.assertEqual((g.state,g.new_names),('initials',['ANA']));self.assertTrue(g.menu.message)
        g.menu_key(pg.K_ESCAPE);self.assertEqual((g.initials.text,g.new_names),('ANA',[]))
        g.menu_key(pg.K_RETURN);self.type('BOB');g.menu_key(pg.K_RETURN)
        self.assertEqual((g.state,g.player,g.hotseat.names),('handoff','ANA',['ANA','BOB']))
        data=capture(g)
        self.assertEqual((data['player'],data['hotseat']['runs'][1]['player']),('ANA','BOB'))

    def test_game_over_records_the_score_without_asking_and_restart_keeps_the_player(self):
        g=self.g;self.start_solo('MJR');g.finish_world_journey()
        g.score=2345;g.lives=0;g.state='game_over';g.continue_or_restart()
        self.assertEqual(g.state,'highscores')
        self.assertEqual((g.high_scores.entries[0]['initials'],g.score_highlight),('MJR',g.run_id))
        g.menu_action('back');self.assertEqual(g.state,'game_over')
        g.continue_or_restart();self.assertEqual((g.state,g.player,g.score),('travel','MJR',0))

    def test_quitting_from_pause_records_the_score_and_quits(self):
        g=self.g;self.start_solo('QIT');g.finish_world_journey()
        g.score=500;g.quit_requested=False;g.enter_menu('pause')
        self.assertTrue(g.offer_high_score('quit'))
        self.assertTrue(g.quit_requested);self.assertEqual(g.high_scores.entries[0]['initials'],'QIT')

    def test_failed_write_falls_back_to_the_initials_page(self):
        g=self.g;self.start_solo('ERR');g.finish_world_journey()
        g.score=700;g.lives=0;g.state='game_over'
        with patch.object(g.high_scores,'submit',side_effect=OSError('read only')):g.continue_or_restart()
        self.assertEqual((g.state,g.initials_mode,g.initials.text),('initials','score','ERR'))
        self.assertTrue(g.menu.message)
        g.menu_key(pg.K_RETURN);self.assertEqual(g.state,'highscores')

    def test_saves_carry_and_show_the_player_and_old_saves_still_load(self):
        g=self.g;self.start_solo('SAV');g.finish_world_journey()
        data=capture(g);self.assertEqual(data['player'],'SAV')
        g.saves.write(0,data);g.menu.refresh_slots(g)
        self.assertTrue(g.menu.slot_rows[0][0].endswith(' · SAV'))
        legacy=copy.deepcopy(data);del legacy['player'];restore(g,legacy);self.assertIsNone(g.player)
        restore(g,data);self.assertEqual(g.player,'SAV')
        for wrong in ('sa','SAVE','sa1',3):
            bad=copy.deepcopy(data);bad['player']=wrong
            with self.assertRaises(ValueError):validate(bad)

    def test_hot_seat_names_are_optional_and_validated(self):
        from jumpingjack.hotseat import validate as validate_session
        g=self.g;g.start_players(2,['ANA','BOB'])
        session=capture(g)['hotseat']
        self.assertEqual(validate_session(copy.deepcopy(session))['names'],['ANA','BOB'])
        old=copy.deepcopy(session);del old['names'];validate_session(old)
        bad=copy.deepcopy(session);bad['names']=['ANA']
        with self.assertRaises(ValueError):validate_session(bad)

    def test_settings_remember_only_valid_initials(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'settings.json'
            Settings(last_player='ABC').save(path);self.assertEqual(Settings.load(path).last_player,'ABC')
            path.write_text(json.dumps(dict(language='fr',last_player='abc!')),encoding='utf-8')
            self.assertEqual(Settings.load(path).last_player,'')


if __name__=='__main__':unittest.main()
