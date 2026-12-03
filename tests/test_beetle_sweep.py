import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.beetle import BeetleMotion
from jumpingjack.balance import CYCLE_MULTIPLIER_CAP,cycle_multiplier

CYCLES=(3,10,20,10**6)


def grounded_hero(x=1700,y=620):
    hero=Hero(x,y);hero.grounded=True;return hero


class SweptContactTests(unittest.TestCase):
    def crossing(self,hero,offset=0,distance=300,vertical=0):
        motion=BeetleMotion(0)
        motion.px,motion.py=hero.x-distance,hero.y-27+offset
        motion.x,motion.y=hero.x+distance,hero.y-27+offset+vertical
        return motion

    def test_scarab_crossing_the_body_inside_one_step_hits(self):
        hero=grounded_hero()
        self.assertTrue(self.crossing(hero).hits(hero))
        self.assertTrue(self.crossing(hero,offset=20).hits(hero))

    def test_scarab_passing_above_or_below_the_body_misses(self):
        hero=grounded_hero()
        for offset in (-90,-60,60,90):self.assertFalse(self.crossing(hero,offset=offset).hits(hero))
        self.assertFalse(self.crossing(hero,distance=300,vertical=0).hits(grounded_hero(1700,900)))

    def test_hero_moving_through_a_slow_scarab_hits(self):
        motion=BeetleMotion(0);motion.px,motion.py=motion.x,motion.y=1700.,593.
        hero=grounded_hero(1600);hero.px=1820.;hero.py=hero.y
        self.assertTrue(motion.hits(hero))

    def test_slow_contact_matches_the_former_point_test(self):
        hero=grounded_hero()
        for dx,dy in ((0,0),(31,0),(-31,0),(0,30),(0,-30),(25,25)):
            motion=BeetleMotion(0);motion.px,motion.py=motion.x,motion.y=hero.x+dx,hero.y-27+dy
            self.assertTrue(motion.hits(hero),(dx,dy))
        for dx,dy in ((33,0),(-33,0),(0,34),(0,-34),(40,40)):
            motion=BeetleMotion(0);motion.px,motion.py=motion.x,motion.y=hero.x+dx,hero.y-27+dy
            self.assertFalse(motion.hits(hero),(dx,dy))

    def test_crouching_uses_the_smaller_body(self):
        hero=grounded_hero();hero.crouch=1.
        motion=BeetleMotion(0);motion.px,motion.py=motion.x,motion.y=hero.x,hero.y-60
        self.assertFalse(motion.hits(hero))


class CycleMultiplierTests(unittest.TestCase):
    def test_factor_is_linear_then_capped_and_never_below_one(self):
        self.assertEqual([cycle_multiplier(cycle) for cycle in (1,2,3,10)],[1,2,3,10])
        for cycle in (CYCLE_MULTIPLIER_CAP+1,11,20,10**6):self.assertEqual(cycle_multiplier(cycle),CYCLE_MULTIPLIER_CAP)
        self.assertEqual(cycle_multiplier(0),1)


class ScarabTunnelingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()

    def setUp(self):
        g=self.g;g.new_game();g.state='play';g.start_level(1);g.state='play'
        g.dead_beetles.update(range(1,len(g.beetle_motions)))
        g.hero=grounded_hero();g.invuln=0

    def release_scarab(self,cycle,dx=320,dy=0):
        g=self.g;g.cycle=cycle;motion=g.beetle_motions[0]
        motion.x=motion.px=g.hero.x+dx;motion.y=motion.py=g.hero.y-28+dy
        motion.vx=motion.vy=0.;motion.facing=-1 if dx>0 else 1;motion.turning=False;motion.state='chase';motion.rearm=0.
        return motion

    def run_until_contact(self,seconds=3):
        g=self.g
        for _ in range(round(seconds/STEP)):
            g.update(STEP,0,False,False)
            if g.deaths or g.hero_death.active:return True
        return False

    def test_chasing_scarab_always_reaches_the_hero_at_every_cycle(self):
        for cycle in (1,2)+CYCLES:
            with self.subTest(cycle=cycle):
                self.setUp();self.release_scarab(cycle)
                self.assertTrue(self.run_until_contact())
                self.assertEqual(self.g.lives,2)

    def test_scarab_released_from_behind_also_reaches_the_hero(self):
        for cycle in CYCLES:
            with self.subTest(cycle=cycle):
                self.setUp();self.release_scarab(cycle,dx=-320,dy=-20)
                self.assertTrue(self.run_until_contact())

    def test_fast_step_through_the_hero_is_a_single_death_even_when_end_points_miss(self):
        g=self.g
        for cycle in CYCLES:
            with self.subTest(cycle=cycle):
                self.setUp();g.cycle=cycle
                def jump(self_,dt,t,hero=None,platforms=(),can_attack=True):
                    self_.px,self_.py=hero.x-400,hero.y-27;self_.x,self_.y=hero.x+400,hero.y-27
                with patch.object(BeetleMotion,'update',autospec=True,side_effect=jump):
                    g.update(STEP,0,False,False)
                self.assertEqual(g.deaths,1);self.assertEqual(g.lives,2)

    def test_patrol_scarab_never_skips_the_hero_standing_on_its_route(self):
        g=self.g
        for cycle in CYCLES:
            with self.subTest(cycle=cycle):
                self.setUp();g.cycle=cycle;motion=g.beetle_motions[0]
                motion.state='patrol';g.hero=grounded_hero(motion.x,motion.y+28);g.invuln=0
                self.assertTrue(self.run_until_contact(2))

    def test_scarab_out_of_reach_never_kills_at_any_cycle(self):
        g=self.g
        for cycle in CYCLES:
            with self.subTest(cycle=cycle):
                self.setUp();g.cycle=cycle;motion=g.beetle_motions[0]
                motion.state='patrol'
                g.hero=grounded_hero(300);g.invuln=0
                for _ in range(120):
                    g.update(STEP,0,False,False);motion.state='patrol'
                self.assertEqual(g.deaths,0)

    def test_enemy_clock_and_score_are_capped_but_the_cycle_stays_real(self):
        g=self.g;g.cycle=50;motion=g.beetle_motions[0];seen=[]
        original=BeetleMotion.update
        def spy(self_,dt,t,*args,**kwargs):
            if self_ is motion:seen.append((dt,t))
            return original(self_,dt,t,*args,**kwargs)
        with patch.object(BeetleMotion,'update',autospec=True,side_effect=spy):g.update(STEP,0,False,False)
        self.assertAlmostEqual(seen[0][0],STEP*CYCLE_MULTIPLIER_CAP);self.assertAlmostEqual(seen[0][1],g.elapsed*CYCLE_MULTIPLIER_CAP)
        g.score=g.level_score=0;g.award_points(10);self.assertEqual(g.score,100);self.assertEqual(g.cycle,50)


if __name__=='__main__':unittest.main()
