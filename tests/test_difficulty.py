import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import tempfile
import unittest
from pathlib import Path
from jumpingjack.main import Game
from jumpingjack.high_scores import HighScores
from jumpingjack.savegame import AUTO_SAVE,capture,restore,validate


class DifficultyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)

    @classmethod
    def tearDownClass(cls):cls.g.close()

    def test_selection_costs_and_restart(self):
        g=self.g
        for direction,mode,lives,cycle,rate,cost in (
                ('up','novice',5,1,2,20),(None,'normal',3,1,4,30),('down','veteran',1,2,4,30)):
            g.ask_player_initials(1);g.menu_action('activate')
            g.menu_action('right')
            character=g.menu.selected['character']
            if direction:g.menu_action(direction)
            self.assertEqual(g.menu.selected['character'],character)
            g.menu.draw(g);g.menu_action('activate')
            self.assertEqual((g.difficulty,g.lives,g.cycle),(mode,lives,cycle))
            g.energy.reset(cost+rate);g.energy.drain_glide(1)
            self.assertTrue(g.energy.spend_ray());self.assertEqual(g.energy.value,0)
            self.assertFalse(g.energy.spend_ray())
            g.new_game()
            self.assertEqual((g.difficulty,g.lives,g.cycle),(mode,lives,cycle))

    def test_character_description_tracks_selection(self):
        from unittest.mock import patch
        from jumpingjack.difficulty import description
        g=self.g;g.ask_player_initials(1);g.menu_action('activate')
        for action,mode,expected in (
                (None,'normal','3 vies · Cycle 1 · Vol −4/s · Rayon −30 · High Score'),
                ('up','novice','5 vies · Cycle 1 · Vol −2/s · Rayon −20 · Hors classement (aucun High Score)'),
                ('up','veteran','1 vie · Cycle 2 · Vol −4/s · Rayon −30 · Médaille au classement')):
            if action:g.menu_action(action)
            self.assertEqual(description(mode,'fr'),expected)
            with patch.object(g,'text',wraps=g.text) as render:
                g.menu.draw(g)
            self.assertIn(description(mode,g.settings.language),[call.args[0] for call in render.call_args_list])

    def test_slots_and_legacy(self):
        g=self.g;g.new_game(difficulties=['veteran'])
        data=capture(g)
        for slot in (0,AUTO_SAVE):g.saves.write(slot,data)
        g.menu.refresh_slots(g)
        for slot in (0,5):self.assertIn('Vétéran',g.menu.slot_text(slot)[0])
        data.pop('difficulty');restore(g,data)
        self.assertEqual((g.difficulty,g.cycle),('normal',2))
        data['difficulty']='bad'
        with self.assertRaises(ValueError):validate(data)

    def test_pad_axes(self):
        from jumpingjack.gamepad import PadSnapshot
        g=self.g;g.ask_player_initials(1);g.menu_action('activate')
        character=g.menu.selected['character']
        g.handle_pad(PadSnapshot())
        g.handle_pad(PadSnapshot(menu_axis=-1))
        self.assertEqual(g.new_difficulties,['novice'])
        self.assertEqual(g.menu.selected['character'],character)
        g.handle_pad(PadSnapshot(menu_horizontal=1))
        self.assertNotEqual(g.menu.selected['character'],character)
        self.assertEqual(g.new_difficulties,['novice'])

    def test_hotseat(self):
        g=self.g;g.new_game(2,difficulties=['novice','veteran'])
        restore(g,capture(g))
        g.hotseat.next_turn(g)
        self.assertEqual((g.difficulty,g.cycle,g.lives),('veteran',2,1))
        g.hotseat.next_turn(g,finished=True)
        self.assertEqual((g.difficulty,g.energy.ray_cost),('novice',20))
        g.new_game(2)
        self.assertEqual(g.hotseat.difficulties,['novice','veteran'])

    def test_scores(self):
        g=self.g
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'scores.json'
            g.high_scores=HighScores(path)
            g.new_game(names=['AAA'],difficulties=['novice']);g.score=500
            self.assertFalse(g.offer_high_score('title'))
            self.assertFalse(g.high_scores.submit('AAA',500,1,'game_over',g.run_id,'novice'))
            self.assertFalse(path.exists())
            g.new_game(names=['BBB'],difficulties=['veteran']);g.score=400
            self.assertTrue(g.offer_high_score('title'))
            self.assertEqual(HighScores(path).entries[0]['difficulty'],'veteran')
            g.menu.draw(g)
        g.high_scores=HighScores()
