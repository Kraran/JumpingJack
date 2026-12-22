import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch
import pygame as pg
from jumpingjack.bavaria_art import BavariaArt
from jumpingjack.gpu_render import NativeCanvas


class BavarianTowerWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.art=BavariaArt.load(Path(__file__).resolve().parents[1]/'assets')
    @classmethod
    def tearDownClass(cls):pg.quit()

    def render(self,camera,exterior=True,time=0):
        native=NativeCanvas();native.begin()
        if exterior:self.art.background(SimpleNamespace(native=native),0,12,camera,time)
        else:
            with patch.object(self.art.tower_windows,'draw'):
                self.art.background(SimpleNamespace(native=native),0,12,camera)
        return native.capture()

    def test_lanterns_and_daylight_animate_below_the_open_roof(self):
        a=self.render(9600);b=self.render(9600,time=.57)
        def pixels(frame,area):return pg.image.tobytes(frame.subsurface(area),'RGB')
        for x in (188,1733):
            area=(x-12,645,24,55)
            self.assertNotEqual(pixels(a,area),pixels(b,area))
        for pane in self.art.tower_windows.panes:
            self.assertNotEqual(pixels(a,pane),pixels(b,pane))
        sky=(0,0,1920,440)
        self.assertEqual(pixels(self.render(0),sky),pixels(self.render(0,time=1),sky))
        self.assertEqual(pg.image.tobytes(a,'RGB'),pg.image.tobytes(self.render(9600),'RGB'))

    def test_only_window_openings_change_including_wall_joins(self):
        for camera in (0,1200,3000,5000,6500,9000,11000,13680):
            original=self.render(camera,False);actual=self.render(camera)
            if list(self.art.tower_windows.visible_panes(camera)):
                self.assertNotEqual(pg.image.tobytes(original,'RGB'),pg.image.tobytes(actual,'RGB'),camera)
            for pane in self.art.tower_windows.visible_panes(camera):
                pg.draw.rect(original,(0,0,0),pane);pg.draw.rect(actual,(0,0,0),pane)
            self.assertEqual(pg.image.tobytes(original,'RGB'),pg.image.tobytes(actual,'RGB'),camera)

    def test_alps_move_at_a_different_speed_from_window_frames(self):
        first=self.render(6500).subsurface((0,12,1920,1068)).copy()
        second=self.render(6600).subsurface((0,0,1920,1068)).copy()
        self.assertNotEqual(pg.image.tobytes(first,'RGB'),pg.image.tobytes(second,'RGB'))
        for pane in self.art.tower_windows.visible_panes(6600):
            pg.draw.rect(first,(0,0,0),pane);pg.draw.rect(second,(0,0,0),pane)
        self.assertEqual(pg.image.tobytes(first,'RGB'),pg.image.tobytes(second,'RGB'))

    def test_panorama_covers_full_ascent_and_backtracking_without_wraps(self):
        count=0;view=self.art.tower_windows
        for camera in range(0,13681,40):
            native=Mock();view.draw(native,camera)
            for call in native.blit.call_args_list:
                image,dest,source=call.args
                self.assertTrue(image.get_rect().contains(pg.Rect(source)),(camera,source))
                self.assertTrue(pg.Rect(0,0,1920,1080).contains(pg.Rect(dest,source[2:])))
                count+=1
        self.assertGreater(count,100)
        first=pg.image.tobytes(self.render(6500),'RGB')
        self.render(13680);self.render(0)
        self.assertEqual(first,pg.image.tobytes(self.render(6500),'RGB'))

    def test_image_preloaded_and_no_runtime_surface_load_or_scale(self):
        view=self.art.tower_windows
        self.assertTrue(any(image is view.image for image in self.art.images))
        native=NativeCanvas();native.begin()
        with patch('pygame.image.load',side_effect=AssertionError('runtime load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')),\
             patch('pygame.Surface',side_effect=AssertionError('runtime surface')):
            self.art.background(SimpleNamespace(native=native),0,12,6500)
