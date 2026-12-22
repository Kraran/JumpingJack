import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from pathlib import Path
import pygame as pg
from jumpingjack.bavaria_art import BavariaArt
from jumpingjack.main import level
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas


class BridgeWaterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.art=BavariaArt.load(Path(__file__).resolve().parents[1]/'assets')
        cls.bridge=next(p for p in level(9)[0] if p.kind=='bavarian_bridge')

    @classmethod
    def tearDownClass(cls):pg.quit()

    def render(self,camera,time):
        native=NativeCanvas();canvas=DesignCanvas(native);native.begin()
        self.art.platform(canvas,self.bridge,camera,9)
        self.art.water(canvas,self.bridge,camera,time)
        return native.capture()

    def test_all_five_ravines_cover_the_full_drop_without_a_black_rectangle(self):
        from jumpingjack.pit_darkness import pit_regions
        art=self.art.ravine
        gaps=pit_regions(level(9)[0],9)
        self.assertEqual(len(gaps),5)
        self.assertEqual(len(art.pieces),len(gaps)+1)
        for (left,right),(x,y,image) in zip(gaps,art.pieces):
            self.assertEqual((x,image.get_width(),y+image.get_height()),(left,(right-left)*1.5,1080))
            lower=image.subsurface((0,930-y,image.get_width(),150))
            self.assertEqual(pg.mask.from_surface(lower,240).count(),150*image.get_width())
            self.assertGreater(len({tuple(lower.get_at((u,130))) for u in range(0,image.get_width(),4)}),20)
            self.assertEqual(y,930-16)
            for u in (0,image.get_width()//2,image.get_width()-1):
                self.assertEqual(image.get_at((u,0)).a,0)
            self.assertEqual(image.get_at((0,14)).a,0)
            self.assertGreater(image.get_at((image.get_width()//2,14)).a,230)
            self.assertIn(image,self.art.images)

    def test_no_sky_or_slivers_of_water_behind_the_archways(self):
        from itertools import groupby
        left,y,background=self.art.ravine.pieces[-1]
        self.assertEqual(left,self.bridge.x)
        for v in (75,105,130):
            gaps=[]
            for opening,columns in groupby(range(self.art.bridge.get_width()),
                                          lambda x,v=v:self.art.bridge.get_at((x,v)).a<128):
                if opening:
                    section=list(columns)
                    gaps.append(len(section))
                    for x in section:self.assertGreater(background.get_at((x,930-y+v)).a,245)
            self.assertEqual(len(gaps),7)
            self.assertGreater(min(gaps),120)

    def test_current_moves_but_deck_and_both_abutments_are_unchanged(self):
        for camera,edge in ((3100,1260),(5000,975-96)):
            a=self.render(camera,0);b=self.render(camera,.8)
            self.assertNotEqual(pg.image.tobytes(a,'RGB'),pg.image.tobytes(b,'RGB'))
            cap=(edge,930,96,150)
            self.assertEqual(pg.image.tobytes(a.subsurface(cap),'RGB'),pg.image.tobytes(b.subsurface(cap),'RGB'))
            self.assertEqual(pg.image.tobytes(a.subsurface((0,930,1920,86)),'RGB'),
                             pg.image.tobytes(b.subsurface((0,930,1920,86)),'RGB'))

    def test_water_remains_attached_to_bridge_during_camera_motion(self):
        a=self.render(4000,.43);b=self.render(4010,.43)
        self.assertEqual(pg.image.tobytes(a.subsurface((15,930,1800,150)),'RGB'),
                         pg.image.tobytes(b.subsurface((0,930,1800,150)),'RGB'))

    def test_loop_and_frozen_time_are_deterministic_and_frames_are_preloaded(self):
        stream=self.art.bridge_water
        self.assertEqual(stream.atlas.get_size(),(2565,4096))
        self.assertLessEqual(max(stream.atlas.get_size()),4096)
        self.assertTrue(any(image is stream.atlas for image in self.art.images))
        a=pg.image.tobytes(self.render(4000,0),'RGB')
        self.assertEqual(a,pg.image.tobytes(self.render(4000,stream.PERIOD),'RGB'))
        first=self.render(4000,.43);again=self.render(4000,.43)
        self.assertEqual(pg.image.tobytes(first,'RGB'),pg.image.tobytes(again,'RGB'))
        self.assertNotEqual(a,pg.image.tobytes(self.render(4000,stream.PERIOD/stream.FRAMES/2),'RGB'))

    def test_stone_piers_and_oak_joints_stay_fixed_while_only_water_moves(self):
        stream=self.art.bridge_water
        a=self.render(4000,.1);b=self.render(4000,.9)
        protected=0
        for x in range(1920):
            for y in range(stream.HEIGHT):
                if stream.mask.get_at((x+90,y)).a==0:
                    self.assertEqual(a.get_at((x,930+stream.TOP+y)),b.get_at((x,930+stream.TOP+y)))
                    protected+=1
        self.assertGreater(protected,1000)
        for joint in (855,1710):
            for x in range(joint-5,joint+6):
                self.assertGreater(self.art.bridge.get_at((x,18)).a,220)

    def test_water_draw_allocates_no_surfaces_or_textures(self):
        from unittest.mock import patch
        native=NativeCanvas();native.begin();canvas=DesignCanvas(native)
        with patch('pygame.Surface',side_effect=AssertionError('runtime surface')),\
             patch('pygame.image.load',side_effect=AssertionError('runtime load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')):
            self.art.platform(canvas,self.bridge,4000,9)
            self.art.water(canvas,self.bridge,4000,.43)

    def test_upper_water_edge_is_uneven_animated_and_has_no_static_flat_band(self):
        stream=self.art.bridge_water
        eligible=[x for x in range(96,stream.width-96,3)
                  if all(stream.mask.get_at((x,y)).a==255 for y in range(24))]
        self.assertGreater(len(eligible),100)
        profiles=[]
        for frame in (0,16):
            heights=[next(y for y in range(24) if stream.atlas.get_at((x,frame*64+y)).a>128)
                     for x in eligible]
            self.assertGreater(max(heights)-min(heights),6)
            profiles.append(heights)
        self.assertNotEqual(*profiles)
        for x in eligible:
            self.assertEqual(self.art.bridge.get_at((x,stream.TOP)).a,0)
            self.assertEqual(stream.atlas.get_at((x,0)).a,0)

    def test_abutments_taper_into_the_bridge_and_keep_solid_pit_edges(self):
        for index,image in enumerate(self.art.bridge_abutments):
            if index:image=pg.transform.flip(image,True,False)
            edge=[max(x for x in range(image.get_width()) if image.get_at((x,y)).a>180)
                  for y in range(image.get_height())]
            self.assertGreater(max(edge)-min(edge),40)
            self.assertGreater(edge[-1],edge[0]+35)
            for y in range(150):self.assertEqual(image.get_at((0,y)).a,255)
            self.assertEqual(image.get_at((223,75)).a,0)
