import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.new_york_art import NewYorkArt
from jumpingjack.gpu_render import NativeCanvas


class MetroJointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.art=NewYorkArt.load(Path(__file__).resolve().parents[1]/'assets')
        cls.layer=cls.art.layers[14][0]
    @classmethod
    def tearDownClass(cls):pg.quit()

    def test_panel_prefix_has_the_same_complete_joint_as_internal_spans(self):
        for image in self.layer.images:
            expected=pg.image.tobytes(image.subsurface((960,374,32,80)),'RGBA')
            self.assertEqual(pg.image.tobytes(image.subsurface((0,374,32,80)),'RGBA'),expected)
            self.assertEqual(pg.image.tobytes(image.subsurface((1920,374,32,80)),'RGBA'),expected)
            # The horizontal deck must remain solid through the panel boundary.
            for x in range(20):
                for y in range(374,390):self.assertGreaterEqual(image.get_at((x,y)).a,230,(x,y))

    def test_all_panel_transitions_scroll_without_loading_or_phase_changes(self):
        def render(camera):
            native=NativeCanvas();native.begin();self.layer.draw(native,camera);return native.capture()
        with patch('pygame.image.load',side_effect=AssertionError('runtime image')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')):
            for camera in (7900,15900,23900):
                first=render(camera);second=render(camera+100)
                self.assertEqual(pg.image.tobytes(first.subsurface((36,374,1884,80)),'RGB'),
                                 pg.image.tobytes(second.subsurface((0,374,1884,80)),'RGB'),camera)
