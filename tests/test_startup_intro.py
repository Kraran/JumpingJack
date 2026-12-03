import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch
import pygame as pg
from jumpingjack.gamepad import PadSnapshot
from jumpingjack.input_bindings import Bindings
from jumpingjack.gpu_render import NativeCanvas
from jumpingjack.startup_intro import StartupIntro,VideoFrames,skips_intro
from jumpingjack.startup_catalog import ROWS,translated
from jumpingjack.localization import CODES,translate

ROOT=Path(__file__).resolve().parents[1]


class StartupCatalogTests(unittest.TestCase):
    def test_every_language_names_all_five_worlds_and_localizes_new_loading_stages(self):
        self.assertEqual(set(ROWS),set(CODES))
        for code in CODES:
            self.assertEqual(len(ROWS[code][4].split('|')),5)
            for text in ROWS['fr'][:4]:self.assertEqual(translate(text,code),translated(text,code))
            for city in ROWS['fr'][4].split('|'):
                self.assertIsNotNone(translated(f'Préparation : {city}…',code))


class StartupIntroTests(unittest.TestCase):
    def setUp(self):
        pg.init();self.screen=pg.display.set_mode((1920,1080));pg.event.clear()
        self.canvas=NativeCanvas()
        self.game=SimpleNamespace(native_canvas=self.canvas,menu_music=SimpleNamespace(available=False),
            bindings=Bindings(),
            settings=SimpleNamespace(music=False,music_volume=25),gamepads=Mock(),pad=PadSnapshot(),
            screenshots=Mock(),attract=Mock(),frame_intervals=[],submission_times=[],
            quit_requested=False,sync_menu_music=Mock(),present_frame=Mock(),refresh_display_status=Mock())
        self.game.gamepads.poll.return_value=PadSnapshot()
        self.intro=None

    def tearDown(self):
        if self.intro:self.intro.close(self.canvas)
        self.canvas.release();pg.quit()

    def prepare(self):
        self.intro=StartupIntro(ROOT/'assets/intro',self.canvas)
        self.assertTrue(self.intro.available,self.intro.reason)
        return self.intro

    def test_skip_inputs_exclude_movement_repeat_and_capture(self):
        for event in (pg.event.Event(pg.MOUSEBUTTONDOWN,button=1),
                      pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE),
                      pg.event.Event(pg.CONTROLLERBUTTONDOWN,button=0)):
            self.assertTrue(skips_intro(event))
        for event in (pg.event.Event(pg.MOUSEMOTION,rel=(10,2)),
                      pg.event.Event(pg.KEYDOWN,key=pg.K_RETURN,repeat=True),
                      pg.event.Event(pg.KEYDOWN,key=pg.K_F12)):
            self.assertFalse(skips_intro(event))

    def test_click_skips_and_is_consumed_without_reaching_menu(self):
        intro=self.prepare();worker=intro.decoder.worker
        pg.event.post(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(960,540)))
        self.assertEqual(intro.play(self.game),'skipped')
        self.assertEqual(pg.event.get(pg.MOUSEBUTTONDOWN),[])
        self.assertFalse(worker.is_alive());self.assertIsNone(intro.texture)
        self.game.attract.wake.assert_called_once();self.game.sync_menu_music.assert_called_once()

    def test_controller_skips_and_window_close_requests_exit(self):
        intro=self.prepare();self.game.gamepads.poll.return_value=PadSnapshot(start_pressed=True)
        self.assertEqual(intro.play(self.game),'skipped')
        intro=self.prepare();pg.event.post(pg.event.Event(pg.QUIT))
        self.assertEqual(intro.play(self.game),'quit');self.assertTrue(self.game.quit_requested)

    def test_natural_end_draws_without_late_fonts_or_image_construction(self):
        intro=self.prepare();self.game.menu_music=SimpleNamespace(available=True,music=Mock())
        self.game.settings.music=True;self.game.settings.music_volume=25
        channel=Mock()
        with patch('jumpingjack.startup_intro.DURATION',.12),patch('jumpingjack.startup_intro.pg.mixer.find_channel',return_value=channel),\
             patch('jumpingjack.startup_intro.pg.font.SysFont',side_effect=AssertionError('late font')),\
             patch('jumpingjack.startup_intro.pg.image.frombuffer',side_effect=AssertionError('late surface')):
            self.assertEqual(intro.play(self.game),'finished')
        channel.set_volume.assert_called_once_with(.65*.25)
        channel.play.assert_called_once();channel.stop.assert_called_once()
        self.assertGreater(self.game.present_frame.call_count,0)
        self.assertGreater(intro.displayed,0)
        self.assertTrue(self.game.menu_music.paused)

    def test_disabled_or_missing_intro_never_starts_a_decoder(self):
        with patch('jumpingjack.startup_intro.VideoFrames',side_effect=AssertionError('unexpected decoder')):
            for enabled,path in ((False,ROOT/'assets/intro'),(True,ROOT/'assets/no-intro-here')):
                intro=StartupIntro(path,self.canvas,enabled=enabled)
                self.assertFalse(intro.available);intro.close(self.canvas)

    def test_focus_loss_pauses_sound_and_f12_captures_without_skipping(self):
        intro=self.prepare();self.game.settings.music=True;channel=Mock();ticks=[]
        def observe(player,elapsed):
            ticks.append(elapsed)
            if len(ticks)==1:pg.event.post(pg.event.Event(pg.WINDOWFOCUSLOST))
            if len(ticks)==3:pg.event.post(pg.event.Event(pg.WINDOWFOCUSGAINED))
        pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_F12))
        with patch('jumpingjack.startup_intro.DURATION',.1),patch('jumpingjack.startup_intro.pg.mixer.find_channel',return_value=channel):
            self.assertEqual(intro.play(self.game,observe),'finished')
        self.game.screenshots.request.assert_called_once()
        channel.pause.assert_called_once();channel.unpause.assert_called_once()
        self.assertEqual(ticks[0],ticks[1]);self.assertEqual(ticks[1],ticks[2])

    def test_remapped_capture_key_takes_a_screenshot_without_skipping(self):
        intro=self.prepare();self.game.bindings.data['keyboard']['capture']=[pg.K_F9]
        pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_F9))
        with patch('jumpingjack.startup_intro.DURATION',.05):self.assertEqual(intro.play(self.game),'finished')
        self.game.screenshots.request.assert_called_once()

    def test_decoder_queue_is_bounded_and_process_stops_on_close(self):
        decoder=VideoFrames(ROOT/'assets/intro/opening-v1.mp4')
        try:
            index,pixels=decoder.frames.get(timeout=5)
            self.assertEqual(index,0);self.assertEqual(len(pixels),1280*720*3)
            self.assertEqual(decoder.frames.maxsize,3)
        finally:decoder.close()
        self.assertIsNotNone(decoder.process.poll());self.assertFalse(decoder.worker.is_alive())

    def test_decoder_catches_up_after_a_stall_without_expanding_the_queue(self):
        decoder=VideoFrames(ROOT/'assets/intro/opening-v1.mp4')
        try:
            decoder.frames.get(timeout=5);decoder.target_frame=360
            index=0
            while index<360:index,pixels=decoder.frames.get(timeout=5)
            self.assertGreaterEqual(index,360)
            self.assertLessEqual(decoder.frames.qsize(),3)
        finally:decoder.close()


if __name__=='__main__':unittest.main()
