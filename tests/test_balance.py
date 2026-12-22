import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
import unittest
from unittest.mock import patch
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.balance import PROFILES,RESERVED_WORLD_ENDS,PLANNED_LEVELS
from jumpingjack.scorpion import Scorpion
from jumpingjack.hoplite import Hoplite
from jumpingjack.savegame import capture,restore
from tools.audit_balance import audit_level


class BalancePhysicsTests(unittest.TestCase):
    def test_every_required_gap_has_a_verified_route_without_spending_energy(self):
        for level in range(1,9):
            row=audit_level(level)
            self.assertTrue(all(gap['valid'] for gap in row['gaps']),(level,row['gaps']))
            self.assertTrue(all(spawn['supported'] for spawn in row['respawns']),level)
            self.assertTrue(row['medallion_vertical_jump'],level)

    def test_projectile_cadence_grows_but_world_two_keeps_endgame_headroom(self):
        timings=[]
        for level in (3,4,6,7,8):
            enemy=Scorpion(0,((800,700,900,620,-1),));enemy.difficulty=PROFILES[level]
            target=Hero(400,620);enemy.change('charge')
            with patch.object(enemy,'sees',return_value=True):
                for tick in range(200):  # noqa: B007 — tick is read after the loop
                    bolt=enemy.update(STEP,target,[])
                    if bolt is not None:break
                else:self.fail('Scorpion did not fire')
            timings.append((tick+1)*STEP)
            self.assertAlmostEqual(abs(bolt.vx),660,delta=1e-6)
        self.assertTrue(all(a>b for a,b in zip(timings,timings[1:])),timings)
        self.assertGreaterEqual(timings[-1],.75)
        self.assertEqual(PLANNED_LEVELS,20)
        self.assertLess(RESERVED_WORLD_ENDS[20].scorpion_charge,timings[-1]-.15)

    def test_hoplites_keep_their_warning_and_accelerate_across_greek_levels(self):
        speeds=[];warnings=[]
        for level in range(5,9):
            guard=Hoplite(500,300,700,0,2000,initial_facing=1);guard.difficulty=PROFILES[level]
            target=Hero(1000,620);guard.update(STEP,target)
            self.assertEqual(guard.state,'alert')
            for tick in range(100):  # noqa: B007 — tick is read after the loop
                guard.update(STEP,target)
                if guard.state=='chase':break
            warnings.append((tick+1)*STEP);before=guard.x;guard.update(STEP,target)
            speeds.append((guard.x-before)/STEP)
        self.assertTrue(all(a<b for a,b in zip(speeds,speeds[1:])),speeds)
        self.assertTrue(all(a>b for a,b in zip(warnings,warnings[1:])),warnings)
        self.assertGreater(min(speeds),340)
        self.assertLess(speeds[-1],RESERVED_WORLD_ENDS[20].hoplite_speed)


class BalanceIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):self.g.new_game()

    def test_save_load_and_respawn_keep_level_tuning_outside_save_payload(self):
        g=self.g
        for level in range(1,9):
            g.start_level(level);g.state='play';snapshot=json.loads(json.dumps(capture(g)))
            # Only the player's mode is saved. Enemy profiles come from the level.
            self.assertEqual(snapshot['difficulty'],'normal')
            self.assertNotIn('"difficulty":',json.dumps(list(snapshot.values())))
            g.new_game();restore(g,snapshot);self.assertEqual(json.loads(json.dumps(capture(g))),snapshot)
            g.respawn_hero()
            for name in ('beetle_motions','crocodiles','vultures','scorpions','hoplites'):
                for enemy in getattr(g,name):self.assertIs(enemy.difficulty,PROFILES[level])

    def test_obelisks_allow_a_safe_first_second_after_reappearance(self):
        g=self.g
        for level in range(1,9):
            g.start_level(level)
            points=[(o.x-60,o.y) for o in g.obelisks]
            for point in points:
                g.start_level(level);g.state='play';g.checkpoint=point;g.respawn_hero()
                for _ in range(120):g.update(STEP,0,False,False)
                self.assertFalse(g.hero_death.active,(level,point))
                self.assertEqual(g.lives,3,(level,point))
