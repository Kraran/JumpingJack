import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import unittest
from unittest.mock import patch,Mock
from jumpingjack.main import Game,STEP
from jumpingjack.gamepad import RUMBLE_EFFECTS
from jumpingjack.lives import game_over_tune
from jumpingjack.localization import CODES,fill
from jumpingjack.savegame import capture,restore,validate


class GameOverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):self.g.new_game();self.g.state='play'

    def test_final_death_plays_feedback_once_and_freezes_the_world(self):
        g=self.g;g.lives=1;g.hero.y=900
        with patch.object(g.gamepads,'rumble') as rumble,patch.object(g,'sound') as sound:
            g.update(STEP,0,False,False)
            self.assertTrue(g.hero_death.active);self.assertEqual(g.state,'play')
            while g.hero_death.active:g.update(STEP,0,False,False)
            self.assertEqual((g.state,g.lives,g.deaths),('game_over',0,1))
            self.assertEqual(rumble.call_args.args,('game_over',))
            self.assertEqual([c.args for c in sound.call_args_list],[('pit_death',),('game_over',)])
            elapsed=g.elapsed
            for _ in range(120):g.update(STEP,1,True,True,fire=True)
            self.assertEqual(g.elapsed,elapsed)
            self.assertEqual(rumble.call_count,2);self.assertEqual(sound.call_count,2)
        self.assertGreater(RUMBLE_EFFECTS['game_over'][2],RUMBLE_EFFECTS['death'][2])

    def test_game_over_displays_the_whole_run_in_every_level(self):
        g=self.g
        for level_id in range(1,5):
            with self.subTest(level=level_id):
                g.start_level(level_id);g.state='game_over';g.lives=0
                g.run_totals=dict(shards=11,elapsed=60.,deaths=2)
                g.taken={0,1,2};g.elapsed=65.5;g.deaths=1
                with patch.object(g,'text',wraps=g.text) as text:
                    g.draw(.5,present=False)
                calls=text.call_args_list
                self.assertTrue(any(c.args[0]=='GAME OVER' and c.args[2]>=80 for c in calls))
                self.assertEqual(sum(c.args[0]=='14 éclats solaires   ·   02:05   ·   3 morts' for c in calls),1)

    def test_totals_survive_level_changes_restarts_and_saves_and_reset_for_a_new_game(self):
        g=self.g;g.taken={0,1};g.elapsed=60.;g.deaths=1;g.state='win'
        g.continue_or_restart()
        self.assertEqual(g.level_id,2)
        self.assertEqual(g.run_totals,dict(shards=2,elapsed=60.,deaths=1))
        g.taken={0};g.elapsed=15.;g.deaths=1;g.restart_level()
        expected=dict(shards=3,elapsed=75.,deaths=2)
        self.assertEqual(g.run_totals,expected)
        data=capture(g);g.new_game();restore(g,data)
        self.assertEqual(g.run_totals,expected)
        legacy=copy.deepcopy(data);del legacy['run_totals'];restore(g,legacy)
        self.assertEqual(g.run_totals,dict(shards=0,elapsed=0.,deaths=0))
        for key,value in (('shards',-1),('elapsed',float('nan')),('deaths',True)):
            bad=copy.deepcopy(data);bad['run_totals'][key]=value
            with self.assertRaises(ValueError):validate(bad)
        g.new_game();self.assertEqual(g.run_totals,dict(shards=0,elapsed=0.,deaths=0))

    def test_sound_generation_mute_and_translated_results(self):
        mono=game_over_tune(22050,1);stereo=game_over_tune(22050,2)
        self.assertEqual(len(stereo),len(mono)*2)
        self.assertGreater(len(mono),22050);self.assertGreater(max(mono),1000)
        self.assertLess(max(abs(v) for v in mono),32768)
        g=self.g
        with patch.dict(g.sounds,{'game_over':Mock()}),patch.object(g.spatial_audio,'play') as play:
            g.sound_on=False;g.sound('game_over');play.assert_not_called()
            g.sound_on=True;g.sound('game_over');play.assert_called_once()
            self.assertIs(play.call_args.args[0],g.sounds['game_over'])
        for language in CODES:
            result=fill('{shards} éclats solaires   ·   {time}   ·   {deaths} morts',language,shards=14,time='02:05',deaths=3)
            for value in ('14','02:05','3'):self.assertIn(value,result)
            if language!='fr':self.assertNotIn('éclats solaires',result)


class GameOverLoadTests(unittest.TestCase):
    """Game Over offers « Charger une partie » next to « Nouvelle partie »."""
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        import tempfile
        from pathlib import Path
        from jumpingjack.high_scores import HighScores
        from jumpingjack.savegame import SaveSlots
        temporary=tempfile.TemporaryDirectory();self.addCleanup(temporary.cleanup)
        g=self.g;g.player=None;g.hotseat=None;g.settings_path=None
        g.saves=SaveSlots(Path(temporary.name)/'saves');g.high_scores=HighScores()
        g.new_game();g.start_level(2);g.state='play'
        self.saved=capture(g)
        g.new_game();g.start_level(3);g.lives=1;g.hero.y=900;g.score=0
        while g.state=='play':g.update(STEP,0,False,False)
        self.assertEqual(g.state,'game_over')

    def test_last_death_preselects_a_new_game_and_both_buttons_are_drawn(self):
        g=self.g
        self.assertEqual(g.menu.selected['game_over'],0)
        with patch.object(g,'text',wraps=g.text) as text:g.draw(.5,present=False)
        labels=[c.args[0] for c in text.call_args_list]
        self.assertIn('Nouvelle partie',labels);self.assertIn('Charger une partie',labels)

    def test_without_a_save_loading_is_refused_on_the_game_over_screen(self):
        g=self.g;g.game_over_action('right')
        self.assertEqual(g.menu.selected['game_over'],1)
        g.game_over_action('activate')
        self.assertEqual(g.state,'game_over');self.assertEqual(g.menu.message,'Aucune sauvegarde pour l’instant.')

    def test_load_page_comes_back_to_game_over_then_loads_without_confirmation(self):
        g=self.g;g.saves.write(1,self.saved)
        g.game_over_action('right')
        g.game_over_action('activate')
        self.assertEqual((g.state,g.menu.origin),('load','game_over'))
        g.menu_action('back');self.assertEqual(g.state,'game_over')
        g.game_over_action('activate');self.assertEqual(g.state,'load')
        g.menu.selected['load']=1;g.menu_action('activate')
        self.assertEqual((g.state,g.level_id,g.lives>0),('play',2,True))

    def test_a_high_score_is_recorded_before_the_load_page(self):
        g=self.g;g.saves.write(0,self.saved);g.player='ABC';g.score=4321
        g.menu.selected['game_over']=1;g.game_over_action('activate')
        self.assertEqual(g.state,'highscores');self.assertEqual(g.high_scores.entries[0]['initials'],'ABC')
        g.menu_action('back');self.assertEqual((g.state,g.menu.selected['game_over']),('game_over',1))
        g.game_over_action('activate');self.assertEqual(g.state,'load')
        self.assertEqual(len(g.high_scores.entries),1)

    def test_controller_and_mouse_pick_a_button(self):
        from jumpingjack.gamepad import PadSnapshot
        g=self.g;g.saves.write(0,self.saved)
        g.handle_pad(PadSnapshot(menu_horizontal=1));g.handle_pad(PadSnapshot())
        self.assertEqual(g.menu.selected['game_over'],1)
        g.handle_pad(PadSnapshot(menu_horizontal=1));g.handle_pad(PadSnapshot())
        self.assertEqual(g.menu.selected['game_over'],2)
        g.handle_pad(PadSnapshot(menu_horizontal=-1));g.handle_pad(PadSnapshot())
        self.assertEqual(g.menu.selected['game_over'],1)
        g.handle_pad(PadSnapshot(menu_axis=1));g.handle_pad(PadSnapshot())
        self.assertEqual(g.menu.selected['game_over'],2)
        g.handle_pad(PadSnapshot(menu_axis=-1))
        g.handle_pad(PadSnapshot(confirm_pressed=True));self.assertEqual(g.state,'load')
        g.menu_action('back')
        # A click outside the buttons does nothing; on one, it acts.
        with patch.object(g,'menu_pointer',return_value=(640,650)):
            self.assertFalse(g.menu.pointer('game_over',g.menu_pointer((0,0))))
        rect=g.menu.rectangles('game_over')[0]
        self.assertTrue(g.menu.pointer('game_over',rect.center));self.assertEqual(g.menu.selected['game_over'],0)

    def test_a_two_player_match_only_goes_on(self):
        g=self.g;g.hotseat=Mock();g.run_score_handled=True
        g.game_over_action('right');self.assertEqual(g.menu.selected['game_over'],0)
        g.game_over_action('activate');g.hotseat.next_turn.assert_called_once_with(g,finished=True)
        g.hotseat=None

    def test_main_menu_records_the_high_score_then_shows_the_title(self):
        g=self.g;g.player='ABC';g.score=4321
        g.game_over_action('left');self.assertEqual(g.menu.selected['game_over'],2)
        g.game_over_action('activate')
        self.assertEqual(g.state,'highscores');self.assertEqual(g.high_scores.entries[0]['initials'],'ABC')
        g.menu_action('back');self.assertEqual((g.state,g.menu.selected['title']),('title',0))
        g.player=None;g.new_game();g.start_level(3);g.state='game_over';g.score=0;g.menu.selected['game_over']=2
        g.game_over_action('activate');self.assertEqual(g.state,'title')

    def test_keyboard_arrows_step_both_ways(self):
        import pygame as pg
        from jumpingjack.gamepad import PadSnapshot
        g=self.g
        for key,expected in ((pg.K_RIGHT,1),(pg.K_RIGHT,2),(pg.K_RIGHT,0),(pg.K_LEFT,2),(pg.K_UP,1)):
            event=pg.event.Event(pg.KEYDOWN,key=key,mod=0,unicode='')
            with patch.object(g,'close'),patch.object(g.pacer,'wait'),\
                 patch('jumpingjack.main.pg.event.get',return_value=[event]),\
                 patch.object(g.gamepads,'poll',return_value=PadSnapshot()):
                g.run(frames=1)
            self.assertEqual((g.state,g.menu.selected['game_over']),('game_over',expected))
