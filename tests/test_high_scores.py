import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from jumpingjack.high_scores import HighScores,Initials,LIMIT


def run_id(number):return f'{number:032x}'


class ScoreStorageTests(unittest.TestCase):
    def test_ranking_limit_stable_ties_and_disk_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'highscores.json';scores=HighScores(path)
            for index in range(20):scores.submit('ABC',100+index,1,'game_over',run_id(index))
            self.assertEqual(len(scores.entries),LIMIT)
            self.assertEqual([r['score'] for r in scores.entries],list(range(119,104,-1)))
            self.assertFalse(scores.qualifies(105,run_id(100)))
            self.assertEqual(HighScores(path).entries,scores.entries)
        scores=HighScores();scores.submit('AAA',100,1,'game_over',run_id(1))
        scores.submit('BBB',100,2,'game_over',run_id(2))
        self.assertEqual([r['initials'] for r in scores.entries],['AAA','BBB'])

    def test_same_completed_run_is_not_duplicated_but_can_improve(self):
        scores=HighScores();scores.submit('AAA',100,1,'game_over',run_id(1))
        self.assertFalse(scores.submit('BBB',100,1,'game_over',run_id(1)))
        self.assertTrue(scores.submit('BBB',200,3,'game_over',run_id(1)))
        self.assertEqual(len(scores.entries),1);self.assertEqual(scores.entries[0]['score'],200)

    def test_corrupt_rows_and_invalid_scores_are_ignored(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'scores.json';path.write_text('broken')
            self.assertEqual(HighScores(path).entries,[])
            scores=HighScores();scores.submit('ABC',300,2,'game_over',run_id(1))
            good=scores.entries[0]
            path.write_text(json.dumps({'version':1,'entries':[None,{},dict(good,score=True),good,dict(good,score=200)]}))
            self.assertEqual(HighScores(path).entries,[good])
        for value in (0,-1,True,1.5,'100',10**10):self.assertFalse(HighScores().qualifies(value,run_id(1)))

    def test_atomic_failure_preserves_previous_file_and_memory(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'scores.json';scores=HighScores(path)
            scores.submit('AAA',100,1,'game_over',run_id(1));before=path.read_bytes()
            with patch('jumpingjack.atomic_io.os.replace',side_effect=OSError('disk full')):
                with self.assertRaises(OSError):scores.submit('BBB',200,2,'game_over',run_id(2))
            self.assertEqual(path.read_bytes(),before);self.assertEqual(len(scores.entries),1)
            self.assertEqual(list(path.parent.glob('*.tmp')),[])

    def test_name_entry_replaces_suggestion_and_caps_length(self):
        initials=Initials('OLD')
        for letter in 'élise-jack 7':self.assertTrue(initials.type_letter(letter))
        self.assertEqual(initials.text,'ÉLISE-JACK 7')
        self.assertFalse(initials.type_letter('8'))
        initials.erase()
        self.assertTrue(initials.type_letter('9'))
        self.assertEqual(initials.text,'ÉLISE-JACK 9')
        self.assertFalse(initials.type_letter('!'))

    def test_all_interface_languages_have_score_labels(self):
        from jumpingjack.localization import CODES,translate
        from jumpingjack.high_scores_catalog import TEXTS,WORDS
        self.assertEqual(set(WORDS)|{'fr','en'},set(CODES))
        for language in CODES:
            for text in TEXTS:self.assertTrue(translate(text,language))


class ScoreGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from jumpingjack.main import Game
        cls.game=Game(True)
    @classmethod
    def tearDownClass(cls):cls.game.close()
    def setUp(self):
        g=self.game;g.new_game();g.high_scores=HighScores();g.settings_path=None;g.sound_on=True
        g.state='game_over';g.score=2345;g.lives=0;g.level_id=3

    def test_keyboard_entry_save_scoreboard_and_next_game(self):
        import pygame as pg
        g=self.game;g.continue_or_restart();self.assertEqual(g.state,'initials')
        for key,text in ((pg.K_m,'m'),(pg.K_j,'j'),(pg.K_r,'r')):g.menu_key(key,text)
        self.assertEqual(g.initials.text,'MJR');g.menu_key(pg.K_RETURN)
        self.assertEqual(g.state,'highscores');self.assertEqual(g.high_scores.entries[0]['initials'],'MJR')
        g.menu_key(pg.K_ESCAPE);self.assertEqual(g.state,'game_over')
        g.continue_or_restart();self.assertEqual(g.state,'travel');g.finish_world_journey()
        self.assertEqual((g.state,g.level_id,g.score),('play',1,0))
        self.assertEqual(len(g.high_scores.entries),1)

    def test_controller_letters_are_deliberate_and_start_saves(self):
        from jumpingjack.gamepad import PadSnapshot
        g=self.game;g.continue_or_restart()
        g.handle_pad(PadSnapshot(menu_axis=-1))
        for _ in range(20):g.handle_pad(PadSnapshot(menu_axis=-1))
        self.assertEqual((g.initials.text,g.initials.index),('JACK',0))
        g.handle_pad(PadSnapshot());g.handle_pad(PadSnapshot(confirm_pressed=True))
        self.assertEqual(g.initials.text,'1')
        g.handle_pad(PadSnapshot(menu_horizontal=1))
        g.handle_pad(PadSnapshot(confirm_pressed=True))
        self.assertEqual(g.initials.text,'12')
        g.handle_pad(PadSnapshot(start_pressed=True));self.assertEqual(g.state,'highscores')

    def test_only_terminal_positive_scores_prompt_and_skip_is_final(self):
        g=self.game;g.continue_or_restart();g.menu_action('back')
        # Back asks first, with "return to initials" preselected; only an explicit choice skips.
        self.assertEqual((g.state,g.menu.selected['skip_score']),('skip_score',1))
        g.menu_action('activate');self.assertEqual(g.state,'initials')
        g.menu_action('back');g.menu.selected['skip_score']=0;g.menu_action('activate')
        self.assertEqual(g.state,'game_over');g.continue_or_restart();self.assertEqual(g.state,'travel');g.finish_world_journey();self.assertEqual(g.state,'play')
        g.state='win';g.level_id=5;g.score=1234;g.continue_or_restart()
        self.assertEqual((g.state,g.level_id),('play',6))
        g.new_game();g.state='game_over';g.continue_or_restart();self.assertEqual(g.state,'travel');g.finish_world_journey();self.assertEqual(g.state,'play')
        g.new_game();g.start_level(20);g.complete_level();g.continue_or_restart()
        self.assertEqual((g.state,g.level_id),('play',20))
        self.assertIsNotNone(g.sobek)
        g.complete_level();g.continue_or_restart()
        self.assertTrue(g.cycle_finale)
        self.assertIsNone(g.pending_high_score)
        g.continue_or_restart()
        self.assertEqual((g.state,g.level_id,g.cycle),('travel',1,2))
        self.assertIsNone(g.pending_high_score)

    def test_score_menu_and_failed_write_allow_retry(self):
        g=self.game;g.state='title';g.menu.selected['title']=3;g.menu_action('activate')
        self.assertEqual(g.state,'highscores');g.menu_action('back');self.assertEqual(g.state,'title')
        g.state='game_over';g.continue_or_restart()
        with patch.object(g.high_scores,'submit',side_effect=OSError('read only')):g.submit_high_score()
        self.assertEqual(g.state,'initials');self.assertIsNotNone(g.pending_high_score)
        g.submit_high_score();self.assertEqual(g.state,'highscores')

    def test_run_identity_survives_saves_and_legacy_slots(self):
        from jumpingjack.savegame import capture,restore
        g=self.game;g.new_game();data=capture(g);identity=g.run_id
        g.new_game();restore(g,data);self.assertEqual(g.run_id,identity)
        del data['run_id'];restore(g,data);legacy_identity=g.run_id
        restore(g,data);self.assertEqual(g.run_id,legacy_identity)

    def test_real_score_file_is_loaded_by_a_new_store_and_not_by_default_tests(self):
        g=self.game;self.assertIsNone(g.high_scores.path)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'scores.json';g.high_scores=HighScores(path)
            g.continue_or_restart();g.submit_high_score()
            self.assertEqual(HighScores(path).entries[0]['score'],2345)

    def test_typing_m_in_actual_event_loop_does_not_toggle_sound(self):
        import pygame as pg
        g=self.game;g.continue_or_restart()
        event=pg.event.Event(pg.KEYDOWN,key=pg.K_m,unicode='m')
        with patch.object(g,'close'),patch.object(g.pacer,'wait'),patch('jumpingjack.main.pg.event.get',return_value=[event]):
            g.run(frames=1)
        self.assertEqual(g.initials.text,'M');self.assertTrue(g.sound_on)

    def test_held_direction_is_released_before_editing_new_initials_page(self):
        from jumpingjack.gamepad import PadSnapshot
        g=self.game;g.state='game_over';g.handle_pad(PadSnapshot(menu_axis=-1,jump_pressed=True,jump_held=True))
        self.assertEqual(g.state,'initials')
        g.handle_pad(PadSnapshot(menu_axis=-1));self.assertEqual(g.initials.text,'JACK')
        g.handle_pad(PadSnapshot());g.handle_pad(PadSnapshot(menu_axis=-1))
        self.assertEqual((g.initials.text,g.initials.index),('JACK',0))
