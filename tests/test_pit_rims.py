import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
import unittest
import pygame as pg
from jumpingjack.main import level
from jumpingjack.campaign import PLAYABLE_LEVELS
from jumpingjack.pit_darkness import pit_regions
from jumpingjack.pit_rims import PitRims
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas


class PitRimTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.rims=PitRims.load(Path(__file__).resolve().parents[1]/'assets',level)
    @classmethod
    def tearDownClass(cls):pg.quit()

    def test_every_existing_pit_has_two_edges_at_its_actual_floor_heights(self):
        for stage in PLAYABLE_LEVELS:
            platforms,_=level(stage);gaps=pit_regions(platforms,stage);edges=self.rims.edges[stage]
            self.assertEqual(len(edges),len(gaps)*2)
            for (left,right),a,b in zip(gaps,edges[::2],edges[1::2]):
                self.assertEqual((a.x,b.x),(left,right))
                for edge in (a,b):
                    self.assertTrue(any(p.ground and p.y==edge.y and
                        abs((p.x+p.w if edge.direction==1 else p.x)-edge.x)<.01 for p in platforms))
        self.assertTrue(all(self.rims.edges[stage] for stage in (1,3,5,6,7,8,9,10,11,13,14,15)))
        self.assertEqual(self.rims.edges[4],());self.assertEqual(self.rims.edges[12],());self.assertEqual(self.rims.edges[16],())
        # The terrace on the right of this level-08 gap is sixty units higher.
        pair=next((a,b) for a,b in zip(self.rims.edges[8][::2],self.rims.edges[8][1::2]) if a.y!=b.y)
        self.assertEqual(abs(pair[0].y-pair[1].y),60)

    def test_material_variants_have_irregular_contours_and_fit_one_resident_atlas(self):
        self.assertEqual(self.rims.images,[self.rims.atlas])
        self.assertEqual(self.rims.atlas.get_size(),(512,3360))
        for material in ('egypt','temple','marble','rock','castle','quay','concrete','city_stone','castle_approach','royal_hall',
                         'film_0','film_1','film_2','film_3'):
            fingerprints=set()
            for variant in range(4):
                area=self.rims.areas[material,variant,1]
                sprite=self.rims.atlas.subsurface(area)
                fingerprints.add(pg.image.tobytes(sprite,'RGBA'))
                profile=[max((x for x in range(64) if sprite.get_at((x,y)).a>180),default=0) for y in range(20,150)]
                self.assertGreater(max(profile)-min(profile),4)
                self.assertLessEqual(max(profile)-32,12)
            self.assertEqual(len(fingerprints),4)

    def test_forest_rims_vary_and_cover_the_join_on_both_sides(self):
        for direction in (1,-1):
            variants={e.variant for e in self.rims.edges[9] if e.direction==direction}
            self.assertEqual(variants,set(range(self.rims.VARIANTS)))
            for variant in variants:
                sprite=self.rims.atlas.subsurface(self.rims.areas['rock',variant,direction])
                x=self.rims.ANCHOR if direction==1 else sprite.get_width()-1-self.rims.ANCHOR
                self.assertTrue(all(sprite.get_at((x,y)).a==255 for y in range(150)))

    def test_camera_motion_keeps_rims_attached_to_ground_without_drift(self):
        def render(camera):
            native=NativeCanvas();native.begin()
            self.rims.draw(DesignCanvas(native),9,camera)
            return native.capture()
        first=render(3100);second=render(3110)
        self.assertEqual(pg.image.tobytes(first.subsurface((15,930,1800,150)),'RGB'),
                         pg.image.tobytes(second.subsurface((0,930,1800,150)),'RGB'))
        self.assertEqual(pg.image.tobytes(first,'RGB'),pg.image.tobytes(render(3100),'RGB'))
