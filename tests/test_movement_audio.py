import os
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock,call

os.environ['SDL_AUDIODRIVER']='dummy'
import pygame as pg
from jumpingjack import movement_audio as audio
from jumpingjack.energy import SolarEnergy
from jumpingjack.hero_physics import Hero
from jumpingjack.level_geometry import Platform
from jumpingjack.solar import SolarRay
from jumpingjack.terrain import DuneGround

DT=1/120


class MovementAudioTests(unittest.TestCase):
    def setUp(self):
        self.game=SimpleNamespace(hero=Hero(),energy=SolarEnergy(),solar=SolarRay(),sound=Mock(),level_id=1)

    def advance(self,platforms,held=False):
        g=self.game
        g.hero.update(DT,0,held,False,platforms,allow_glide=g.energy.can_glide)
        audio.movement(g,DT)

    def test_surface_and_height_one_shot(self):
        g=self.game
        for height,kind,name in ((159,'rock','land_stone'),(160,'film_wood','land_medium_wood'),
                                 (280,'city_steel','land_heavy_metal'),(240,'greek_floor','land_medium_marble'),
                                 (200,'sewer_floor','land_medium_concrete')):
            with self.subTest(kind=kind):
                g.hero=Hero(100,620-height)
                floor=[Platform(0,620,500,40,kind=kind)]
                for _ in range(160):self.advance(floor)
                g.sound.assert_called_once_with(name+'_0')
                g.sound.reset_mock()
        g.hero=Hero(100,620)
        for _ in range(40):self.advance([Platform(0,620,500,40,True)])
        g.sound.assert_not_called()

    def test_dune_and_variation(self):
        g=self.game
        dune=DuneGround(0,500)
        g.hero=Hero(100,dune.height_at(100)-90)
        for _ in range(100):self.advance([dune])
        g.hero.vy=-500
        g.hero.grounded=False
        for _ in range(140):self.advance([dune])
        self.assertEqual(g.sound.call_args_list,[call('land_sand_0'),call('land_sand_1')])

    def test_silent_glide_soft_touchdown_and_exhaustion(self):
        g=self.game
        g.hero=Hero(100,240)
        floor=[Platform(0,620,500,40,True)]
        for _ in range(510):self.advance(floor,True)
        self.assertEqual(g.sound.call_args_list,[call('land_sand_0')])
        g.sound.reset_mock()
        g.hero=Hero(100,240)
        g.energy.value=.5
        for _ in range(30):self.advance([],True)
        self.assertEqual(g.sound.call_args_list,[call('glide_empty')])

    def test_rejection_and_recharge(self):
        g=self.game
        for difficulty in ('novice','normal','veteran'):
            g.energy.difficulty=difficulty
            g.energy.value=g.energy.ray_cost-11
            g.solar=SolarRay()
            for _ in range(55):audio.update_ray(g,DT,True)
            for _ in range(4):
                before=g.energy.value
                g.energy.collect()
                audio.recharge(g,before)
            self.assertEqual(g.sound.call_args_list,[call('ray_empty'),call('ray_ready')])
            g.sound.reset_mock()

    def test_mixer_loads_every_clip(self):
        if not pg.mixer.get_init():
            pg.mixer.init()
            self.addCleanup(pg.mixer.quit)
        sounds=audio.load(Path(__file__).resolve().parents[1]/'assets/audio/movement')
        self.assertEqual(len(sounds),39)
        for sound in sounds.values():self.assertGreater(sound.get_length(),.2)
