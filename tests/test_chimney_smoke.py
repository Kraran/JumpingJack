import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.new_york_art import NewYorkArt
from jumpingjack.gpu_render import NativeCanvas


class ChimneySmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.art=NewYorkArt.load(Path(__file__).resolve().parents[1]/'assets')
        cls.camera=round((cls.art.chimney_smoke.emitters[0][0]-960)/.72/100)*100
    @classmethod
    def tearDownClass(cls):pg.quit()

    def render(self,camera,time):
        native=NativeCanvas();native.begin()
        # Isolate smoke from the independent lamp scintillation.
        with patch.object(self.art.street_scenery,'draw_lights'):
            self.art.horizontal(native,camera,14,animation_time=time)
        return native.capture()

    def test_authored_chimneys_are_unique_and_only_smoke_moves(self):
        smoke=self.art.chimney_smoke
        self.assertEqual(len(smoke.emitters),4)
        self.assertFalse(smoke.repeat)
        self.assertFalse(list(smoke.placements(100000)))
        first=self.render(self.camera,.1);second=self.render(self.camera,1.1)
        self.assertNotEqual(pg.image.tobytes(first,'RGB'),pg.image.tobytes(second,'RGB'))
        for _,_dest,visible in smoke.placements(self.camera):
            pg.draw.rect(first,(0,0,0),visible);pg.draw.rect(second,(0,0,0),visible)
        self.assertEqual(pg.image.tobytes(first,'RGB'),pg.image.tobytes(second,'RGB'))
        # Smoke is behind the chimney mouths and every lower part of the facade.
        a=self.render(self.camera,.1);b=self.render(self.camera,1.1)
        top=round(smoke.emitters[0][1])+24
        self.assertEqual(pg.image.tobytes(a.subsurface((0,top,1920,1080-top)),'RGB'),
                         pg.image.tobytes(b.subsurface((0,top,1920,1080-top)),'RGB'))

    def test_smoke_tracks_facade_scroll_and_clips_both_sides(self):
        # Isolate this plane; the skyline and railway have different speeds.
        smoke=self.art.chimney_smoke
        def alone(camera):
            native=NativeCanvas();native.begin();smoke.draw(native,camera,.43);return native.capture()
        self.assertEqual(pg.image.tobytes(alone(self.camera).subsurface((72,0,1848,1080)),'RGB'),
                         pg.image.tobytes(alone(self.camera+100).subsurface((0,0,1848,1080)),'RGB'))
        self.assertTrue(list(smoke.placements(13120)))

    def test_loop_pause_and_backtracking_are_deterministic(self):
        first=pg.image.tobytes(self.render(self.camera,.43),'RGB')
        self.render(10000,1.2)
        self.assertEqual(first,pg.image.tobytes(self.render(self.camera,.43),'RGB'))
        self.assertEqual(first,pg.image.tobytes(self.render(self.camera,4.43),'RGB'))

    def test_animation_is_preloaded_without_runtime_images(self):
        smoke=self.art.chimney_smoke
        self.assertTrue(any(image is smoke.atlas for image in self.art.images))
        native=NativeCanvas();native.begin()
        with patch('pygame.Surface',side_effect=AssertionError('runtime surface')),\
             patch('pygame.image.load',side_effect=AssertionError('runtime load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')):
            smoke.draw(native,self.camera,.43,20,1900)
