import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'

from pathlib import Path
import tempfile
import unittest

from jumpingjack import malibu_level as beach
from jumpingjack.hollywood_levels import LEVELS
from jumpingjack.main import Game,Hero,Platform,STEP,VIEW_W
from jumpingjack.savegame import capture,restore,validate
from tools.audit_balance import crossing


class MalibuGeometry(unittest.TestCase):
    def test_westbound_crossings_and_medallion_spread(self):
        platforms,_=beach.build(Platform)
        # Audit takes rightward jumps. Reverse the geometry to exercise the
        # westbound run-ups and retain all ledges that can block headroom.
        for platform in platforms:
            platform.x=beach.LENGTH-platform.x-platform.w
        floors=sorted((p for p in platforms if p.ground),key=lambda p:p.x)
        for a,b in zip(floors,floors[1:]):
            self.assertTrue(crossing(platforms,a,b,17)['valid'],(a.x,b.x))
        span=beach.MEDALLIONS[-1][0]-beach.MEDALLIONS[0][0]
        self.assertAlmostEqual(span,2*VIEW_W,delta=120)


class MalibuJourney(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        root=Path(cls.temp.name)
        cls.game=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')

    @classmethod
    def tearDownClass(cls):
        cls.game.close()
        cls.temp.cleanup()

    def test_both_exits_preserve_the_two_levels_without_duplicate_rewards(self):
        g=self.game
        g.new_game()
        g.start_level(17)
        g.state='play'
        g.energy.reset(45)
        g.taken.add(0)
        g.vases[0].shatter()
        g.level_stats.update(shards=1,props=1)
        g.hero=Hero(31,620)
        g.hero.grounded=True
        for _ in range(120):
            g.update(STEP,-1,False,False)
            if g.malibu_fade<0:
                break
        self.assertLess(g.malibu_fade,0)
        self.assertFalse(g.in_malibu)
        for _ in range(120):
            g.update(STEP,-1,False,False)
            if g.in_malibu:
                break
        self.assertEqual((g.level_id,g.hero.x,g.hero.face,g.cam),(17,beach.START[0],-1,beach.LENGTH-VIEW_W))
        self.assertGreater(g.malibu_fade,0)
        self.assertFalse(g.can_save())
        self.assertEqual((len(g.scorpions),len(g.crocodiles),len(g.gyrospheres)),(3,1,3))
        boulevard=g.secret_malibu['parent']
        lives=g.lives
        for x,y in reversed(beach.MEDALLIONS):
            g.hero=Hero(x,y+30)
            g.collect_secret_medallions()
        g.taken.add(0)
        g.scorpions[0].ignite()
        g.crocodiles[0].ignite()
        g.gyrospheres[0].destroy()
        g.checkpoint=beach.CHECKPOINTS[0]
        g.check_index=1
        g.level_stats.update(shards=1,kills=3)
        data=validate(capture(g))
        restore(g,data)
        g.state='play'
        self.assertTrue(g.in_malibu)
        self.assertEqual(g.secret_malibu['collected'],[0,1,2])
        g.hero=Hero(100,620)
        g.hero.grounded=True
        for _ in range(180):
            g.update(STEP,-1,False,False)
            if not g.in_malibu:
                break
        self.assertEqual((g.level_id,g.hero.x,g.lives,g.energy.value),(17,beach.RETURN[0],lives+1,45))
        self.assertFalse(g.in_malibu)
        self.assertFalse(g.malibu_exit_threshold(-1))
        self.assertEqual(g.level_summary()['medallions'],3)
        self.assertEqual(g.level_summary()['shards'],2)
        self.assertEqual(g.taken,{0})
        self.assertTrue(g.vases[0].broken)
        self.assertEqual((g.hero.x,g.hero.y),LEVELS[17].START)
        saved=validate(capture(g))
        for key in ('elapsed','taken','vases','beetles','obelisks','checkpoint'):
            self.assertEqual(saved[key],boulevard[key],key)
        parked=saved['secret_malibu']['beach']
        restore(g,saved)
        g.state='play'

        for _ in range(240):
            g.update(STEP,-1,False,False)
            if g.in_malibu:
                break
        self.assertTrue(g.in_malibu)
        self.assertEqual(g.secret_malibu['collected'],[0,1,2])
        self.assertNotIn('secret_malibu',g.secret_malibu['parent'])
        resumed=capture(g)
        for key in ('elapsed','taken','scorpions','crocodiles','gyrospheres',
                    'obelisks','checkpoint','check_index'):
            self.assertEqual(resumed[key],parked[key],key)
        self.assertFalse(any(enemies[0].alive for enemies in (g.scorpions,g.crocodiles,g.gyrospheres)))
        score=g.score
        for x,y in reversed(beach.MEDALLIONS):
            g.hero=Hero(x,y+30)
            g.collect_secret_medallions()
        self.assertEqual((g.score,g.lives),(score,lives+1))

        g.hero=Hero(*beach.START)
        g.hero.grounded=True
        for _ in range(240):
            g.update(STEP,1,False,False)
            if not g.in_malibu:
                break
        self.assertFalse(g.in_malibu)
        self.assertEqual((g.level_id,g.hero.x,g.hero.y),(17,*LEVELS[17].START))
        summary=g.level_summary()
        self.assertEqual((g.score,g.lives,summary['medallions']),(score,lives+1,3))
        self.assertEqual((summary['shards'],summary['kills'],summary['props']),(2,3,1))
        self.assertEqual(g.taken,{0})
        self.assertTrue(g.vases[0].broken)

        for _ in range(240):
            g.update(STEP,-1,False,False)
            if g.in_malibu:
                break
        self.assertTrue(g.in_malibu)
        self.assertEqual(validate(capture(g))['secret_malibu']['collected'],[0,1,2])
