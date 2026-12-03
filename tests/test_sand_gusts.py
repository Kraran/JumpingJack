import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.sand_gusts import SandGusts,DuneDrifts
from jumpingjack.terrain import sand_height
from jumpingjack.desert_level import RIVER,ROCKS
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas


class SandGustTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1));cls.gusts=SandGusts()
    @classmethod
    def tearDownClass(cls):pg.quit()

    def render(self,camera,time):
        native=NativeCanvas();canvas=DesignCanvas(native);native.begin()
        self.gusts.draw(canvas,camera,time)
        return native.capture()

    def test_rare_sites_only_on_dry_sand_with_invisible_endpoints(self):
        self.assertLess(self.gusts.DURATION/self.gusts.PERIOD,.08)
        for site in self.gusts.sites:
            self.assertFalse(RIVER[0]-90<site.x<RIVER[1]+90)
            self.assertFalse(any(left-90<site.x<left+width+90 for left,_,width in ROCKS))
            self.assertLessEqual(max(site.atlas.get_size()),4096)
            for index in (0,self.gusts.FRAMES-1):
                w,h=self.gusts.CELL
                self.assertEqual(pg.mask.from_surface(site.atlas.subsurface((index%8*w,index//8*h,w,h)),0).count(),0)

    def test_sand_lift_tracks_ground_at_full_camera_speed(self):
        site=self.gusts.sites[2];time=site.start+.8;camera=site.x-600
        a=self.render(camera,time);b=self.render(camera+10,time)
        self.assertLess(pg.mask.from_threshold(a,a.get_at((0,0)),(1,1,1,255)).count(),a.get_width()*a.get_height())
        self.assertEqual(pg.image.tobytes(a.subsurface((15,0,1800,1080)),'RGB'),
                         pg.image.tobytes(b.subsurface((0,0,1800,1080)),'RGB'))

    def test_repeat_and_frozen_time_are_deterministic_without_runtime_transforms(self):
        site=self.gusts.sites[2];time=site.start+.8;camera=site.x-600
        with patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime transform')):
            a=pg.image.tobytes(self.render(camera,time),'RGB')
            self.assertEqual(a,pg.image.tobytes(self.render(camera,time),'RGB'))
            self.assertEqual(a,pg.image.tobytes(self.render(camera,time+self.gusts.PERIOD),'RGB'))
            self.assertNotEqual(a,pg.image.tobytes(self.render(camera,time+.4),'RGB'))


class DuneDriftTests(SandGustTests):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1));cls.gusts=DuneDrifts()

    def test_material_motion_stays_inside_sand_below_the_crest(self):
        gusts=self.gusts;w,h=gusts.CELL;ox,oy=gusts.PIVOT
        for site in gusts.sites:
            index=gusts.FRAMES//2
            mask=pg.mask.from_surface(site.atlas.subsurface((index%8*w,index//8*h,w,h)),0)
            self.assertGreater(mask.count(),0)
            for px in range(w):
                for py in range(h):
                    if not mask.get_at((px,py)):continue
                    world_x=site.x+(px-ox)/1.5
                    world_y=sand_height(site.x)+(py-oy)/1.5
                    self.assertGreater(world_y-sand_height(world_x),12)
                    self.assertLess(world_y,760)
