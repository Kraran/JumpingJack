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
        g=self.g;g.high_scores=HighScores();g.settings_path=None;g.settings.last_player=g.settings.last_player_p2=''
        g.settings.last_character=g.settings.last_character_p2='jack'
        g.player=None;g.hotseat=None;g.new_game();g.enter_menu('title')

    def type(self,letters):
        for letter in letters:self.g.menu_key(getattr(pg,'K_'+letter.lower()),letter.lower())

    def start_solo(self,letters='FRK'):
        g=self.g;g.menu.selected['title']=0;g.menu_action('activate')
        g.menu.selected['players']=0;g.menu_action('activate')
        self.assertEqual((g.state,g.initials_mode),('initials','player'))
        self.type(letters);g.menu_key(pg.K_RETURN)
        self.assertEqual(g.state,'character');g.menu_key(pg.K_RETURN)

    def test_jenny_selection_return_restore_and_legacy_default(self):
        g=self.g;g.ask_player_initials(1);self.type('JEN')
        g.menu_key(pg.K_RETURN);g.menu_key(pg.K_ESCAPE)
        self.assertEqual((g.state,g.initials.text),('initials','JEN'))
        g.menu_key(pg.K_RETURN);g.menu_key(pg.K_RIGHT);g.draw(1,present=False)
        g.menu_key(pg.K_RETURN);g.finish_world_journey()
        self.assertEqual((g.character,g.player),('jenny','JEN'))
        self.assertIs(g.animation_bank,g.character_banks['jenny'])
        self.assertTrue(g.character_banks['jack'].clips.keys()<=g.animation_bank.clips.keys())
        g.draw(1,present=False)
        data=capture(g);self.assertEqual(data['character'],'jenny')
        restore(g,{k:v for k,v in data.items() if k!='character'})
        self.assertEqual(g.character,'jack')
        restore(g,data);g.new_game()
        self.assertEqual(g.character,'jenny')
        with self.assertRaises(ValueError):validate(dict(data,character='unknown'))

    def test_remember_confirmed_character_and_ignore_cancelled_selection(self):
        g=self.g
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'settings.json'
            self.assertEqual(Settings.load(path).last_character,'jack')
            for value in (None,'unknown',[],42):
                path.write_text(json.dumps(dict(language='fr',last_character=value)),encoding='utf-8')
                self.assertEqual(Settings.load(path).last_character,'jack')
            g.settings_path=path
            g.ask_player_initials(1);g.menu_key(pg.K_RETURN)
            g.menu_key(pg.K_RIGHT);g.menu_key(pg.K_RETURN)
            g.settings=Settings.load(path)
            self.assertEqual(g.settings.last_character,'jenny')
            g.finish_world_journey();g.enter_menu('title')
            g.ask_player_initials(1);g.menu_key(pg.K_RETURN)
            self.assertEqual(g.menu.selected['character'],1)
            g.menu_key(pg.K_LEFT);g.menu_key(pg.K_ESCAPE)
            g.save_settings()
            self.assertEqual(Settings.load(path).last_character,'jenny')
            g.menu_key(pg.K_RETURN);g.menu_key(pg.K_LEFT);g.menu_key(pg.K_RETURN)
            self.assertEqual(Settings.load(path).last_character,'jack')
            g.settings_path=None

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

    def test_second_player_defaults_to_jenny_until_a_character_is_saved(self):
        g=self.g
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'settings.json'
            path.write_text('{"language":"fr"}',encoding='utf-8')
            with patch.object(g,'settings_path',path),patch.object(g,'settings',Settings.load(path)):
                g.ask_player_initials(2);g.menu_key(pg.K_RETURN)
                self.assertEqual(g.menu.selected['character'],0)
                g.menu_key(pg.K_RETURN);g.menu_key(pg.K_RETURN)
                self.assertEqual(g.menu.selected['character'],1)
                g.menu_key(pg.K_LEFT);g.menu_key(pg.K_RETURN)
                g.settings=Settings.load(path)
                self.assertEqual(g.settings.last_character_p2,'jack')
                g.ask_player_initials(2)
                for _ in range(3):g.menu_key(pg.K_RETURN)
                self.assertEqual(g.menu.selected['character'],0)

    def test_two_player_names_survive_reload_and_solo(self):
        g=self.g
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'settings.json'
            path.write_text('{"language":"fr","last_player":"JACK"}',encoding='utf-8')
            with patch.object(g,'settings_path',path),patch.object(g,'settings',Settings.load(path)):
                g.ask_player_initials(2)
                self.assertEqual(g.initials.text,'JACK')
                self.type('ALEX');g.menu_key(pg.K_RETURN);g.menu_key(pg.K_RETURN)
                self.assertEqual(g.initials.text,'JENNY')
                self.type('LOUISE');g.menu_key(pg.K_RETURN);g.menu_key(pg.K_RETURN)
                g.settings=Settings.load(path)
                self.assertEqual((g.settings.last_player,g.settings.last_player_p2),('ALEX','LOUISE'))
                g.ask_player_initials(1)
                self.assertEqual(g.initials.text,'ALEX')
                self.type('MAX');g.menu_key(pg.K_RETURN);g.menu_key(pg.K_RETURN)
                g.settings=Settings.load(path)
                g.ask_player_initials(2)
                self.assertEqual(g.initials.text,'MAX')
                g.menu_key(pg.K_RETURN);g.menu_key(pg.K_RETURN)
                self.assertEqual(g.initials.text,'LOUISE')

    def test_two_players_give_distinct_initials_and_back_returns_to_the_first(self):
        g=self.g;g.menu.selected['title']=0;g.menu_action('activate')
        g.menu.selected['players']=1;g.menu_action('activate')
        self.type('ANA');g.menu_key(pg.K_RETURN)
        g.menu_key(pg.K_RETURN)
        self.assertEqual((g.state,g.new_names),('initials',['ANA']))
        self.type('ANA');g.menu_key(pg.K_RETURN)
        self.assertEqual((g.state,g.new_names),('initials',['ANA']));self.assertTrue(g.menu.message)
        g.menu_key(pg.K_ESCAPE);self.assertEqual((g.initials.text,g.new_names),('ANA',[]))
        g.menu_key(pg.K_RETURN);g.menu_key(pg.K_RIGHT);g.menu_key(pg.K_RETURN)
        self.type('BOB');g.menu_key(pg.K_RETURN);g.menu_key(pg.K_RETURN)
        self.assertEqual((g.state,g.player,g.hotseat.names),('handoff','ANA',['ANA','BOB']))
        self.assertEqual((g.settings.last_character,g.settings.last_character_p2),('jenny','jack'))
        data=capture(g)
        self.assertEqual((data['player'],data['hotseat']['runs'][1]['player']),('ANA','BOB'))
        restore(g,data);self.assertEqual(g.character,'jenny')
        g.hotseat.next_turn(g);self.assertEqual(g.character,'jack')
        g.new_game(2);self.assertEqual(g.character,'jenny')
        g.hotseat.next_turn(g);self.assertEqual(g.character,'jack')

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

    def test_full_names_in_hotseat_restore_and_scores(self):
        g=self.g;g.ask_player_initials(2)
        for name in ('CAPITAINE 01','ÉLISE-JACK 7'):
            for char in name:g.menu_key(ord(char),char)
            g.menu_key(pg.K_RETURN);g.menu_key(pg.K_RETURN)
        data=capture(g);restore(g,data)
        self.assertEqual(g.hotseat.names,['CAPITAINE 01','ÉLISE-JACK 7'])
        g.hotseat.next_turn(g)
        self.assertEqual(g.player,'ÉLISE-JACK 7')
        g.score=456;g.claim_high_score('game_over')
        self.assertEqual(g.high_scores.entries[0]['initials'],'ÉLISE-JACK 7')

    def test_name_shortcuts_edit_once_per_press(self):
        from jumpingjack.gamepad import PadSnapshot
        g=self.g;g.ask_player_initials(1)
        self.assertEqual(g.initials.text,'JACK')
        x=PadSnapshot(raw_inputs=frozenset({'b:2'}),mapped=True)
        y=PadSnapshot(raw_inputs=frozenset({'b:3'}),mapped=True)
        g.handle_pad(x);g.handle_pad(x)
        self.assertEqual(g.initials.text,'JAC')
        self.type('K');g.handle_pad(y);g.handle_pad(y)
        self.assertEqual(g.initials.text,'JACK ')
        self.type('JUNIOR');g.handle_pad(x)
        self.assertEqual(g.initials.text,'JACK JUNIO')
        g.handle_pad(PadSnapshot());g.handle_pad(x)
        self.assertEqual(g.initials.text,'JACK JUNI')
        g.settings.last_player='TOM';g.ask_player_initials(1)
        g.handle_pad(y);self.type('2')
        self.assertEqual(g.initials.text,'TOM 2')
        g.handle_pad(PadSnapshot(raw_inputs=x.raw_inputs,actions_held=frozenset({'quick_save'})))
        self.assertEqual(g.initials.text,'TOM 2')

    def test_controller_specific_name_keys(self):
        from jumpingjack.gamepad import PadSnapshot
        from jumpingjack.pad_prompts import pad_style
        g=self.g
        for name,faces,start,erase,space in (
                ('Xbox Wireless Controller','ABXY','Start',2,3),
                ('PS4 Controller','×○□△','Options',2,3),
                ('DualSense Wireless Controller','×○□△','Options',2,3),
                ('Nintendo Switch Pro Controller','ABXY','+',3,2),
                ('Joy-Con (L/R)','ABXY','+',3,2)):
            with self.subTest(name=name):
                self.assertEqual(pad_style(name),(faces,start,(erase,space)))
                g.ask_player_initials(1)
                g.handle_pad(PadSnapshot(name=name))
                g.handle_pad(PadSnapshot(name=name,raw_inputs=frozenset({f'b:{erase}'})))
                self.assertEqual(g.initials.text,'JAC')
                g.handle_pad(PadSnapshot(name=name,raw_inputs=frozenset({f'b:{space}'})))
                self.assertEqual(g.initials.text,'JAC ')
                g.menu.draw(g)

    def test_mouse_can_edit_and_confirm_without_keyboard(self):
        from jumpingjack.name_keyboard import BOXES,keys
        g=self.g;g.ask_player_initials(1)
        layout=keys(g.settings.language)
        events=[pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=g.canvas.point(BOXES[layout.index(key)].center))
                for key in ('J','O','E',' ','1','erase','2','submit')]
        with patch.object(g,'close'),patch.object(g.pacer,'wait'),patch('jumpingjack.main.pg.event.get',return_value=events):
            g.run(frames=1)
        self.assertEqual((g.state,g.initials.text),('character','JOE 2'))

    def test_empty_name_and_backspace(self):
        g=self.g;g.ask_player_initials(1);g.menu_key(pg.K_BACKSPACE);g.menu_key(pg.K_RETURN)
        self.assertEqual(g.state,'initials');self.assertTrue(g.menu.message)
        self.type('AB');g.menu_key(pg.K_BACKSPACE);g.menu_key(pg.K_RETURN)
        self.assertEqual((g.state,g.initials.text),('character','A'))

    def test_saves_carry_and_show_the_player_and_old_saves_still_load(self):
        g=self.g;self.start_solo('SAV');g.finish_world_journey()
        data=capture(g);self.assertEqual(data['player'],'SAV')
        g.saves.write(0,data);g.menu.refresh_slots(g)
        self.assertTrue(g.menu.slot_rows[0][0].endswith(' · SAV'))
        legacy=copy.deepcopy(data);del legacy['player'];restore(g,legacy);self.assertIsNone(g.player)
        restore(g,data);self.assertEqual(g.player,'SAV')
        for wrong in ('sa','','ABCDEFGHIJKLM',' END','sa1',3):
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
