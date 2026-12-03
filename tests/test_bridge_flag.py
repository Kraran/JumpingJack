import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.gpu_render import NativeCanvas
from jumpingjack.rendering import pixel
from jumpingjack.new_york_art import NewYorkArt,region_blit


class BridgeFlagTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.art=NewYorkArt.load(Path(__file__).resolve().parents[1]/'assets')
    @classmethod
    def tearDownClass(cls):pg.quit()

    def render(self,camera,time):
        native=NativeCanvas();native.begin()
        region_blit(native,self.art.far[13],-400-pixel(camera*.12))
        self.art.flag.draw(native,camera,time)
        return native.capture()

    def test_cloth_moves_but_pole_crown_and_landscape_stay_fixed(self):
        flag=self.art.flag;camera=11456
        a=self.render(camera,0);b=self.render(camera,.8)
        left=flag.LEFT-400-pixel(camera*.12)
        pole=(left+24,flag.TOP,10,flag.HEIGHT)
        self.assertNotEqual(pg.image.tobytes(a,'RGB'),pg.image.tobytes(b,'RGB'))
        self.assertEqual(pg.image.tobytes(a.subsurface(pole),'RGB'),pg.image.tobytes(b.subsurface(pole),'RGB'))
        self.assertEqual(pg.image.tobytes(a.subsurface((0,150,1920,930)),'RGB'),
                         pg.image.tobytes(b.subsurface((0,150,1920,930)),'RGB'))

    def test_loop_and_intermediate_frames_are_deterministic(self):
        flag=self.art.flag
        first=pg.image.tobytes(self.render(11456,0),'RGB')
        self.assertEqual(first,pg.image.tobytes(self.render(11456,flag.PERIOD),'RGB'))
        half=flag.PERIOD/flag.FRAMES/2
        self.assertNotEqual(first,pg.image.tobytes(self.render(11456,half),'RGB'))
        self.assertEqual(pg.image.tobytes(self.render(11456,.43),'RGB'),pg.image.tobytes(self.render(11456,.43),'RGB'))
        self.assertAlmostEqual(flag.sample(half)[2],.5)

    def test_flag_follows_its_pole_in_the_far_parallax_plane(self):
        a=self.render(10000,.43);b=self.render(10100,.43)
        self.assertEqual(pg.image.tobytes(a.subsurface((12,45,1800,105)),'RGB'),
                         pg.image.tobytes(b.subsurface((0,45,1800,105)),'RGB'))

    def test_draw_uses_only_the_preloaded_atlas_without_loading_or_allocation(self):
        flag=self.art.flag;native=NativeCanvas();native.begin()
        self.assertIn(flag.atlas,self.art.images)
        with patch('pygame.image.load',side_effect=AssertionError('lazy load')),\
             patch('pygame.Surface',side_effect=AssertionError('surface during draw')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('scale during draw')):
            flag.draw(native,11456,.43)
