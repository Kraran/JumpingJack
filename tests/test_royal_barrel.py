import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import json
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,Hero
from jumpingjack.royal_barrel import CELL,ANCHOR
from jumpingjack.vase import BREAK_TIME,BREAK_FRAMES
from jumpingjack.savegame import capture,restore,validate
from tools.audit_royal_barrels import audit


class BarrelGeometryTests(unittest.TestCase):
    def test_all_33_placements_have_support_clear_landmarks_and_two_way_jumps(self):
        reports=audit();self.assertEqual(len(reports),33)
        keys=('supported','headroom','checkpoint_clear','start_clear','medallion_clear','stable_top','jump_left','jump_right')
        for result in reports:
            self.assertTrue(all(result[key] for key in keys),result)


class BarrelDustTests(unittest.TestCase):
    def test_fading_sawdust_does_not_punch_a_transparent_band_through_wood(self):
        from tools.prepare_royal_barrel import add_sawdust
        for phase in (.025,.25,.5,.75,1.):
            frame=pg.Surface(CELL,pg.SRCALPHA);frame.fill((110,67,29,255))
            add_sawdust(frame,phase)
            self.assertEqual(pg.mask.from_surface(frame,254).count(),CELL[0]*CELL[1],phase)
            if phase==1.:
                self.assertEqual(frame.get_at((ANCHOR[0],ANCHOR[1]-35)),(110,67,29,255))


class RoyalBarrelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):self.g.hotseat=None;self.g.new_game();self.g.start_level(9);self.g.state='play'

    def test_solid_obstacle_and_powered_ray_breakage_from_both_sides_and_heights(self):
        g=self.g
        for level in range(9,13):
            g.start_level(level)
            for face in (-1,1):
                for crouch in (False,True):
                    barrel=g.vases[0];barrel.broken=False
                    g.hero=Hero(barrel.center-face*80,barrel.floor);g.hero.grounded=True;g.hero.face=face
                    g.solar.reset();g.solar.elapsed=.2;g.solar.powered=True;g.solar.facing=face;g.solar.crouched=crouch
                    before=g.score;g.solar_hits()
                    self.assertTrue(barrel.broken,(level,face,crouch));self.assertEqual(g.score,before+10)
                    self.assertNotIn(barrel,g.collision_platforms())
                    g.solar_hits();self.assertEqual(g.score,before+10)

    def test_unpowered_or_charging_ray_does_not_break_barrel(self):
        g=self.g;b=g.vases[0];g.hero=Hero(b.center-80,b.floor)
        for powered,elapsed in ((False,.2),(True,.1)):
            g.solar.reset();g.solar.powered=powered;g.solar.elapsed=elapsed;g.solar_hits()
            self.assertFalse(b.broken)

    def test_sparse_state_preserves_current_intact_saves_and_broken_late_indices(self):
        g=self.g
        for level in range(9,13):
            g.start_level(level);original=json.loads(json.dumps(capture(g)))
            self.assertEqual(original['vases'],[]);validate(original);restore(g,original)
            self.assertEqual(json.loads(json.dumps(capture(g))),original)
            g.vases[-1].shatter();g.vases[-1].update(.35)
            saved=json.loads(json.dumps(capture(g)));self.assertEqual(len(saved['vases']),1)
            self.assertEqual(saved['vases'][0]['index'],len(g.vases)-1)
            restore(g,saved)
            self.assertTrue(g.vases[-1].broken);self.assertFalse(g.vases[0].broken)
            self.assertEqual(json.loads(json.dumps(capture(g))),saved)
            g.respawn_hero();self.assertTrue(g.vases[-1].broken)
            g.restart_level();self.assertFalse(any(v.broken for v in g.vases))

    def test_hotseat_keeps_each_players_breakage_separate(self):
        from jumpingjack.hotseat import HotSeat
        g=self.g;baseline=capture(g,session=False);g.hotseat=HotSeat()
        g.hotseat.runs=[copy.deepcopy(baseline),copy.deepcopy(baseline)]
        g.vases[0].shatter();g.hotseat.next_turn(g)
        self.assertEqual(g.hotseat.active,1);self.assertFalse(g.vases[0].broken)
        g.hotseat.next_turn(g)
        self.assertEqual(g.hotseat.active,0);self.assertTrue(g.vases[0].broken)
        validate(capture(g))

    def test_invalid_sparse_indices_duplicates_and_coordinates_are_rejected(self):
        g=self.g;g.vases[-1].shatter();good=capture(g)
        for mutate in (lambda d:d['vases'].append(copy.deepcopy(d['vases'][0])),
                       lambda d:d['vases'][0].update(index=999),
                       lambda d:d['vases'][0].update(center=1)):
            bad=copy.deepcopy(good);mutate(bad)
            with self.assertRaises(ValueError):validate(bad)

    def test_prepared_animation_has_grounded_debris_and_no_runtime_transforms(self):
        sprites=self.g.barrel_sprites;barrel=self.g.vases[0];barrel.shatter();barrel.update(BREAK_TIME)
        index=BREAK_FRAMES-1
        final=sprites.atlas.subsurface((index%8*CELL[0],index//8*CELL[1],*CELL))
        parts=pg.mask.from_surface(final,64).get_bounding_rects()
        self.assertTrue(parts)
        for part in parts:
            self.assertGreaterEqual(part.bottom,ANCHOR[1]-1)
            self.assertLessEqual(part.bottom,ANCHOR[1])
            self.assertGreaterEqual(part.left,ANCHOR[0]-90)
            self.assertLessEqual(part.right,ANCHOR[0]+90)
        with patch('pygame.transform.rotozoom',side_effect=AssertionError('runtime rotation')),\
             patch('pygame.image.load',side_effect=AssertionError('runtime load')):
            for alpha in (0,.5,1):sprites.draw(self.g.canvas,barrel,0,alpha)


if __name__=='__main__':unittest.main()
