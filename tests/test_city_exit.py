import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
import unittest
from unittest.mock import patch
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.city_exit import CityExit,ENTRY_X,CENTER_X,FLOOR_Y,APPROACH,DURATION
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.scorpion import LaserBolt


class CityExitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        self.g.new_game();self.g.start_level(14);self.g.state='play';self.g.invuln=100

    def begin(self):
        g=self.g;g.hero=Hero(ENTRY_X,FLOOR_Y);g.hero.grounded=True
        g.update(STEP,0,False,False)
        self.assertTrue(g.temple_exit.active);self.assertEqual(g.state,'play')
        return g

    def test_threshold_requires_ground_and_clear_approach_after_last_guard(self):
        ending=CityExit();hero=Hero(ENTRY_X,FLOOR_Y)
        self.assertFalse(ending.can_start(hero));hero.grounded=True
        self.assertTrue(ending.can_start(hero));hero.x-=1
        self.assertFalse(ending.can_start(hero));hero.x=ENTRY_X;hero.y-=100
        self.assertFalse(ending.can_start(hero))
        self.assertGreater(ENTRY_X,self.g.hoplites[-1].patrol_right)
        self.assertFalse(any(not p.ground and p.x+p.w>ENTRY_X-80 for p in self.g.platforms))

    def test_centered_entry_ignores_controls_and_banks_once_before_lobby(self):
        g=self.g;g.energy.value=17;self.begin();score=g.score
        for _ in range(400):
            g.update(STEP,-1,True,True,drop=True,fire=True,down=True)
            if g.temple_exit.elapsed>=APPROACH:self.assertAlmostEqual(g.hero.x,CENTER_X)
            if g.temple_exit.elapsed<DURATION:self.assertEqual(g.state,'play')
            self.assertFalse(g.solar.active)
            if g.state=='win':break
        self.assertEqual((g.state,g.lives,g.energy.value),('win',3,17))
        self.assertEqual(g.score,score+14300)
        g.complete_level();self.assertEqual(g.score,score+14300)
        g.continue_or_restart()
        self.assertEqual((g.level_id,g.state,g.lives,g.energy.value),(15,'play',3,17))
        self.assertFalse(g.temple_exit.active)
        self.assertEqual((g.hero.x,g.hero.y),(160,620))

    def test_pause_save_restore_and_render_use_resident_animation(self):
        g=self.begin()
        for _ in range(140):g.update(STEP,0,False,False)
        g.state='pause';data=json.loads(json.dumps(capture(g)))
        g.update(STEP,1,True,True)
        with patch('pygame.image.load',side_effect=AssertionError('runtime load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')):
            g.draw(.5,present=False)
        self.assertEqual(json.loads(json.dumps(capture(g))),data)
        restore(g,data);self.assertIsInstance(g.temple_exit,CityExit)
        self.assertEqual(json.loads(json.dumps(capture(g))),data)
        g.state='play'
        for _ in range(400):
            if g.state=='win':break
            g.update(STEP,0,False,False)
        self.assertEqual(g.state,'win')

    def test_glide_cannot_bypass_door_and_landing_enters_it(self):
        g=self.g;g.hero=Hero(g.world_length-20,200);g.hero.vx=330
        floated=False
        for _ in range(90):
            g.update(STEP,1,True,False);floated|=g.hero.floating
            self.assertLessEqual(g.hero.x,g.world_length-16)
        self.assertTrue(floated);self.assertEqual(g.state,'play')
        self.assertFalse(g.temple_exit.active)
        for _ in range(30):g.update(STEP,-1,True,False)
        for _ in range(800):
            if g.state=='win':break
            g.update(STEP,0,False,False)
        self.assertEqual(g.state,'win');self.assertAlmostEqual(g.hero.x,CENTER_X)

    def test_hotseat_keeps_each_players_door_state_and_codes(self):
        g=self.g;g.new_game(2);g.start_level(14);g.state='play';g.invuln=100;g.cheats=['LV14']
        self.begin()
        for _ in range(100):g.update(STEP,0,False,False)
        elapsed=g.temple_exit.elapsed
        g.hotseat.next_turn(g);g.start_level(15);g.cheats=['INVI'];g.score=789
        restore(g,json.loads(json.dumps(capture(g))))
        g.hotseat.next_turn(g)
        self.assertEqual((g.level_id,g.cheats),(14,['LV14']))
        self.assertIsInstance(g.temple_exit,CityExit);self.assertTrue(g.temple_exit.active)
        self.assertEqual(g.temple_exit.elapsed,elapsed)
        g.hotseat.next_turn(g)
        self.assertEqual((g.level_id,g.cheats,g.score),(15,['INVI'],789))
        self.assertFalse(g.temple_exit.active)

    def test_lobby_starts_with_interior_and_stone_platforms_only(self):
        g=self.g;g.start_level(15);art=g.new_york_art
        self.assertTrue(all(p.kind=='city_stone' for p in g.platforms if not p.ground))
        with patch.object(art,'horizontal',wraps=art.horizontal) as horizontal,\
             patch.object(g.native_canvas,'blit',wraps=g.native_canvas.blit) as blit:
            art.background(g.canvas,0,15)
        self.assertEqual([call.args[2] for call in horizontal.call_args_list],[15])
        self.assertFalse(any(call.args[0] is art.gateway or call.args[0] is art.far[14] for call in blit.call_args_list))

    def test_city_lasers_save_and_interior_cannot_resume_entry(self):
        g=self.g
        for stage in (13,14,15,16):
            g.start_level(stage);g.laser_bolts=[LaserBolt(100,300,300,0)]
            data=json.loads(json.dumps(capture(g)));restore(g,data)
            self.assertEqual(json.loads(json.dumps(capture(g))),data)
        g.start_level(15);data=capture(g);data['temple_exit']['active']=True
        with self.assertRaises(ValueError):validate(data)
