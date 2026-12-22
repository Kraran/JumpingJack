import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock

from jumpingjack import fauna,malibu_level,desert_level,sewer_levels
from jumpingjack.campaign import CONFIGS
from jumpingjack.crocodile import Crocodile,create_crocodiles
from jumpingjack.level_geometry import level,Platform
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.savegame import capture


class WildlifeTests(unittest.TestCase):
    def test_rat_returns_quietly_between_visits(self):
        rat,=fauna.residents(13,secret=True,sewer_stage=2)
        sound=Mock()
        hero=Hero(rat.home-90,rat.floor)
        for _ in range(120):rat.update(STEP,hero,sound)
        self.assertGreater(rat.x,rat.home)
        hero.x-=500
        for _ in range(600):rat.update(STEP,hero,sound)
        self.assertEqual(rat.x,rat.home)
        sound.assert_called_once_with('fauna_rat',rat.home)

    def test_one_rat_per_sewer_with_a_clear_escape_in_both_directions(self):
        for stage,config in sewer_levels.LEVELS.items():
            platforms,gems=config.build(Platform)
            rat,=fauna.residents(13,secret=True,sewer_stage=stage)
            self.assertEqual(rat.kind,'rat')
            x,y=rat.home,rat.floor
            reach=fauna.RANGE['rat']+25
            self.assertTrue(any(not p.spiked and p.y==y and p.x+reach<=x<=p.x+p.w-reach
                                for p in platforms),stage)
            for left,right in ((c[3],c[4]) for c in config.CROCODILES if c[5]==y):
                self.assertTrue(x+reach<left or x-reach>right)
            for obj_x,obj_y in (*config.VASES,*gems,*config.MEDALLIONS):
                self.assertTrue(abs(obj_x-x)>reach or abs(obj_y-y)>70,(stage,obj_x,obj_y))
            for enemy in config.SCORPIONS+config.HOPLITES:
                if enemy[-2]==y:
                    self.assertTrue(x+reach<enemy[1]-65 or x-reach>enemy[2]+65)

    def test_sparse_population_and_fennec_outside_every_crocodile_bank(self):
        counts=[len(sites) for _,sites in fauna.SITES.values()]
        self.assertLessEqual(max(counts),2)
        self.assertGreater(counts.count(1),len(counts)/2)
        for number in (1,2):
            animals=fauna.residents(number)
            self.assertEqual([a.kind for a in animals],['fennec'])
            crocs=create_crocodiles() if number==1 else [Crocodile(*spawn) for spawn in desert_level.CROCODILES]
            for croc in crocs:
                self.assertFalse(croc.floor_left-24<=animals[0].home<=croc.floor_right+24)

    def test_walking_below_a_perch_does_not_trigger_a_call(self):
        for number in (1,2,5,8):
            animal=fauna.residents(number)[0]
            sound=Mock()
            animal.update(STEP,Hero(animal.home,620),sound)
            sound.assert_not_called()
            animal.update(STEP,Hero(animal.home,animal.floor),sound)
            sound.assert_called_once()

    def test_acropolis_cat_and_bridge_frog(self):
        cat,=fauna.residents(8)
        self.assertEqual(cat.kind,'cat')
        self.assertFalse(fauna.residents(8,secret=True))
        forest,bridge=fauna.residents(9)
        self.assertEqual((forest.kind,bridge.kind),('frog','frog'))
        self.assertEqual(forest.home,2570)
        support,=[p for p in level(9)[0] if p.kind=='bavarian_bridge']
        self.assertEqual(bridge.floor,support.y)
        margin=fauna.RANGE['frog']+24
        self.assertTrue(support.x+margin<=bridge.home<=support.x+support.w-margin)

    def test_pigeons_clear_girders_with_wings_raised(self):
        platforms,_=level(13)
        birds=fauna.residents(13,platforms=platforms)
        self.assertGreater(len({bird.ceiling for bird in birds}),1)
        for bird in birds:
            self.assertGreater(bird.ceiling,30)
            for p in platforms:
                if p.ground:continue
                if p.x-188<bird.home<p.x+p.w+188:
                    self.assertLess(p.y+p.h,620-bird.ceiling-30)

    def test_sites_keep_the_whole_path_on_one_floor_away_from_props(self):
        for key,(kind,homes) in fauna.SITES.items():
            beach=key=='malibu'
            config=malibu_level if beach else CONFIGS.get(key)
            platforms,_=config.build(Platform) if beach else level(key)
            reach=fauna.RANGE[kind]+24
            for x,y in homes:
                with self.subTest(key=key,x=x):
                    self.assertTrue(any(not p.spiked and p.y==y and p.x+reach<=x<=p.x+p.w-reach
                                        for p in platforms))
                    for vx,vy in getattr(config,'VASES',()):
                        if vy==y:self.assertGreater(abs(vx-x),reach+19)
        self.assertFalse(fauna.residents(17))
        self.assertFalse(fauna.residents(13,secret=True))
        self.assertEqual(fauna.residents(17,True,True)[0].kind,'crab')

    def test_approach_once_per_visit_from_either_side(self):
        for kind in fauna.SPECIES:
            for side in (-1,1):
                with self.subTest(kind=kind,side=side):
                    a=fauna.Animal(kind,520)
                    hero=Hero(a.x+side*100,620)
                    sound=Mock()
                    heights=[]
                    for _ in range(720):
                        a.update(STEP,hero,sound)
                        heights.append(a.z)
                    sound.assert_called_once_with('fauna_'+kind,520)
                    self.assertEqual(a.z,0)
                    self.assertEqual(max(heights)>0,kind in ('frog','pigeon'))
                    if kind in ('cat','fennec'):self.assertEqual(a.face,side)
                    else:self.assertGreater((a.x-a.home)*-side,0)
                    hero.x=a.x+500
                    a.update(STEP,hero,sound)
                    hero.x=a.x-100
                    a.update(STEP,hero,sound)
                    self.assertEqual(sound.call_count,2)

    def test_silent_idle_and_vertical_separation(self):
        for kind in fauna.SPECIES:
            a=fauna.Animal(kind,500)
            sound=Mock()
            hero=Hero(500,350)
            poses=set()
            for _ in range(1200):
                a.update(STEP,hero,sound)
                poses.add(a.pose)
                self.assertLessEqual(abs(a.x-a.home),fauna.RANGE[kind]+.001)
            self.assertGreater(len(poses),1)
            sound.assert_not_called()


class WildlifeGameTests(unittest.TestCase):
    def test_cosmetic_only_in_game_and_saves(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
            try:
                for kind in fauna.SPECIES:self.assertIn('fauna_'+kind,g.sounds)
                for number,stage in ((1,0),(2,0),(5,0),(8,0),(9,0),(13,0),(13,1),(13,2),(13,3),(13,4)):
                    g.new_game()
                    g.start_level(number)
                    g.state='play'
                    if stage:
                        g.start_sewer(stage)
                        self.assertEqual([a.kind for a in g.fauna],['rat'])
                    animal=g.fauna[-1] if number==9 else g.fauna[0]
                    g.hero=Hero(animal.home-120,animal.floor)
                    if g.tower_config:g.cam_y=g.prev_cam_y=g.tower_config.camera_target(animal.floor)
                    else:g.cam=g.prev_cam=max(0,animal.home-640)
                    before=capture(g)
                    rng=g.rng.getstate()
                    solids=g.collision_platforms()
                    for _ in range(30):animal.update(STEP,g.hero,g.sound)
                    self.assertEqual(animal.action,'alert')
                    self.assertEqual(before,capture(g))
                    self.assertEqual(rng,g.rng.getstate())
                    self.assertEqual(solids,g.collision_platforms())
                    g.draw(present=False)
                    self.assertNotIn(animal,solids)
            finally:g.close()
