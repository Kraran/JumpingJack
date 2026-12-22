import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import json
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,Hero
from jumpingjack.hollywood_bin import HollywoodBin
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.royal_barrel import CELL,ANCHOR
from jumpingjack.vase import BREAK_FRAMES,BREAK_TIME
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.hotseat import HotSeat
from tools.audit_royal_barrels import audit
from jumpingjack.hollywood_levels import LEVELS,completed


class BinGeometryTests(unittest.TestCase):
    def test_all_32_bins_are_supported_jumpable_and_clear_of_landmarks(self):
        rows=audit(range(17,21));self.assertEqual(len(rows),32)
        checks=('supported','headroom','checkpoint_clear','start_clear','medallion_clear','stable_top','jump_left','jump_right')
        for row in rows:self.assertTrue(all(row[key] for key in checks),row)
        self.assertTrue(all(x<13000 for x,y in LEVELS[20].VASES))
        hero=Hero(14300,420);hero.grounded=True;self.assertTrue(completed(hero))


class HollywoodBinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):self.g.hotseat=None;self.g.new_game();self.g.start_level(17);self.g.state='play'

    def test_bins_replace_only_hollywood_props(self):
        g=self.g
        for level in range(17,21):
            g.start_level(level);self.assertEqual(len(g.vases),8)
            self.assertTrue(all(isinstance(v,HollywoodBin) for v in g.vases))
            self.assertIs(g.obstacle_sprites,g.bin_sprites)
        for level,sprites in ((3,g.vase_sprites),(9,g.barrel_sprites),(13,g.press_sprites)):
            g.start_level(level);self.assertIs(g.obstacle_sprites,sprites)
            self.assertFalse(any(isinstance(v,HollywoodBin) for v in g.vases))

    def test_ray_breakage_both_sides_standing_crouched_and_score_once(self):
        g=self.g
        for level in range(17,21):
            g.start_level(level)
            for facing in (-1,1):
                for crouched in (False,True):
                    bin=g.vases[0];bin.broken=False
                    g.hero=Hero(bin.center-facing*80,bin.floor);g.hero.grounded=True
                    g.solar.reset();g.solar.elapsed=.2;g.solar.powered=True
                    g.solar.facing=facing;g.solar.crouched=crouched
                    before=g.score
                    with patch.object(bin,'shatter',wraps=bin.shatter) as shatter:
                        g.solar_hits();self.assertTrue(bin.broken,(level,facing,crouched))
                        self.assertEqual(g.score,before+10);self.assertNotIn(bin,g.collision_platforms())
                        g.solar_hits();self.assertEqual(shatter.call_count,1)

    def test_unpowered_and_charging_rays_keep_the_bin_solid(self):
        g=self.g;bin=g.vases[0];g.hero=Hero(bin.center-80,bin.floor)
        for powered,elapsed in ((False,.2),(True,.1)):
            g.solar.reset();g.solar.powered=powered;g.solar.elapsed=elapsed;g.solar_hits()
            self.assertFalse(bin.broken);self.assertIn(bin,g.collision_platforms())

    def test_intact_and_partial_saves_restore_breakage_without_layout_migration(self):
        g=self.g
        for level in range(17,21):
            g.start_level(level);intact=json.loads(json.dumps(capture(g)))
            self.assertEqual(intact['vases'],[]);restore(g,intact)
            self.assertEqual(json.loads(json.dumps(capture(g))),intact)
            g.vases[2].shatter();g.vases[2].update(.4);g.vases[-1].shatter()
            saved=json.loads(json.dumps(capture(g)));self.assertEqual([v['index'] for v in saved['vases']],[2,7])
            validate(saved);restore(g,saved);self.assertEqual(json.loads(json.dumps(capture(g))),saved)
            g.respawn_hero();self.assertTrue(g.vases[2].broken);self.assertFalse(g.vases[0].broken)
            g.restart_level();self.assertFalse(any(v.broken for v in g.vases))

    def test_hotseat_keeps_each_players_bins_separate(self):
        g=self.g;intact=capture(g,session=False);g.hotseat=HotSeat()
        g.hotseat.runs=[copy.deepcopy(intact),copy.deepcopy(intact)]
        g.vases[5].shatter();g.hotseat.next_turn(g)
        self.assertFalse(g.vases[5].broken);self.assertEqual(g.hotseat.active,1)
        g.vases[1].shatter();g.hotseat.next_turn(g)
        self.assertTrue(g.vases[5].broken);self.assertFalse(g.vases[1].broken)
        saved=json.loads(json.dumps(capture(g)));restore(g,saved)
        self.assertEqual(json.loads(json.dumps(capture(g))),saved)

    def test_cycle_transition_resets_bins_and_preserves_run_score(self):
        g=self.g;g.start_level(20);g.vases[0].shatter();g.score=321
        identity=g.run_id;g.enter_sobek();g.state='win';g.continue_or_restart()
        self.assertTrue(g.cycle_finale);g.continue_or_restart()
        self.assertEqual((g.level_id,g.cycle,g.score,g.run_id),(1,2,321,identity))
        self.assertEqual(g.vases,[])
        g.start_level(17);self.assertEqual(len(g.vases),8);self.assertFalse(any(v.broken for v in g.vases))

    def test_bin_base_and_debris_overlap_the_walkway_without_moving_the_lid(self):
        g=self.g;sprites=g.bin_sprites
        for index in (0,2):
            obstacle=g.vases[index]
            floor=pixel(obstacle.floor*SCALE)
            with patch.object(g.canvas.native,'blit') as draw:
                sprites.draw(g.canvas,obstacle,0)
                top=draw.call_args.args[1][1]
                self.assertEqual(top,pixel(obstacle.y*SCALE))
                base=top+sprites.intact.get_bounding_rect(min_alpha=64).bottom
                self.assertTrue(floor+7<=base<=floor+11)
                obstacle.shatter()
                for elapsed in (0,BREAK_TIME):
                    obstacle.update(elapsed)
                    sprites.draw(g.canvas,obstacle,0)
                    atlas,position,area=draw.call_args.args
                    bounds=atlas.subsurface(area).get_bounding_rect(min_alpha=64)
                    self.assertEqual(position[1]+bounds.bottom,base)
                    if not elapsed:self.assertEqual(position[1]+bounds.top,top)

    def test_debris_rests_on_ground_and_draw_never_transforms_or_loads_images(self):
        g=self.g;bin=g.vases[0];bin.shatter();bin.update(BREAK_TIME)
        sprites=g.bin_sprites;i=BREAK_FRAMES-1
        frame=sprites.atlas.subsurface((i%8*CELL[0],i//8*CELL[1],*CELL))
        parts=pg.mask.from_surface(frame,64).get_bounding_rects();self.assertTrue(parts)
        for part in parts:
            self.assertLessEqual(part.bottom,ANCHOR[1]);self.assertGreaterEqual(part.bottom,ANCHOR[1]-2)
            self.assertGreaterEqual(part.left,ANCHOR[0]-90);self.assertLessEqual(part.right,ANCHOR[0]+90)
        with patch('pygame.image.load',side_effect=AssertionError('runtime load')),\
             patch('pygame.transform.rotozoom',side_effect=AssertionError('runtime rotation')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')):
            for alpha in (0,.5,1):sprites.draw(g.canvas,bin,0,alpha)


if __name__=='__main__':unittest.main()
