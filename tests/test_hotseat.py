import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import unittest
from unittest.mock import patch
from jumpingjack.main import Game
from jumpingjack.gamepad import Gamepads,PadButtons
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.high_scores import HighScores


class HotSeatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        # Tests share one game: start without the initials of an earlier test.
        self.g.high_scores=HighScores();self.g.player=None;self.g.hotseat=None;self.g.start_players(2)
        self.g.menu_action('activate');self.g.finish_world_journey()

    def test_mode_selection_and_handoff_wait_for_confirmation(self):
        g=self.g;g.enter_menu('title');g.menu.selected['title']=0;g.menu_action('activate')
        self.assertEqual(g.state,'players')
        g.menu.selected['players']=1;g.menu_action('activate')
        # Each player gives initials before the first turn.
        self.assertEqual((g.state,g.initials_mode),('initials','player'))
        for letter in 'AIA':g.initials.type_letter(letter)
        g.menu_action('activate');self.assertEqual(g.state,'character')
        g.menu_action('activate');self.assertEqual((g.state,g.new_names),('initials',['AIA']))
        for letter in 'JOE':g.initials.type_letter(letter)
        g.menu_action('activate');self.assertEqual(g.state,'character')
        g.menu_action('activate')
        self.assertEqual((g.state,g.hotseat.active),('handoff',0))
        self.assertEqual((g.player,g.hotseat.names),('AIA',['AIA','JOE']))
        elapsed=g.elapsed;g.draw(1,present=False)
        self.assertEqual(g.elapsed,elapsed)
        g.menu_action('activate');self.assertEqual(g.state,'travel')
        g.finish_world_journey();self.assertEqual(g.state,'play')

    def test_death_alternates_and_preserves_independent_worlds_and_checkpoints(self):
        g=self.g;first_id=g.run_id;g.start_level(3);g.score=1200;g.taken.add(0)
        g.checkpoint=(500,620);g.lives=2;g.deaths=1;g.finish_death()
        self.assertEqual((g.state,g.hotseat.active,g.level_id,g.lives,g.score),('handoff',1,1,3,0))
        self.assertNotEqual(g.run_id,first_id)
        g.score=400;g.lives=2;g.deaths=1;g.finish_death()
        self.assertEqual((g.hotseat.active,g.level_id,g.lives,g.score),(0,3,2,1200))
        self.assertEqual(g.run_id,first_id);self.assertEqual(g.taken,{0});self.assertEqual(g.checkpoint,(500,620))
        self.assertTrue(g.resurrection.active)
        g.respawn_hero();self.assertEqual((g.hero.x,g.hero.y),(500,620))

    def test_finished_player_is_skipped_and_match_ends_after_both(self):
        g=self.g;g.lives=0;g.finish_death();g.continue_or_restart()
        self.assertEqual((g.state,g.hotseat.active),('handoff',1))
        self.assertEqual(g.hotseat.finished,[True,False])
        g.resume_from_menu();g.lives=2;g.finish_death()
        self.assertEqual((g.state,g.hotseat.active),('play',1))
        g.lives=0;g.finish_death();g.continue_or_restart()
        self.assertEqual(g.state,'matchover');self.assertEqual(g.hotseat.finished,[True,True])

    def test_each_player_can_record_score_before_yielding_final_turn(self):
        g=self.g;g.score=900;g.lives=0;g.finish_death();run=g.run_id
        g.continue_or_restart();self.assertEqual(g.state,'initials');self.assertEqual(g.hotseat.active,0)
        g.initials.type_letter('A');g.initials.type_letter('I');g.initials.type_letter('A');g.submit_high_score()
        self.assertEqual(g.high_scores.entries[0]['run_id'],run)
        g.leave_score_page();g.continue_or_restart()
        self.assertEqual((g.state,g.hotseat.active,g.score),('handoff',1,0))

    def test_save_load_roundtrip_preserves_both_players_and_rejects_nested_sessions(self):
        g=self.g;g.score=123;g.lives=2;g.deaths=1;g.finish_death();g.score=456
        data=capture(g);validate(data);g.saves.write(0,data)
        g.new_game();self.assertIsNone(g.hotseat)
        self.assertTrue(g.load_slot(0));self.assertEqual((g.hotseat.active,g.score),(1,456))
        g.lives=2;g.deaths=1;g.finish_death();self.assertEqual((g.hotseat.active,g.score),(0,123))
        bad=copy.deepcopy(data);bad['hotseat']['runs'][0]['hotseat']={}
        with self.assertRaises(ValueError):validate(bad)
        solo=capture(g,session=False);restore(g,solo);self.assertIsNone(g.hotseat)

    def test_restart_resets_both_runs_and_hud_names_the_active_player(self):
        g=self.g;g.score=123;g.lives=1;g.resume_from_menu(new_game=True)
        self.assertEqual((g.state,g.hotseat.active,g.score,g.lives),('handoff',0,0,3))
        self.assertEqual([run['score'] for run in g.hotseat.runs],[0,0])
        for active in (0,1):
            g.hotseat.active=active
            with patch.object(g,'text',wraps=g.text) as text:g.hud()
            self.assertIn(f'JOUEUR {active+1}',[call.args[0] for call in text.call_args_list])

    def test_all_connected_controllers_remain_usable_without_player_assignment(self):
        from unittest.mock import Mock
        pads=Gamepads(False)
        first=Mock();first.attached.return_value=True;first.name='A';first.sample.return_value=PadButtons(axis=1)
        second=Mock();second.attached.return_value=True;second.name='B';second.sample.return_value=PadButtons(jump=True)
        pads.devices={1:first,2:second}
        sample=pads.poll();self.assertEqual(sample.axis,1);self.assertTrue(sample.jump_pressed)
        first.sample.return_value=PadButtons();second.sample.return_value=PadButtons(axis=-1)
        self.assertEqual(pads.poll().axis,-1)

    def test_real_death_timelines_can_be_saved_and_restored_between_turns(self):
        from jumpingjack.main import STEP
        g=self.g
        for player in (0,1):
            g.resume_from_menu();g.kill_hero(pit=True)
            for _ in range(500):
                if g.state=='handoff':break
                g.update(STEP,0,False,False)
            self.assertEqual(g.state,'handoff');self.assertEqual(g.hotseat.active,1-player)
            validate(capture(g))
        g.resume_from_menu()
        for _ in range(500):
            if not g.resurrection.active:break
            g.update(STEP,0,False,False)
        self.assertFalse(g.resurrection.active);self.assertEqual(g.hero.x,g.checkpoint[0])

    def test_final_victory_starts_next_cycle_without_finishing_players_turn(self):
        g=self.g;g.state='win';g.continue_or_restart()
        self.assertEqual((g.level_id,g.hotseat.active,g.state),(2,0,'play'))
        g.start_level(20);g.enter_sobek();g.state='win';g.continue_or_restart()
        self.assertTrue(g.cycle_finale);g.continue_or_restart()
        self.assertEqual((g.hotseat.active,g.level_id,g.state,g.cycle),(0,1,'travel',2))
        self.assertFalse(any(g.hotseat.finished))
