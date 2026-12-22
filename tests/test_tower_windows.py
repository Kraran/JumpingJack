import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,patch
import pygame as pg
from jumpingjack.new_york_art import NewYorkArt
from jumpingjack.gpu_render import NativeCanvas


class TowerWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.art=NewYorkArt.load(Path(__file__).resolve().parents[1]/'assets')
    @classmethod
    def tearDownClass(cls):pg.quit()

    def render(self,camera,exterior=True,time=0):
        native=NativeCanvas();native.begin()
        if exterior:self.art.background(SimpleNamespace(native=native),0,16,camera,time)
        else:
            with patch.object(self.art.tower_windows,'draw'):
                self.art.background(SimpleNamespace(native=native),0,16,camera)
        return native.capture()

    def test_lamps_city_and_beacons_follow_their_own_planes(self):
        def pixels(frame,area):return pg.image.tobytes(frame.subsurface(area),'RGB')
        for camera,area in ((950,(410,65,90,80)),(3111,(400,400,80,85)),
                            (9333,(680,455,50,100)),(0,(490,32,24,24))):
            self.assertNotEqual(pixels(self.render(camera),area),pixels(self.render(camera,time=.5),area))
        # This register has windows but no lamps. Every glint must stay inside glass.
        a=self.render(6400);b=self.render(6400,time=2.1)
        self.assertNotEqual(pg.image.tobytes(a,'RGB'),pg.image.tobytes(b,'RGB'))
        for pane in self.art.tower_windows.visible_panes(6400):
            pg.draw.rect(a,'black',pane);pg.draw.rect(b,'black',pane)
        self.assertEqual(pg.image.tobytes(a,'RGB'),pg.image.tobytes(b,'RGB'))

    def test_roof_lantern_and_reflection_animate_on_the_terrace(self):
        from jumpingjack.tower_art import VerticalCanvas
        def render(camera,time):
            native=NativeCanvas();native.begin()
            self.art.platform(VerticalCanvas(native,camera),SimpleNamespace(kind='city_roof'),0,16,time)
            return native.capture()
        a,b,c=render(0,0),render(0,2.4),render(10,0)
        for area in (pg.Rect(180,130,70,62),pg.Rect(160,338,150,40)):
            original=pg.image.tobytes(a.subsurface(area),'RGB')
            self.assertNotEqual(original,pg.image.tobytes(b.subsurface(area),'RGB'))
            self.assertEqual(original,pg.image.tobytes(c.subsurface(area.move(0,-15)),'RGB'))

    def test_only_panes_change_including_mirrored_register_and_joins(self):
        for camera in (0,1200,3000,5000,6500,9000,11000,13680):
            original=self.render(camera,False);actual=self.render(camera)
            if list(self.art.tower_windows.visible_panes(camera)):
                self.assertNotEqual(pg.image.tobytes(original,'RGB'),pg.image.tobytes(actual,'RGB'),camera)
            for pane in self.art.tower_windows.visible_panes(camera):
                pg.draw.rect(original,(0,0,0),pane);pg.draw.rect(actual,(0,0,0),pane)
            self.assertEqual(pg.image.tobytes(original,'RGB'),pg.image.tobytes(actual,'RGB'),camera)

    def test_city_moves_at_a_different_speed_from_window_frames(self):
        first=self.render(6500).subsurface((0,36,1920,1044)).copy()
        second=self.render(6600).subsurface((0,0,1920,1044)).copy()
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
            self.art.background(SimpleNamespace(native=native),0,16,6500)
