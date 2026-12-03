import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import Mock
import pygame as pg
from jumpingjack.dune_shadow import DuneShadow
from jumpingjack.terrain import DuneGround
from jumpingjack.rendering import pixel


class DuneShadowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1));cls.shadow=DuneShadow()
    @classmethod
    def tearDownClass(cls):pg.quit()

    def test_shadow_follows_both_slopes_crests_and_valleys_without_floating(self):
        ground=DuneGround(4290,1760)
        for x in (5060,5310,5480,5560):
            canvas=Mock();self.shadow.draw(canvas,ground,x,4800)
            calls=canvas.native.blit.call_args_list
            self.assertEqual(len(calls),48)
            for call in calls:
                image,(px,py),(col,top,width,height)=call.args
                self.assertIs(image,self.shadow.image)
                self.assertEqual(py,pixel(ground.height_at((px+7200)/1.5)*1.5))
                self.assertEqual((top,width,height),(0,1,8))
            if x in (5310,5560):self.assertGreater(abs(calls[0].args[1][1]-calls[-1].args[1][1]),10)

    def test_camera_moves_shadow_with_sand_and_bank_clips_to_dry_ground(self):
        ground=DuneGround(0,700);a=Mock();b=Mock()
        self.shadow.draw(a,ground,698,0);self.shadow.draw(b,ground,698,10)
        self.assertEqual(len(a.native.blit.call_args_list),len(b.native.blit.call_args_list))
        self.assertLess(len(a.native.blit.call_args_list),48)
        for first,second in zip(a.native.blit.call_args_list,b.native.blit.call_args_list):
            self.assertEqual(first.args[1][0]-second.args[1][0],15)
            self.assertLess(first.args[1][0],1050)
            self.assertEqual(first.args[1][1],second.args[1][1])

    def test_shadow_has_soft_edges_and_needs_no_runtime_image_changes(self):
        shadow=self.shadow;before=pg.image.tobytes(shadow.image,'RGBA')
        self.assertLess(shadow.image.get_at((0,0)).a,shadow.image.get_at((24,0)).a)
        self.assertLess(shadow.image.get_at((24,7)).a,shadow.image.get_at((24,0)).a)
        shadow.draw(Mock(),DuneGround(4290,1760),5480,5000)
        self.assertEqual(before,pg.image.tobytes(shadow.image,'RGBA'))
