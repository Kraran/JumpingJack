import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.gpu_render import NativeCanvas
from jumpingjack.loading import LoadingScreen,LoadingCancelled
from jumpingjack.localization import CODES
from jumpingjack.startup_catalog import SF_ROWS
from jumpingjack.version import VERSION
from jumpingjack.main import Game


class LoadingScreenTests(unittest.TestCase):
    def setUp(self):
        pg.init();self.screen=pg.display.set_mode((1920,1080));pg.event.clear()
        self.canvas=NativeCanvas();self.loading=LoadingScreen()
    def tearDown(self):self.canvas.release();pg.quit()

    def test_screen_presents_real_stage_progress_without_regressing(self):
        with patch.object(self.canvas,'present',wraps=self.canvas.present) as present:
            self.loading.show(self.canvas,self.screen,.4,'Animations du héros')
            self.assertEqual(self.loading.progress,.4)
            self.loading.show(self.canvas,self.screen,.2,'Transfert des textures')
            self.assertEqual(self.loading.progress,.4)
            self.loading.show(self.canvas,self.screen,1.,'Prêt')
            self.assertEqual(self.loading.progress,1.)
            self.assertEqual(present.call_count,3)

    def test_escape_and_window_close_cancel_the_loading(self):
        for event in (pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE),pg.event.Event(pg.QUIT)):
            pg.event.post(event)
            with self.assertRaises(LoadingCancelled):self.loading.show(self.canvas,self.screen,0,'Chargement')

    def test_throttled_progress_still_polls_cancellation_and_presents_new_stages(self):
        self.loading.minimum_interval=.05
        with patch('jumpingjack.loading.time.perf_counter',side_effect=(0.,.01,.02,.03)),\
             patch.object(self.canvas,'present',wraps=self.canvas.present) as present:
            self.loading.show(self.canvas,self.screen,.1,'Textures')
            self.loading.show(self.canvas,self.screen,.2,'Textures')
            self.assertEqual(self.loading.progress,.2);self.assertEqual(present.call_count,1)
            self.loading.show(self.canvas,self.screen,.3,'Animations')
            self.loading.show(self.canvas,self.screen,1.,'Animations')
            self.assertEqual(present.call_count,3)
        pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE))
        with self.assertRaises(LoadingCancelled):self.loading.show(self.canvas,self.screen,1.,'Animations')

    def test_loading_consumes_keys_and_release_does_not_clear_game_textures(self):
        pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_RETURN))
        self.loading.show(self.canvas,self.screen,.8,'Préparation du menu')
        self.assertEqual(pg.event.get(pg.KEYDOWN),[])
        sentinel=object();self.canvas.textures[-1]=sentinel
        self.loading.release(self.canvas)
        self.assertFalse(self.loading.active);self.assertIs(self.canvas.textures[-1],sentinel)
        with patch.object(self.canvas,'present',side_effect=AssertionError('loader still active')):
            self.loading.show(self.canvas,self.screen,1,'Prêt')

    def test_headless_mode_never_presents_a_loading_frame(self):
        loading=LoadingScreen(enabled=False)
        with patch.object(self.canvas,'present',side_effect=AssertionError('unexpected frame')):
            loading.show(self.canvas,self.screen,.9,'Textures')
        self.assertEqual(loading.progress,.9)

    def test_all_worlds_share_one_fitting_line_and_version_has_a_bottom_corner(self):
        for language in CODES:
            loader=LoadingScreen(language=language)
            entries=[(image,position) for image,position in loader.static if image is loader.world_line]
            self.assertEqual(len(entries),1)
            self.assertEqual(entries[0][1],(162,510));self.assertLessEqual(loader.world_line.get_width(),1050)
            version=next(position for image,position in loader.static if image is loader.version_image)
            self.assertEqual(version[0]+loader.version_image.get_width(),1762)
            self.assertGreater(version[1],1000)
            self.assertTrue(VERSION);self.assertEqual(len(loader.sf_lines),3)
            loader.release(self.canvas)

    def test_science_fiction_lines_are_prepared_translated_and_follow_real_progress(self):
        self.assertEqual(set(SF_ROWS),set(CODES))
        for progress,index in ((0,0),(.4,1),(.9,2),(1,2)):
            with patch.object(self.canvas,'blit',wraps=self.canvas.blit) as blit:
                self.loading.show(self.canvas,self.screen,progress,'Chargement')
            self.assertTrue(any(call.args[0] is self.loading.sf_lines[index] for call in blit.call_args_list))


class LoadingStartupTests(unittest.TestCase):
    def test_cancel_during_first_stage_closes_the_partially_initialized_game(self):
        close_game=Game.close
        with patch.object(LoadingScreen,'show',side_effect=LoadingCancelled),\
             patch.object(Game,'close',autospec=True,side_effect=close_game) as close:
            with self.assertRaises(LoadingCancelled):Game(True)
        close.assert_called_once();self.assertFalse(pg.get_init())

    def test_stages_wrap_real_initialization_and_finish_without_advancing_play(self):
        stages=[];themes=[];show=LoadingScreen.show
        def record(loader,canvas,screen,progress,label):
            stages.append((progress,label));themes.append(canvas.bezel_theme);show(loader,canvas,screen,progress,label)
        with patch.object(LoadingScreen,'show',record):game=Game(True)
        try:
            self.assertEqual(stages[0][0],0);self.assertEqual(stages[-1][0],1)
            self.assertEqual([p for p,label in stages],sorted(p for p,label in stages))
            self.assertIn('Préparation des animations du héros…',[label for p,label in stages])
            self.assertEqual((game.state,game.elapsed,game.hero.x,game.lives),('title',0,160,3))
            self.assertFalse(game.loading.active)
            self.assertTrue(all(theme=='solar' for theme in themes),themes)
        finally:game.close()
