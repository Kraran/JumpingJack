import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import level
from jumpingjack.new_york_art import NewYorkArt
from jumpingjack.bavaria_art import BavariaArt
from jumpingjack.gpu_render import NativeCanvas
from jumpingjack.tower_art import VerticalCanvas


class TowerEdgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.art=NewYorkArt.load(Path(__file__).resolve().parents[1]/'assets')
        cls.walls=[p for p in level(16)[0] if p.kind=='city_wall']
    @classmethod
    def tearDownClass(cls):pg.quit()

    def render(self,camera):
        native=NativeCanvas();native.begin();canvas=VerticalCanvas(native,camera)
        for wall in self.walls:self.art.structure(canvas,wall,camera)
        return native.capture()

    def test_columns_cover_collision_faces_and_leave_playfield_clear(self):
        original=NativeCanvas();original.begin();original=original.capture()
        image=self.render(5000)
        self.assertEqual(pg.image.tobytes(image.subsurface((114,0,1692,1080)),'RGB'),
                         pg.image.tobytes(original.subsurface((114,0,1692,1080)),'RGB'))
        for x in (0,95,1824,1919):
            self.assertNotEqual(pg.image.tobytes(image.subsurface((x,0,1,1080)),'RGB'),
                                pg.image.tobytes(original.subsurface((x,0,1,1080)),'RGB'))

    def test_vertical_scroll_tracks_world_including_variant_joins(self):
        for camera in (0,470,5000,13660):
            first=self.render(camera);second=self.render(camera+10)
            for x in (0,1806):
                self.assertEqual(pg.image.tobytes(first.subsurface((x,15,114,1050)),'RGB'),
                                 pg.image.tobytes(second.subsurface((x,0,114,1050)),'RGB'),camera)

    def test_return_to_camera_has_no_accumulated_drift(self):
        first=pg.image.tobytes(self.render(5000),'RGB')
        self.render(13680);self.render(0)
        self.assertEqual(first,pg.image.tobytes(self.render(5000),'RGB'))

    def test_atlas_is_resident_and_drawing_creates_no_images(self):
        edges=self.art.tower_edges
        self.assertTrue(any(image is edges.atlas for image in self.art.images))
        native=NativeCanvas();native.begin();canvas=VerticalCanvas(native,5000)
        with patch('pygame.image.load',side_effect=AssertionError('runtime load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')),\
             patch('pygame.Surface',side_effect=AssertionError('runtime surface')):
            for wall in self.walls:self.art.structure(canvas,wall,5000)


class BavarianTowerEdgeTests(TowerEdgeTests):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.art=BavariaArt.load(Path(__file__).resolve().parents[1]/'assets')
        cls.walls=[p for p in level(12)[0] if p.kind=='bavarian_wall']
