import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
import unittest
from unittest.mock import Mock,patch
import pygame as pg
from jumpingjack.new_york_art import NewYorkArt,region_blit
from jumpingjack.gpu_render import NativeCanvas,SCALE
from jumpingjack.rendering import pixel


class HallWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.art=NewYorkArt.load(Path(__file__).resolve().parents[1]/'assets')
    @classmethod
    def tearDownClass(cls):pg.quit()

    def render(self,camera,exterior=True):
        native=NativeCanvas();native.begin()
        if exterior:self.art.horizontal(native,camera,15)
        else:region_blit(native,self.art.far[15],-pixel(camera*SCALE*.08))
        return native.capture()

    def cover_glass(self,image,camera):
        for pane in self.art.hall_windows.panes:
            pg.draw.rect(image,(0,0,0),pane.move(-pixel(camera*SCALE*.08),0))

    def test_only_glass_changes_and_no_technical_layer_covers_the_hall(self):
        for camera in (0,7500,10500,13120):
            original=self.render(camera,False);actual=self.render(camera)
            if camera:self.assertNotEqual(pg.image.tobytes(original,'RGB'),pg.image.tobytes(actual,'RGB'),camera)
            self.cover_glass(original,camera);self.cover_glass(actual,camera)
            self.assertEqual(pg.image.tobytes(original,'RGB'),pg.image.tobytes(actual,'RGB'),camera)

    def test_city_moves_differently_while_frames_remain_attached_to_wall(self):
        first=self.render(9000).subsurface((12,0,1908,1080)).copy()
        second=self.render(9100).subsurface((0,0,1908,1080)).copy()
        self.assertNotEqual(pg.image.tobytes(first,'RGB'),pg.image.tobytes(second,'RGB'))
        self.cover_glass(first,9100);self.cover_glass(second,9100)
        self.assertEqual(pg.image.tobytes(first,'RGB'),pg.image.tobytes(second,'RGB'))

    def test_every_camera_crop_stays_inside_the_preloaded_panorama(self):
        view=self.art.hall_windows;count=0
        for camera in range(0,13121,160):
            native=Mock();view.draw(native,camera,pixel(camera*SCALE*.08))
            for call in native.blit.call_args_list:
                image,dest,source=call.args
                self.assertIs(image,view.image)
                self.assertTrue(image.get_rect().contains(source))
                self.assertTrue(pg.Rect(0,0,1920,1080).contains(pg.Rect(dest,source.size)))
                count+=1
        self.assertGreater(count,0)

    def test_scrolling_back_returns_to_the_identical_view(self):
        first=pg.image.tobytes(self.render(9000),'RGB')
        self.render(13120);self.render(0)
        self.assertEqual(first,pg.image.tobytes(self.render(9000),'RGB'))

    def test_draw_uses_resident_images_without_loading_or_creating_surfaces(self):
        native=NativeCanvas();native.begin()
        self.assertTrue(any(image is self.art.hall_windows.image for image in self.art.images))
        with patch('pygame.image.load',side_effect=AssertionError('runtime load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')),\
             patch('pygame.Surface',side_effect=AssertionError('runtime surface')):
            self.art.horizontal(native,10500,15)
