import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.gamepad import PadSnapshot
from jumpingjack.attract import startup_menu
from jumpingjack.game_help import FR,EN,RECTANGLES,TABS


class HelpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.private=tempfile.TemporaryDirectory(prefix='jj-help-test-')
        p=Path(cls.private.name)
        cls.g=Game(True,settings_path=p/'settings',saves_path=p/'saves',highscores_path=p/'scores')

    @classmethod
    def tearDownClass(cls):cls.g.close();cls.private.cleanup()

    def setUp(self):
        self.g.new_game();self.g.enter_menu('title');self.g.pad=PadSnapshot()

    def open(self,origin):
        g=self.g;g.enter_menu(origin);g.menu.selected[origin]=4 if origin=='title' else 5;g.menu_action('activate')
        self.assertEqual(g.state,'help')

    def test_title_and_pause_origins_and_reading_never_start_attract(self):
        g=self.g
        for origin in ('title','pause'):
            self.open(origin)
            self.assertFalse(startup_menu(g))
            for _ in range(120):g.attract.update(.25)
            self.assertFalse(g.attract.active)
            g.menu_key(pg.K_ESCAPE);self.assertEqual(g.state,origin)

    def test_keyboard_pointer_and_controller_select_all_tabs_and_return(self):
        g=self.g;self.open('title')
        g.menu.help_tab=0;g.menu.selected['help']=0
        g.menu_key(pg.K_LEFT);self.assertEqual(g.menu.help_tab,len(TABS)-1)
        g.menu_key(pg.K_RIGHT);self.assertEqual(g.menu.help_tab,0)
        g.handle_pad(PadSnapshot(menu_axis=1));self.assertEqual(g.menu.help_tab,1)
        g.handle_pad(PadSnapshot())
        for tab in range(len(TABS)):
            self.assertTrue(g.menu.pointer('help',RECTANGLES[tab].center))
            g.menu_action('activate');self.assertEqual(g.menu.help_tab,tab)
        g.menu.pointer('help',RECTANGLES[-1].center);g.menu_action('activate')
        self.assertEqual(g.state,'title')

    def test_reading_does_not_advance_simulation_or_change_progress(self):
        g=self.g;g.cycle=3;g.score=12345;g.energy.value=17
        self.open('pause')
        before=(g.elapsed,g.hero.x,g.hero.y,g.score,g.cycle,g.lives,g.energy.value)
        with patch.object(g,'close'),patch.object(g.pacer,'wait'),patch('jumpingjack.main.pg.event.get',return_value=[]),patch.object(g.gamepads,'poll',return_value=PadSnapshot()):
            g.run(frames=8)
        self.assertEqual(before,(g.elapsed,g.hero.x,g.hero.y,g.score,g.cycle,g.lives,g.energy.value))
        self.assertEqual(g.state,'help')
        g.menu_key(pg.K_ESCAPE);self.assertEqual(g.state,'pause')

    def test_all_panels_and_thumbnails_prepared_and_no_resource_transforms_in_draw(self):
        g=self.g;self.open('title')
        self.assertEqual(len(g.menu.help.panels),5)
        self.assertEqual(len(g.menu.help.icons),16)
        self.assertEqual(len(g.menu.help.boss_icons),5)
        with patch('jumpingjack.game_help.pg.transform.smoothscale',side_effect=AssertionError('runtime transformation')):
            for tab in range(len(TABS)):
                g.menu.help_tab=tab;g.menu.help.draw(g,tab,tab)
        text=' '.join(s for pages in (FR,EN) for page in pages for s in page).lower()
        for secret in ('cheat','invi','bos1','lv01','in01'):
            self.assertNotIn(secret,text)
