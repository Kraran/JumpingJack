import os
os.environ['SDL_VIDEODRIVER']='dummy'
import unittest
import pygame as pg
from jumpingjack.gpu_render import NativeCanvas
from jumpingjack.menu_atmosphere import TitleAtmosphere,WIND


class TitleAtmosphereTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.display.init()
        pg.display.set_mode((1,1))
        cls.source=pg.Surface((1920,1080)).convert()
        for x in range(1920):pg.draw.line(cls.source,(x%240,110,60),(x,0),(x,1079))

    @classmethod
    def tearDownClass(cls):pg.display.quit()

    def test_motion_stays_in_sky_and_wraps_smoothly(self):
        canvas=NativeCanvas()
        for world,anchor in enumerate(((1100,710),(1128,224),(1042,218),(1032,208),(1232,116))):
            with self.subTest(world=world):
                fx=TitleAtmosphere(self.source,world)
                canvas.blit(self.source,(0,0))
                def frame(offset,fx=fx,anchor=anchor,speed=WIND[world]):
                    fx.clouds(canvas,offset/speed)
                    self.assertEqual(canvas.surface.get_at(anchor),self.source.get_at(anchor))
                    return canvas.surface.get_at((1550,50)).r
                self.assertNotEqual(frame(28),frame(42))
                self.assertLessEqual(abs(frame(71.99)-frame(72.01)),2)
                self.assertEqual(frame(30),frame(102))

    def test_light_changes_without_modifying_assets_or_allocating_new_textures(self):
        canvas=NativeCanvas()
        for world in range(5):
            fx=TitleAtmosphere(self.source,world)
            images=tuple(fx.images)
            def frame(t,fx=fx):
                canvas.begin()
                fx.lights(canvas,t)
                return pg.image.tobytes(pg.transform.smoothscale(canvas.surface,(160,90)),'RGB')
            first=frame(0.)
            self.assertNotEqual(first,frame(3.))
            self.assertEqual(first,frame(0.))
            self.assertEqual(images,tuple(fx.images))
            self.assertTrue(all(sprite.get_alpha()==255 for sprite in images[1:]))
