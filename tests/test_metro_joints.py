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

    def test_rail_spans_overlap_and_keep_the_deck_solid_through_every_joint(self):
        # Since v1.2.0 the elevated rail is a row of 980px spans every 960px:
        # each 20px overlap hides the anti-aliased edges of its neighbour.
        street=self.art.street_scenery;rail=street.rail_spans[0][0]
        xs=[x for _,x,_ in street.rail_spans]
        self.assertTrue(all(image is rail and y==street.rail_top for image,_,y in street.rail_spans))
        self.assertEqual({b-a for a,b in zip(xs,xs[1:])},{960})
        self.assertGreaterEqual(rail.get_width(),980)
        self.assertLessEqual(xs[0],0)
        extent=max(x+image.get_width() for image,x,_ in self.layer.objects)
        self.assertGreaterEqual(xs[-1]+rail.get_width(),extent-1440)
        strip=pg.Surface((xs[-1]+rail.get_width()-xs[0],47),pg.SRCALPHA)
        for x in xs:strip.blit(rail,(x-xs[0],0))
        alpha=pg.image.tobytes(strip,'RGBA')[3::4]
        # Skip only the outer anti-aliased edges of the first and last spans.
        width=strip.get_width()
        for y in range(47):
            row=alpha[y*width+16:(y+1)*width-16]
            self.assertGreaterEqual(min(row),230,y)

    def test_all_panel_transitions_scroll_without_loading_or_phase_changes(self):
        def render(camera):
            native=NativeCanvas();native.begin();self.layer.draw(native,camera);return native.capture()
        with patch('pygame.image.load',side_effect=AssertionError('runtime image')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')):
            for camera in (7900,15900,23900):
                first=render(camera);second=render(camera+100)
                self.assertEqual(pg.image.tobytes(first.subsurface((36,374,1884,80)),'RGB'),
                                 pg.image.tobytes(second.subsurface((0,374,1884,80)),'RGB'),camera)
