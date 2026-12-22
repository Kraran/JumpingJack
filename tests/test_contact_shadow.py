import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from types import SimpleNamespace as Platform
from unittest.mock import Mock,patch
import unittest
import pygame as pg
from jumpingjack.contact_shadow import ContactShadow
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas
from jumpingjack.tower_art import VerticalCanvas
from jumpingjack.terrain import DuneGround


class ContactShadowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1));cls.shadow=ContactShadow()
    @classmethod
    def tearDownClass(cls):pg.quit()

    def render(self,platforms,x,y=300):
        native=NativeCanvas();native.surface.fill((0,0,0))
        self.shadow.draw(DesignCanvas(native),platforms,x,y,x,y)
        image=native.surface.copy();native.release();return image

    def test_platform_edges_crop_the_original_ellipse_without_squeezing_it(self):
        platform=Platform(x=100,y=300,w=100)
        for x in (96,100,104,196,200,204):
            image=self.render([platform],x)
            left=round(x*1.5)-24
            for column in range(48):
                for row in range(8):
                    px=left+column;py=447+row
                    source=self.shadow.image.get_at((column,row))
                    expected=source[:3] if source.a and 150<=px<300 else (0,0,0)
                    self.assertEqual(image.get_at((px,py))[:3],expected,(x,column,row))

    def test_rock_shadow_matches_platform_at_visible_ledge_not_base(self):
        from jumpingjack.terrain import rock_span
        for width in (240,300,360):
            rock=Platform(x=100,y=300,w=width,kind='rock')
            left,right=rock_span(rock,rock.y)
            ledge=Platform(x=left,y=300,w=right-left)
            for x in (left-4,left+4,right-4,right+4):
                actual=self.render([rock],x)
                expected=self.render([ledge],x)
                self.assertEqual(pg.image.tobytes(actual,'RGB'),pg.image.tobytes(expected,'RGB'))

    def test_a_real_gap_stays_empty_even_between_two_same_height_supports(self):
        image=self.render([Platform(x=100,y=300,w=90),Platform(x=200,y=300,w=80)],195)
        self.assertTrue(all(image.get_at((x,y))[:3]==(0,0,0) for x in range(285,300) for y in range(447,455)))
        self.assertNotEqual(image.get_at((282,450))[:3],(0,0,0))
        self.assertNotEqual(image.get_at((302,450))[:3],(0,0,0))

    def test_adjacent_floor_pieces_match_one_continuous_floor(self):
        pieces=[Platform(x=100,y=300,w=100),Platform(x=200,y=300,w=100)]
        self.assertEqual(pg.image.tobytes(self.render(pieces,200),'RGB'),
                         pg.image.tobytes(self.render([Platform(x=100,y=300,w=200)],200),'RGB'))

    def test_lower_platforms_and_dunes_do_not_receive_a_floating_flat_shadow(self):
        canvas=Mock()
        self.shadow.draw(canvas,[Platform(x=0,y=400,w=1000),DuneGround(0,700)],200,300,200,300)
        canvas.native.blit.assert_not_called()

    def test_camera_offsets_and_vertical_towers_preserve_the_clipped_source(self):
        platform=Platform(x=100,y=-300,w=100)
        canvas=Mock();self.shadow.draw(canvas,[platform],200,-300,50,-300)
        first=canvas.native.blit.call_args.args
        native=Mock();self.shadow.draw(VerticalCanvas(native,-500),[platform],200,-300,50,-300)
        second=native.blit.call_args.args
        self.assertEqual(first[2],second[2]);self.assertEqual(first[1][0],second[1][0])
        self.assertEqual(second[1][1]-first[1][1],750)

    def test_rendering_never_changes_or_allocates_shadow_images(self):
        original=pg.image.tobytes(self.shadow.image,'RGBA')
        with patch('jumpingjack.contact_shadow.pg.Surface',side_effect=AssertionError('runtime allocation')):
            self.shadow.draw(Mock(),[Platform(x=0,y=300,w=200)],200,300,180,300)
        self.assertEqual(original,pg.image.tobytes(self.shadow.image,'RGBA'))


if __name__=='__main__':unittest.main()
