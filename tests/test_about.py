import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.gamepad import PadSnapshot
from jumpingjack.bezel_catalog import theme_for
from jumpingjack import about


class AboutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        g=self.g;g.new_game();g.settings.language='fr';g.enter_menu('title');g.menu.selected['title']=5

    def test_menu_opens_about_with_back_selected_and_returns_without_starting(self):
        g=self.g;g.menu_action('activate')
        self.assertEqual(g.state,'about');self.assertEqual(g.menu.selected['about'],2)
        self.assertEqual(theme_for('auto',1,'about'),'solar')
        g.menu_key(pg.K_ESCAPE);self.assertEqual(g.state,'title');self.assertEqual(g.elapsed,0)

    def test_portrait_and_repository_open_their_own_links_with_mouse_and_pad(self):
        g=self.g;g.menu_action('activate')
        with patch('jumpingjack.about.webbrowser.open',return_value=True) as browser:
            self.assertTrue(g.menu.pointer('about',about.PORTRAIT.center))
            g.menu_action('activate',source=('mouse',0));browser.assert_called_once_with(about.PROFILE_URL,new=2)
            g.menu.selected['about']=1;g.handle_pad(PadSnapshot(confirm_pressed=True))
            browser.assert_called_with(about.REPOSITORY_URL,new=2)
        self.assertEqual(g.state,'about')

    def test_failed_browser_launch_keeps_page_and_displays_error(self):
        g=self.g;g.menu_action('activate');g.menu.selected['about']=0
        with patch('jumpingjack.about.webbrowser.open',side_effect=OSError):g.menu_action('activate')
        self.assertEqual(g.state,'about');self.assertIn('navigateur',g.menu.message)

    def test_portrait_is_right_aligned_and_all_click_targets_are_separate(self):
        self.assertGreater(about.PORTRAIT.left,850)
        for index,rect in enumerate(about.RECTANGLES):
            self.assertTrue(pg.Rect(0,0,1280,720).contains(rect))
            for other in about.RECTANGLES[index+1:]:self.assertFalse(rect.colliderect(other))
        self.assertAlmostEqual(self.g.menu.author_portrait.get_width()/self.g.menu.author_portrait.get_height(),200/285,delta=.002)
