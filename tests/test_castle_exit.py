import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.castle_exit import CastleExit,ENTRY_X,CENTER_X,FLOOR_Y,APPROACH,DURATION
from jumpingjack.savegame import capture,restore


class CastleExitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        self.g.new_game();self.g.start_level(10);self.g.state='play';self.g.invuln=100

    def begin(self):
        g=self.g;g.hero=Hero(ENTRY_X,FLOOR_Y);g.hero.grounded=True
        g.update(STEP,0,False,False)
        self.assertTrue(g.temple_exit.active);self.assertEqual(g.state,'play')
        return g

    def test_threshold_requires_landing_after_last_guard(self):
        ending=CastleExit();hero=Hero(ENTRY_X,FLOOR_Y)
        self.assertFalse(ending.can_start(hero));hero.grounded=True
        self.assertTrue(ending.can_start(hero));hero.x=ENTRY_X-1
        self.assertFalse(ending.can_start(hero));hero.x=ENTRY_X;hero.y-=100
        self.assertFalse(ending.can_start(hero))
        self.assertGreater(ENTRY_X,max(self.g.hoplites[-1].patrol_left,self.g.hoplites[-1].patrol_right))

    def test_centered_entry_ignores_controls_and_awards_once_after_fade(self):
        g=self.begin();before_score=g.score
        for _ in range(400):
            g.update(STEP,-1,True,True,drop=True,fire=True,down=True)
            if g.temple_exit.elapsed>=APPROACH:self.assertAlmostEqual(g.hero.x,CENTER_X)
            if g.temple_exit.elapsed<DURATION:self.assertEqual(g.state,'play')
            self.assertFalse(g.solar.active)
            if g.state=='win':break
        self.assertEqual((g.state,g.lives),('win',3));self.assertEqual(g.score,before_score+10300)
        self.assertLess(g.hero.x,g.world_length)
        g.complete_level();self.assertEqual(g.score,before_score+10300)
        g.run_score_handled=True;g.continue_or_restart()
        self.assertEqual((g.level_id,g.state),(11,'play'))

    def test_pause_save_resume_and_preloaded_render(self):
        g=self.begin()
        for _ in range(150):g.update(STEP,0,False,False)
        g.state='pause';before=json.loads(json.dumps(capture(g)))
        g.update(STEP,1,True,True)
        with patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')):
            g.draw(.5,present=False)
        self.assertEqual(json.loads(json.dumps(capture(g))),before)
        restore(g,before);self.assertIsInstance(g.temple_exit,CastleExit)
        self.assertEqual(json.loads(json.dumps(capture(g))),before)
        g.state='play'
        for _ in range(400):
            if g.state=='win':break
            g.update(STEP,0,False,False)
        self.assertEqual(g.state,'win')

    def test_old_level_ten_save_and_final_invisible_frame(self):
        data=capture(self.g);del data['temple_exit'];restore(self.g,data)
        self.assertIsInstance(self.g.temple_exit,CastleExit);self.assertFalse(self.g.temple_exit.active)
        sprites=self.g.castle_exit_sprites
        self.assertEqual(pg.mask.from_surface(sprites.atlas.subsurface(sprites.areas[-1]),0).count(),0)
        self.assertLessEqual(max(sprites.atlas.get_size()),4096)

    def test_gliding_cannot_leave_right_edge_and_can_return_to_door(self):
        g=self.g;g.hero=Hero(g.world_length-20,140);g.hero.vx=330
        floated=False
        for _ in range(90):
            g.update(STEP,1,True,False)
            floated|=g.hero.floating
            self.assertLessEqual(g.hero.x,g.world_length-16)
        self.assertTrue(floated);self.assertEqual(g.hero.x,g.world_length-16)
        self.assertEqual(g.hero.vx,0);self.assertEqual(g.state,'play')
        self.assertFalse(g.temple_exit.active)
        for _ in range(30):g.update(STEP,-1,True,False)
        self.assertLess(g.hero.x,g.world_length-16)
        for _ in range(800):
            g.update(STEP,0,False,False)
            if g.state=='win':break
        self.assertEqual(g.state,'win');self.assertAlmostEqual(g.hero.x,CENTER_X)
