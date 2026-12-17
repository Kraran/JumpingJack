import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pygame as pg
from jumpingjack import baked_art

ROOT=Path(__file__).resolve().parents[1]
# Largest channel difference accepted between platforms (see below).
PLATFORM_TOLERANCE=2


def bake_tool():
    spec=importlib.util.spec_from_file_location('bake_art_tool',ROOT/'tools'/'bake_art.py')
    module=importlib.util.module_from_spec(spec)
    previous=os.environ.get(baked_art.ENV)
    try:spec.loader.exec_module(module)
    finally:
        if previous is None:os.environ.pop(baked_art.ENV,None)
        else:os.environ[baked_art.ENV]=previous
    return module


class BakedArtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.tool=bake_tool()
        with patch.dict(os.environ,{baked_art.ENV:'0'}):cls.computed=cls.tool.compute_all()
        pg.init();pg.display.set_mode((1,1))

    @classmethod
    def tearDownClass(cls):pg.quit()

    def test_every_saved_bake_matches_the_original_computation(self):
        saved=baked_art.manifest()
        self.assertEqual(sorted(saved),sorted(self.computed),'run python tools/bake_art.py')
        for name,(surfaces,data,inputs) in self.computed.items():
            with self.subTest(name=name):
                loaded=baked_art.load(name,inputs)
                self.assertIsNotNone(loaded,f'{name}: run python tools/bake_art.py')
                images,stored=loaded
                self.assertEqual(stored,data)
                self.assertEqual(len(images),len(surfaces))
                for image,original in zip(images,surfaces):
                    self.assertEqual(image.get_size(),original.get_size())
                    # Opaque scenes (boss victory tableaux) carry no meaningful alpha byte.
                    mode='RGBA' if original.get_flags()&pg.SRCALPHA else 'RGB'
                    saved,computed=pg.image.tobytes(image,mode),pg.image.tobytes(original,mode)
                    if saved!=computed:
                        # pygame's smoothscale is not bit-identical between
                        # Linux and Windows builds: a bake sampled from a
                        # smoothscaled painting may differ by a level or two.
                        # A stale bake differs far more than that.
                        self.assertLessEqual(max(abs(a-b) for a,b in zip(saved,computed)),PLATFORM_TOLERANCE,
                                             f'{name}: run python tools/bake_art.py')

    def test_bavaria_loads_every_bake_without_recomputing_it(self):
        from jumpingjack import castle_route_scenery
        from jumpingjack.bavaria_art import BavariaArt
        from jumpingjack.bridge_water import BridgeWater
        from jumpingjack.castle_drain_water import CastleDrainWater
        from jumpingjack.castle_gate_lights import CastleGateLights
        def forbidden(*args,**kwargs):raise AssertionError('baked art was computed again')
        with patch.object(BridgeWater,'compute',forbidden),patch.object(CastleDrainWater,'compute',forbidden),\
             patch.object(CastleGateLights,'compute',forbidden),\
             patch.object(castle_route_scenery,'compute_supported_structure',forbidden):
            art=BavariaArt.load(ROOT/'assets')
        route=art.castle_route
        for image in (art.bridge_water.atlas,art.bridge_water.mask):
            self.assertIn(pg.image.tobytes(image,'RGBA'),
                          [pg.image.tobytes(s,'RGBA') for s in self.computed['bavaria-bridge-water'][0]])
        self.assertTrue(any(image is art.bridge_water.atlas for image in art.images))
        self.assertEqual(len(route.lights.images),4)
        self.assertTrue(all(image in route.images for image in route.lights.images+route.drain_water.images))
        self.assertEqual(sorted(route.supports),['entrance','retaining-wall','service-courtyard','terrace-garden'])

    def test_missing_or_outdated_bake_is_computed_again(self):
        from jumpingjack.castle_gate_lights import BAKE,CastleGateLights
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(baked_art,'BAKED_DIR',Path(directory)):
                self.assertIsNone(baked_art.load(BAKE,[1,1],Path(directory)))
                gateway=pg.Surface((400,400),pg.SRCALPHA)
                calls=[]
                source=pg.Surface((1600,1600),pg.SRCALPHA);source.fill((9,9,9,255))
                with patch.object(CastleGateLights,'compute',lambda self,image,gate:calls.append(image)):
                    CastleGateLights(lambda:source,gateway)
                self.assertEqual(calls,[source])
            surfaces,data,inputs=self.computed[BAKE]
            baked_art.save(BAKE,surfaces,data,inputs,Path(directory))
            self.assertIsNotNone(baked_art.load(BAKE,inputs,Path(directory)))
            self.assertIsNone(baked_art.load(BAKE,[inputs[0]+1,inputs[1]],Path(directory)))
            with patch.dict(os.environ,{baked_art.ENV:'0'}):
                self.assertIsNone(baked_art.load(BAKE,inputs,Path(directory)))


if __name__=='__main__':unittest.main()
