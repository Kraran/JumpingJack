import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
import tempfile
import unittest
from unittest.mock import PropertyMock,patch
from jumpingjack import malibu_level as beach
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.shark import spawns as shark_spawns,Shark,LANE,DEATH_TIME,POINTS as SHARK_POINTS,SharkSprites


def attack(shark,hero,crouch=False,jump_at=None,limit=6.):
    """Run one attack against a still hero; return the first state that bit him."""
    elapsed=0.;bitten=None;jumped=False
    while elapsed<limit:
        shark.update(STEP,hero,())
        if jump_at is not None and shark.state=='charge' and not jumped and abs(shark.x-hero.x)<jump_at:
            hero.vy=-790.;hero.grounded=False;jumped=True
        if jumped:
            hero.px,hero.py=hero.x,hero.y;hero.vy+=1550*STEP;hero.y=min(620.,hero.y+hero.vy*STEP)
        hero.crouch=hero.previous_crouch=1. if crouch else 0.
        if bitten is None and shark.hits(hero):bitten=shark.state
        elapsed+=STEP
        if shark.state=='return':break
    return bitten


class SharkBehaviourTests(unittest.TestCase):
    def test_patrol_turn_passes_through_front_in_both_directions(self):
        shark=Shark(0,beach.SHARKS)
        hero=self.hero()
        turns=[]
        for _ in range(round(11/STEP)):
            shark.update(STEP,hero,(),can_attack=False)
            self.assertLessEqual(abs(shark.yaw-shark.previous_yaw),.017)
            if shark.previous_yaw*shark.yaw<0:
                turns.append(shark.sample()[2])
                self.assertEqual(shark.sample()[1],69)
        self.assertEqual(turns,[-1,1])

    def hero(self,x=1000.,face=-1):
        hero=Hero(x,620.);hero.grounded=True;hero.face=face;hero.px,hero.py=hero.x,hero.y
        return hero

    def test_patrol_swoop_warning_charge_brake_and_rearm(self):
        shark=Shark(0,((900.,300.),));hero=self.hero()
        seen=[shark.state]
        for _ in range(int(14/STEP)):
            shark.update(STEP,hero,())
            if shark.state!=seen[-1]:seen.append(shark.state)
        self.assertEqual(seen[:7],['patrol','approach','warning','charge','brake','return','patrol'])
        self.assertGreaterEqual(shark.attacks,1)

    def test_charge_runs_at_chest_height_in_front_then_behind(self):
        shark=Shark(0,((900.,300.),));hero=self.hero(face=-1)
        while shark.state!='charge':shark.update(STEP,hero,())
        self.assertAlmostEqual(shark.y,hero.y-LANE,delta=1)
        self.assertLess(shark.x,hero.x);self.assertEqual(shark.facing,1);self.assertFalse(shark.behind)
        while shark.state!='patrol':shark.update(STEP,hero,())
        while shark.state!='charge':shark.update(STEP,hero,())
        # Every second attack comes from behind Jack, who looks left.
        self.assertTrue(shark.behind);self.assertGreater(shark.x,hero.x);self.assertEqual(shark.facing,-1)

    def test_standing_hero_is_bitten_and_crouching_or_jumping_avoids_it(self):
        self.assertEqual(attack(Shark(0,((900.,300.),)),self.hero()),'charge')
        self.assertIsNone(attack(Shark(0,((900.,300.),)),self.hero(),crouch=True))
        self.assertIsNone(attack(Shark(0,((900.,300.),)),self.hero(),jump_at=185))

    def test_patrol_and_swoop_are_harmless_and_invulnerability_cancels(self):
        shark=Shark(0,((900.,300.),));hero=self.hero(900.)
        shark.x,shark.y=hero.x,hero.y-27
        self.assertFalse(shark.hits(hero))
        shark.update(STEP,hero,(),can_attack=False);self.assertEqual(shark.state,'patrol')

    def test_burnt_shark_falls_then_stops(self):
        shark=Shark(0,((900.,300.),));self.assertTrue(shark.ignite());self.assertFalse(shark.ignite())
        for _ in range(int(2/STEP)):shark.update(STEP,self.hero(),())
        self.assertEqual(shark.timer,DEATH_TIME);self.assertGreater(shark.y,300)
        self.assertFalse(shark.hits(self.hero(shark.x)))


class SharkGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory();root=Path(cls.temp.name)
        cls.game=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')

    @classmethod
    def tearDownClass(cls):
        cls.game.close();cls.temp.cleanup()

    def enter_malibu(self):
        g=self.game
        g.new_game();g.start_level(17);g.state='play'
        g.hero=Hero(31,620);g.hero.grounded=True
        for _ in range(400):
            g.update(STEP,-1,False,False)
            if g.in_malibu and g.malibu_fade==0:break
        self.assertTrue(g.in_malibu)
        return g

    def test_malibu_has_sharks_and_other_levels_none(self):
        g=self.enter_malibu()
        self.assertEqual(len(g.sharks),len(beach.SHARKS))
        self.assertEqual([s.home for s in g.sharks],list(beach.SHARKS))
        sprites=SharkSprites.load(Path(__file__).resolve().parents[1]/'assets')
        self.assertEqual(len(sprites.areas),2*(40+30))
        g.start_level(18);self.assertEqual(g.sharks,[])

    def test_bite_kills_with_an_electric_death_and_beam_scores(self):
        g=self.enter_malibu();g.invuln=0
        g.hero=Hero(10650,620);g.hero.grounded=True;g.hero.face=-1
        lives=g.lives
        for _ in range(int(8/STEP)):
            g.update(STEP,0,False,False)
            if g.hero_death.active:break
        self.assertEqual(g.hero_death.kind,'shark');self.assertTrue(g.hero_death.electrical)
        self.assertEqual(g.lives,lives-1)
        g.draw(1,present=False)
        data=validate(capture(g));self.assertEqual(data['hero_death']['kind'],'shark')
        g=self.enter_malibu();shark=g.sharks[1]
        score=g.score;kills=g.level_stats['kills']
        with patch.object(type(g.solar),'emitting',new_callable=PropertyMock,return_value=True),\
             patch.object(g.solar,'bounds',return_value=shark.hurtbox.inflate(-20,-20)):
            g.solar_hits()
        self.assertFalse(shark.alive);self.assertEqual(g.score-score,SHARK_POINTS)
        self.assertEqual(g.level_stats['kills'],kills+1)
        g.draw(1,present=False)

    def test_levels_5_and_8_get_sharks_from_the_second_cycle_only(self):
        from jumpingjack.greece_levels import LEVELS
        g=self.game
        for cycle,counts in ((1,(0,0)),(2,(2,1)),(3,(2,1))):
            g.new_game();g.cycle=cycle
            for level,count in zip((5,8),counts):
                g.start_level(level)
                self.assertEqual(len(g.sharks),count,(cycle,level))
                self.assertEqual([s.home for s in g.sharks],list(shark_spawns(LEVELS[level],cycle)))
                data=validate(capture(g));self.assertEqual(len(data['sharks']),count)
                if count:
                    # A cycle-2 save from before these sharks gets them intact.
                    older=capture(g);older['sharks']=[]
                    self.assertEqual(len(validate(older)['sharks']),count)
            g.start_level(6);self.assertEqual(g.sharks,[])

    def test_save_round_trip_and_old_saves_get_intact_sharks(self):
        g=self.enter_malibu()
        g.sharks[0].ignite();g.sharks[1].attacks=3;g.sharks[2].state='charge'
        g.sharks[1].yaw=.34
        g.sharks[1].previous_yaw=.35
        pose=g.sharks[1].sample(.5)
        data=validate(capture(g))
        self.assertEqual(len(data['sharks']),3)
        restore(g,data)
        self.assertEqual(g.sharks[1].sample(.5),pose)
        legacy=capture(g)
        for shark in legacy['sharks']:
            del shark['yaw'],shark['previous_yaw']
        migrated=validate(legacy)['sharks'][1]
        self.assertEqual(migrated['yaw'],migrated['facing'])
        self.assertFalse(g.sharks[0].alive);self.assertEqual(g.sharks[1].attacks,3)
        older=capture(g);del older['sharks']
        self.assertEqual(len(validate(older)['sharks']),3)
        broken=capture(g);broken['sharks'][1]['state']='swim'
        with self.assertRaises(ValueError):validate(broken)


if __name__=='__main__':unittest.main()
