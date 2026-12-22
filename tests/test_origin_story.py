import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch
import pygame as pg
from jumpingjack.origin_story import StoryScreens,play_startup
from jumpingjack.story_catalog import ROWS,SOURCES,JENNY,JENNY_TITLES
from jumpingjack.localization import CODES,translate
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas
from jumpingjack.input_bindings import Bindings
from jumpingjack.gamepad import PadSnapshot
from jumpingjack.portability import sys_font


class StartupSequenceTests(unittest.TestCase):
    def game(self):
        return SimpleNamespace(state='title',level_id=1,headless=False,quit_requested=False,
                               startup_intro=Mock(),story_art=Mock(),native_canvas=Mock())

    def test_video_then_fresco_only_once_before_menu(self):
        game=self.game();order=[]
        game.startup_intro.play.side_effect=lambda g:order.append('video')
        game.story_art.play.side_effect=lambda g:order.append('fresco')
        play_startup(game);play_startup(game)
        self.assertEqual(order,['video','fresco']);self.assertEqual(game.state,'title')

    def test_direct_launch_capture_headless_and_quit_never_open_story(self):
        for field,value in (('state','play'),('level_id',8),('headless',True),('frames',2)):
            game=self.game()
            if field!='frames':setattr(game,field,value)
            play_startup(game,value if field=='frames' else 0)
            game.story_art.play.assert_not_called();game.startup_intro.close.assert_called_once()
        game=self.game()
        def quit(g):g.quit_requested=True
        game.startup_intro.play.side_effect=quit
        play_startup(game);game.story_art.play.assert_not_called()


class StoryScreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1920,1080))
        cls.art=StoryScreens(Path(__file__).resolve().parents[1]/'assets')
        cls.fonts={}

    @classmethod
    def tearDownClass(cls):pg.quit()

    def setUp(self):
        pg.event.clear();native=NativeCanvas()
        def font(size,serif=False):
            key=(size,serif)
            if key not in self.fonts:self.fonts[key]=sys_font(round(size*1.5),serif)
            return self.fonts[key]
        self.game=SimpleNamespace(settings=SimpleNamespace(language='fr'),character='jack',native_canvas=native,
            canvas=DesignCanvas(native),font=font,bindings=Bindings(),gamepads=Mock(),
            screenshots=Mock(),attract=Mock(),present_frame=Mock(),sync_menu_music=Mock(),
            quit_requested=False,frame_intervals=[],submission_times=[],elapsed=123.,score=456)
        self.game.gamepads.poll.return_value=PadSnapshot()
        self.art.language=None;self.art.prepare(self.game)

    def tearDown(self):self.game.native_canvas.release()

    def test_all_twenty_languages_are_complete_and_fit_both_paintings(self):
        self.assertEqual(set(ROWS),set(CODES))
        self.assertEqual(set(JENNY),set(CODES))
        self.assertEqual(set(JENNY_TITLES),set(CODES))
        for language in CODES:
            with self.subTest(language=language):
                self.assertEqual(len(ROWS[language]),len(SOURCES))
                self.assertEqual(len(JENNY[language]),len(SOURCES))
                self.assertNotEqual(JENNY[language][7],ROWS[language][7])
                self.assertTrue(all(ROWS[language]))
                self.assertEqual(tuple(translate(s,language) for s in SOURCES),ROWS[language])
                self.game.settings.language=language;self.art.prepare(self.game)
                for _text,area,limit in self.art.bounds:self.assertTrue(pg.Rect(limit).contains(area))

    def test_fresco_and_journal_follow_the_active_character_without_reloading(self):
        game=self.game
        with patch.object(game,'canvas') as canvas:
            for character,key in [('jack','journal'),('jenny','journal-jenny'),('jack','journal')]:
                game.character=character
                self.art.draw(game)
                canvas.blit_native.assert_called_with(self.art.pages[key.replace('journal','fresque')],(0,0))
                self.art.draw(game,journal=True)
                canvas.blit_native.assert_called_with(self.art.pages[key],(0,0))

    def test_reading_capture_repeat_and_click_consume_inputs_without_gameplay(self):
        game=self.game
        pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_RETURN,repeat=True))
        pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_F12))
        def observe(art):pg.event.post(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1))
        with patch.object(game,'font',side_effect=AssertionError('late font')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')),\
             patch('pygame.image.load',side_effect=AssertionError('late image')):
            self.assertEqual(self.art.play(game,observe),'skipped')
        game.screenshots.request.assert_called_once();game.attract.wake.assert_called_once()
        self.assertEqual((game.elapsed,game.score),(123.,456))
        self.assertFalse(pg.event.get(pg.MOUSEBUTTONDOWN));self.assertIsNone(game.last_present)

    def test_controller_continue_and_close_window(self):
        game=self.game;game.gamepads.poll.side_effect=[PadSnapshot(start_pressed=True),PadSnapshot()]
        self.assertEqual(self.art.play(game),'skipped');self.assertFalse(game.pad.start_pressed)
        game.gamepads.poll.side_effect=None;game.gamepads.poll.return_value=PadSnapshot()
        pg.event.post(pg.event.Event(pg.QUIT))
        self.assertEqual(self.art.play(game),'quit');self.assertTrue(game.quit_requested)


if __name__=='__main__':unittest.main()
