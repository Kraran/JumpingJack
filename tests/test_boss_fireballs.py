import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json,unittest
from jumpingjack.main import Game,Hero,Platform,STEP
from jumpingjack.scorpion import LaserBolt
from jumpingjack.sobek import Sobek,Fireball,platforms
from jumpingjack.ares import Ares
from jumpingjack.savegame import capture,restore,validate

class BossFireballFlight(unittest.TestCase):
    def test_slow_fireballs_reach_both_distant_walls_and_explode_once(self):
        solids=platforms(Platform);hero=Hero(600,650)
        for x,vx,contact in ((1040.,-340.,21.),(80.,340.,1259.)):
            bolt=Fireball(x,300.,vx,0.);impacts=[]
            for _ in range(600):
                bolt.update(STEP,hero,solids,can_hit=False,on_impact=lambda x,y,impacts=impacts:impacts.append((x,y)))
                if not bolt.alive:break
            self.assertFalse(bolt.alive);self.assertEqual(len(impacts),1)
            self.assertAlmostEqual(bolt.x,contact);self.assertGreater(bolt.age,2.5)
            bolt.update(STEP,hero,solids,on_impact=lambda x,y,impacts=impacts:impacts.append((x,y)))
            self.assertEqual(len(impacts),1)

    def test_real_ares_shot_reaches_the_far_ledge_after_the_hero_dodges(self):
        hero=Hero(260,385);solids=platforms(Platform)
        for guard in ('low','high'):
            for cycle in (1,2,3,10):
                boss=Ares();boss.state='volley';boss.guard=boss.guard_next=guard
                boss.target=[hero.x,hero.y-hero.body_height/2]
                boss.update(STEP,hero,cycle);bolt=boss.bolts[0];self.assertIsInstance(bolt,Fireball)
                impacts=[]
                for _ in range(600):
                    bolt.update(STEP,hero,solids,can_hit=False,on_impact=lambda x,y,impacts=impacts:impacts.append((x,y)))
                    if not bolt.alive:break
                self.assertEqual(len(impacts),1)
                self.assertLess(bolt.age,Fireball.LIFETIME)
                if cycle==1:self.assertGreater(bolt.age,LaserBolt.LIFETIME)

    def test_scorpion_lifetime_and_saved_fields_are_unchanged(self):
        laser=LaserBolt(500.,300.,340.,0.);fire=Fireball(500.,300.,340.,0.)
        self.assertEqual(vars(laser),vars(fire))
        hero=Hero(100,650);impacts=[]
        laser.update(2.51,hero,[],can_hit=False,on_impact=lambda *p,impacts=impacts:impacts.append(p))
        fire.update(2.51,hero,[],can_hit=False,on_impact=lambda *p,impacts=impacts:impacts.append(p))
        self.assertFalse(laser.alive);self.assertTrue(fire.alive);self.assertEqual(impacts,[])
        fire.update(2.5,hero,[],can_hit=False,on_impact=lambda *p,impacts=impacts:impacts.append(p))
        self.assertFalse(fire.alive);self.assertEqual(impacts,[])

    def test_current_boss_records_restore_long_flights_without_new_fields(self):
        for kind in (Sobek,Ares):
            boss=kind();boss.bolts=[Fireball(150.,300.,-340.,0.,age=2.7)]
            data=json.loads(json.dumps(boss.document()));restored=kind.from_document(data)
            self.assertEqual(restored.document(),data)
            self.assertIsInstance(restored.bolts[0],Fireball)
            impacts=[]
            for _ in range(120):
                restored.bolts[0].update(STEP,Hero(600,650),platforms(Platform),can_hit=False,on_impact=lambda *p,impacts=impacts:impacts.append(p))
            self.assertEqual(len(impacts),1)

class BossFireballPersistence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()

    def test_long_flights_survive_saved_independent_hotseat_runs(self):
        g=self.g;g.new_game(2)
        g.start_level(8);g.enter_sobek();g.state='play'
        g.sobek.bolts=[Fireball(150.,300.,-340.,0.,age=2.7)]
        g.hotseat.next_turn(g);g.start_level(4);g.enter_sobek();g.state='play'
        g.sobek.bolts=[Fireball(150.,300.,-340.,0.,age=3.1)]
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data)
        self.assertIsInstance(g.sobek.bolts[0],Fireball);self.assertEqual(g.sobek.bolts[0].age,3.1)
        g.hotseat.next_turn(g)
        self.assertEqual(g.level_id,8);self.assertEqual(g.sobek.bolts[0].age,2.7)
        self.assertIsInstance(g.sobek.bolts[0],Fireball)
