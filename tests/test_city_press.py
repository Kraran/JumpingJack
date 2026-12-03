import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import json
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,Hero
from jumpingjack.city_press import CityPress
from jumpingjack.royal_barrel import CELL,ANCHOR
from jumpingjack.vase import BREAK_TIME,BREAK_FRAMES
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.hotseat import HotSeat
from tools.audit_royal_barrels import audit


class CityPressGeometryTests(unittest.TestCase):
    def test_all_32_placements_have_clear_landmarks_headroom_and_two_way_jumps(self):
        rows=audit(range(13,17));self.assertEqual(len(rows),32)
        keys=('supported','headroom','checkpoint_clear','start_clear','medallion_clear','stable_top','jump_left','jump_right')
        for row in rows:self.assertTrue(all(row[key] for key in keys),row)


class CityPressTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):self.g.hotseat=None;self.g.new_game();self.g.start_level(13);self.g.state='play'

    def test_approved_props_are_used_only_in_new_york(self):
        g=self.g
        for level in range(13,17):
            g.start_level(level);self.assertEqual(len(g.vases),8)
            self.assertTrue(all(isinstance(v,CityPress) for v in g.vases))
            self.assertIs(g.obstacle_sprites,g.press_sprites)
        for level,sprites in ((3,g.vase_sprites),(9,g.barrel_sprites)):
            g.start_level(level);self.assertIs(g.obstacle_sprites,sprites)
            self.assertFalse(any(isinstance(v,CityPress) for v in g.vases))

    def test_real_ray_breaks_from_both_sides_crouched_or_standing_and_scores_once(self):
        g=self.g
        for level in range(13,17):
            g.start_level(level)
            for facing in (-1,1):
                for crouched in (False,True):
                    box=g.vases[0];box.broken=False
                    g.hero=Hero(box.center-facing*80,box.floor);g.hero.grounded=True
                    g.solar.reset();g.solar.elapsed=.2;g.solar.powered=True
                    g.solar.facing=facing;g.solar.crouched=crouched
                    before=g.score
                    with patch.object(box,'shatter',wraps=box.shatter) as shatter:
                        g.solar_hits();self.assertTrue(box.broken,(level,facing,crouched))
                        self.assertNotIn(box,g.collision_platforms());self.assertEqual(g.score,before+10)
                        # Once cleared, the beam may legitimately reach a second
                        # dispenser farther along the same gallery.
                        g.solar_hits();self.assertEqual(shatter.call_count,1)

    def test_current_empty_saves_and_changed_indices_roundtrip_without_layout_migration(self):
        g=self.g
        for level in range(13,17):
            g.start_level(level);intact=json.loads(json.dumps(capture(g)))
            self.assertEqual(intact['vases'],[]);restore(g,intact)
            self.assertEqual(json.loads(json.dumps(capture(g))),intact)
            g.vases[3].shatter();g.vases[3].update(.4)
            g.vases[-1].shatter();saved=json.loads(json.dumps(capture(g)))
            self.assertEqual([v['index'] for v in saved['vases']],[3,7]);validate(saved);restore(g,saved)
            self.assertEqual(json.loads(json.dumps(capture(g))),saved)
            g.respawn_hero();self.assertTrue(g.vases[3].broken);self.assertFalse(g.vases[0].broken)
            g.restart_level();self.assertFalse(any(v.broken for v in g.vases))

    def test_hotseat_has_independent_press_boxes_and_saves(self):
        g=self.g;intact=capture(g,session=False);g.hotseat=HotSeat()
        g.hotseat.runs=[copy.deepcopy(intact),copy.deepcopy(intact)]
        g.vases[5].shatter();g.hotseat.next_turn(g)
        self.assertFalse(g.vases[5].broken);self.assertEqual(g.hotseat.active,1)
        g.vases[1].shatter();g.hotseat.next_turn(g)
        self.assertTrue(g.vases[5].broken);self.assertFalse(g.vases[1].broken)
        data=json.loads(json.dumps(capture(g)));restore(g,data)
        self.assertEqual(json.loads(json.dumps(capture(g))),data)

    def test_final_papers_glass_and_metal_rest_on_ground_and_draw_without_preparation(self):
        g=self.g;box=g.vases[0];box.shatter();box.update(BREAK_TIME)
        sprites=g.press_sprites;i=BREAK_FRAMES-1
        frame=sprites.atlas.subsurface((i%8*CELL[0],i//8*CELL[1],*CELL))
        pieces=pg.mask.from_surface(frame,64).get_bounding_rects();self.assertTrue(pieces)
        for piece in pieces:
            self.assertLessEqual(piece.bottom,ANCHOR[1]);self.assertGreaterEqual(piece.bottom,ANCHOR[1]-2)
            self.assertGreaterEqual(piece.left,ANCHOR[0]-90);self.assertLessEqual(piece.right,ANCHOR[0]+90)
        with patch('pygame.image.load',side_effect=AssertionError('runtime load')),\
             patch('pygame.transform.rotozoom',side_effect=AssertionError('runtime rotation')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scaling')):
            for alpha in (0,.5,1):sprites.draw(g.canvas,box,0,alpha)


if __name__=='__main__':unittest.main()
