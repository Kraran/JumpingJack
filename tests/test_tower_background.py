import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import Mock
import pygame as pg
from jumpingjack.tower_art import TowerArt
from jumpingjack.gpu_render import NativeCanvas


class TowerBackgroundTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.images=[]
        for index in range(5):
            image=pg.Surface((1920,1184));image.fill((30+index*35,50+index*20,70))
            for y in range(0,1184,20):pg.draw.line(image,(120+index*10,90,70),(0,y),(1919,y))
            cls.images.append(image)
    @classmethod
    def tearDownClass(cls):pg.quit()

    def render(self,camera):
        native=NativeCanvas();native.begin()
        TowerArt.vertical_variants(native,self.images,camera,.18)
        return native.capture()

    def test_absolute_index_covers_all_five_background_modules(self):
        for index in range(5):
            native=Mock();camera=index*1184/(1.5*.18)
            TowerArt.vertical_variants(native,self.images,camera,.18)
            self.assertIs(native.blit.call_args_list[0].args[0],self.images[index])
            self.assertEqual(native.blit.call_args_list[0].args[1],(0,0))
        native=Mock();TowerArt.vertical_variants(native,self.images,-1,.18)
        self.assertTrue(native.blit.called)

    def test_parallax_is_continuous_across_module_boundary_and_backtracking(self):
        camera=1174/(1.5*.18)
        a=self.render(camera);b=self.render(camera+100)
        self.assertEqual(pg.image.tobytes(a.subsurface((0,27,1920,1000)),'RGB'),
                         pg.image.tobytes(b.subsurface((0,0,1920,1000)),'RGB'))
        self.assertEqual(pg.image.tobytes(a,'RGB'),pg.image.tobytes(self.render(camera),'RGB'))
