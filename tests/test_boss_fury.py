"""Wounded bosses fire faster: +50 % below 60 % of life, +100 % below 30 %."""
import unittest
from jumpingjack.main import Hero,STEP
from jumpingjack.sobek import Sobek
from jumpingjack.ares import Ares
from jumpingjack.zeus import Zeus
from jumpingjack.hades import Hades
from jumpingjack.m16 import M16
from jumpingjack.pyroclaste import Pyroclaste
from jumpingjack.lohengrin import Lohengrin

SHOT_EVENT={Sobek:'shot',Ares:'shot',Zeus:'shot',Hades:'shot',M16:'laser',Pyroclaste:'flame'}


def shots_per_second(cls,hp,phase,seconds=600.):
    boss=cls();boss.hp=hp;boss.phase=phase;boss.change('idle');hero=Hero(300,650);hero.grounded=True
    shots=0;steps=round(seconds/STEP)
    for _ in range(steps):
        # Isolate the shooting cycle: no summons, no guard changes.
        boss.invocation=1e9;boss.guard_timer=6.;boss.guard_warning=0.
        boss.update(STEP,hero,1);boss.bolts.clear()
        shots+=boss.events.count(SHOT_EVENT[cls]);boss.events.clear()
    return shots/seconds


class BossFuryTest(unittest.TestCase):
    def test_rate_steps_follow_the_life_thresholds(self):
        for cls in SHOT_EVENT:
            boss=cls();full=boss.max_hp
            for hp in range(1,full+1):
                boss.hp=hp;ratio=hp/full
                expected=2. if ratio<.3 else 1.5 if ratio<.6 else 1.
                self.assertEqual(boss.fire_rate(),expected,(cls.__name__,hp))

    def test_measured_cadence_is_one_and_a_half_then_twice_the_initial_one(self):
        for cls in SHOT_EVENT:
            full=cls.max_hp
            for phase in (1,2):
                base=shots_per_second(cls,full,phase)
                self.assertGreater(base,0,cls.__name__)
                for hp,rate in ((round(full*.5),1.5),(round(full*.2),2.)):
                    measured=shots_per_second(cls,hp,phase)/base
                    self.assertAlmostEqual(measured,rate,delta=.06,msg=(cls.__name__,phase,hp,measured))

    def test_projectile_speed_and_pulse_lengths_are_unchanged(self):
        hero=Hero(300,650)
        for hp in (12,1):
            boss=Sobek();boss.hp=hp;boss.state='volley';boss.target=[300.,600.]
            boss.update(STEP,hero,1);bolt=boss.bolts[0]
            self.assertAlmostEqual((bolt.vx**2+bolt.vy**2)**.5,340.)
        for cls in (M16,Pyroclaste):
            boss=cls();boss.hp=1;boss.change('volley');boss.update(.5,hero,1)
            self.assertAlmostEqual(boss.timer,.5)

    def test_lohengrin_does_not_shoot_and_keeps_its_rhythm(self):
        boss=Lohengrin();boss.hp=1;boss.change('recover');boss.guard_timer=6.
        boss.update(.5,Hero(300,650),1);self.assertAlmostEqual(boss.timer,.5)


if __name__=='__main__':unittest.main()
