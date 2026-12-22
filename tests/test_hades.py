"""Hades geometry, four-stage save boundaries and nested independent journeys."""
import os
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
import copy,json,tempfile,unittest
from pathlib import Path
from jumpingjack.main import Game,Hero,Platform,STEP
from jumpingjack.hades_levels import LEVELS
from jumpingjack.hades import Hades
from jumpingjack.sobek import platforms,Fireball
from jumpingjack.solar import SolarRay
from jumpingjack.savegame import capture,restore,validate
from tools.audit_balance import crossing,jump_windows


def document(game):return json.loads(json.dumps(capture(game)))


class HadesGeometry(unittest.TestCase):
    def test_duck_after_lock_avoids_the_shot_on_each_surface(self):
        solids=platforms(Platform)
        for x,y in ((430,650),(346,525),(290,385),(200,245)):
            with self.subTest(floor=y):
                boss=Hades();boss.change('idle')
                hero=Hero(x,y);hero.grounded=True
                for _ in range(300):
                    boss.update(STEP,hero,1)
                    if boss.bolts:break
                for down in (0,1):
                    bolt=copy.copy(boss.bolts[0])
                    hero.crouch=hero.previous_crouch=down
                    while bolt.alive:hit=bolt.update(STEP,hero,solids)
                    self.assertEqual(hit,not down)

    def test_exact_fifteen_hp_and_two_guard_lanes_in_both_postures(self):
        for guard in ('low','high'):
            for floor,lane in ((650,None),(525,'low'),(385,'high'),(245,None)):
                for down in (0,1):
                    with self.subTest(guard=guard,floor=floor,down=down):
                        boss=Hades();boss.state='idle';boss.guard=boss.guard_next=guard
                        hero=Hero(260 if floor==385 else 210 if floor==245 else 330,floor)
                        hero.grounded=True;hero.crouch=down
                        ray=SolarRay();ray.update(.16,hero,True)
                        for _ in range(5):boss.ray(ray,hero,platforms(Platform))
                        self.assertEqual(boss.hp,14 if lane is not None and guard!=lane else 15)

    def test_bolts_start_on_bident_and_roundtrip_without_changing_type(self):
        for guard in ('low','high'):
            boss=Hades();boss.state='volley';boss.guard=boss.guard_next=guard
            boss.update(STEP,Hero(330,525),1)
            self.assertEqual(len(boss.bolts),1);bolt=boss.bolts[0]
            self.assertIsInstance(bolt,Fireball);self.assertEqual((bolt.px,bolt.py),boss.projectile_origin())
            saved=Hades.from_document(json.loads(json.dumps(boss.document())))
            self.assertEqual(saved.document(),boss.document());self.assertIsInstance(saved.bolts[0],Fireball)


    def test_necropolis_covered_passage_needs_no_new_crawl_control(self):
        platforms,_=LEVELS[3].build(Platform)
        hero=Hero(4660,620);hero.grounded=True
        for _ in range(240):hero.update(STEP,1,False,False,platforms)
        self.assertGreater(hero.x,5040)

    def test_horizontal_gaps_and_optional_medal_routes_without_energy(self):
        for stage in (1,2,3):
            config=LEVELS[stage];platforms,gems=config.build(Platform)
            floors=[p for p in platforms if p.kind=='hades_floor']
            for a,b in zip(floors,floors[1:]):self.assertTrue(crossing(platforms,a,b,8)['valid'],(stage,a.x,b.x))
            last=config.MEDALLION[0]-90
            source=next(p for p in floors if p.x<=last-580<p.x+p.w)
            for x in (last-580,last-290,last):
                target=next(p for p in platforms if not p.ground and p.x==x)
                self.assertTrue(jump_windows(platforms,source,target,8)['valid'],(stage,x));source=target
            enemies=len(config.HOPLITES)+len(config.SCORPIONS)+len(config.GYROSPHERES)
            self.assertGreater(len(gems)*10,enemies*30)

    def test_every_tower_jump_and_resource_reserve(self):
        config=LEVELS[4];platforms,gems=config.build(Platform)
        source=platforms[0]
        route=[p for p in platforms if p.kind=='hades_ledge']
        branch=route.pop(-2)
        right=route.pop(-2)
        for start,end in ((route[-3],right),(right,route[-1])):
            objects=[copy.copy(p) for p in platforms]
            if start.x>end.x:
                for p in objects:p.x=config.LENGTH-p.x-p.w
            self.assertTrue(jump_windows(objects,objects[platforms.index(start)],objects[platforms.index(end)],
                                         8,pit_limit=config.BASE_Y+2)['valid'])
        for target in route:
            objects=platforms
            a,b=source,target
            if target.x<source.x or source.ground:
                objects=[copy.copy(p) for p in platforms]
                for p in objects:p.x=config.LENGTH-p.x-p.w
                a=objects[platforms.index(source)];b=objects[platforms.index(target)]
            self.assertTrue(jump_windows(objects,a,b,8,pit_limit=config.BASE_Y+2)['valid'],(source.x,source.y,target.x,target.y))
            source=target
        source=next(p for p in route if p.y==branch.y+170)
        objects=[copy.copy(p) for p in platforms]
        for p in objects:p.x=config.LENGTH-p.x-p.w
        self.assertTrue(jump_windows(objects,objects[platforms.index(source)],objects[platforms.index(branch)],8,pit_limit=config.BASE_Y+2)['valid'])
        self.assertGreater(len(gems)*10,(len(config.HOPLITES)+len(config.GYROSPHERES))*30)

    def test_all_supported_languages_have_captions(self):
        from jumpingjack.localization import CODES,translate
        from jumpingjack.hades_catalog import TEXTS,ROWS
        self.assertEqual(set(ROWS),set(CODES)-{'fr'})
        for language in ROWS:
            self.assertEqual(len(ROWS[language].split('|')),len(TEXTS))
            for title in TEXTS:self.assertTrue(translate(title,language))


class HadesJourney(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='jj-hades-tests-');root=Path(cls.temp.name)
        cls.g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
    @classmethod
    def tearDownClass(cls):cls.g.close();cls.temp.cleanup()
    def setUp(self):
        g=self.g;g.new_game();g.start_level(8);g.state='play';g.enter_secret_olympus()

    def enter(self):
        g=self.g;g.hero=Hero(1700,621);g.hero.vy=220;g.hero.grounded=False
        g.update(STEP,0,False,False);self.assertTrue(g.in_hades)

    def finish(self):
        g=self.g;config=g.secret_config
        g.hero=Hero(*(config.SUMMIT if g.tower_config is not None else (config.LENGTH-220,620)))
        g.hero.grounded=True;g.invuln=99;g.update(STEP,0,False,False)
        if g.tower_config is not None:
            self.assertTrue(g.temple_exit.active)
            self.assertEqual(g.state,'play')
            for _ in range(600):
                g.update(STEP,0,False,False)
                if g.sobek is not None:break
            self.assertFalse(g.temple_exit.active)
            self.assertIsInstance(g.sobek,Hades)
            self.assertEqual(g.sobek.hp,15)
            self.assertFalse(g.can_save())
            saved=document(g);restore(g,saved);g.state='play'
            self.assertIsInstance(g.sobek,Hades)
            g.sobek.hp=0;g.sobek.change('defeat')
            for _ in range(400):
                g.update(STEP,0,False,False)
                if g.state=='win':break
            self.assertFalse(g.complete_hades_stage())
            self.assertTrue(g.menu.results_boss)
            self.assertEqual(g.secret_victory,'hades')
            self.assertEqual(g.results_summary(),{k:v+g.secret_hades['banked'][k] for k,v in g.level_summary().items()})
            g.draw(1,present=False)
        if g.tower_config is None:
            self.assertEqual(g.state,'play')
            for _ in range(240):
                jump=config.stage==2 and g.hero.grounded and g.hero.x>=config.LENGTH-30
                g.update(STEP,1,jump,jump)
                if g.state=='win':break
            self.assertGreater(g.hero.x,config.LENGTH)
            if config.stage==2:self.assertFalse(g.hero.grounded)
        self.assertEqual(g.state,'win');self.assertTrue(g.can_save());self.assertFalse(g.boss_pending())

    def test_tower_door_skeleton_and_death_keep_boss_progress(self):
        from support import finish_respawn
        from jumpingjack.hoplite import Hoplite
        g=self.g;self.enter();g.secret_hades['stage']=4;g.reset()
        g.complete_hades_stage()
        self.assertFalse(g.secret_hades['completed'])
        g.hero=Hero(*LEVELS[4].SUMMIT);g.hero.grounded=True
        for _ in range(120):g.update(STEP,0,False,False)
        self.assertTrue(g.temple_exit.active)
        restore(g,document(g));g.state='play'
        for _ in range(600):
            g.update(STEP,0,False,False)
            if g.sobek:break
        boss=g.sobek;boss.hp=8;boss.invocation=0;boss.change('idle')
        for _ in range(420):
            g.update(STEP,0,False,False)
            if boss.minion:break
        self.assertIsInstance(boss.minion,Hoplite)
        validate(document(g))
        lives=g.lives;g.kill_hero(fire=(g.hero.x,g.hero.y));finish_respawn(g)
        self.assertIsInstance(g.sobek,Hades)
        self.assertEqual((g.lives,g.sobek.hp),(lives-1,8))
        validate(document(g))

    def test_live_fall_has_no_life_cost_and_does_not_finish_level08(self):
        g=self.g;lives=g.lives;g.energy.value=0;self.enter()
        self.assertEqual((g.lives,g.level_id,g.secret_hades['stage']),(lives,8,1))
        self.assertFalse(g.in_secret_olympus);self.assertFalse(g.can_save());self.assertIsNone(g.sobek)
        self.assertIsNone(g.waterfall_audio_source());validate(document(g))

    def test_all_four_boundaries_save_restore_and_return_to_level08_with_one_life(self):
        g=self.g;g.taken={0,42};g.hoplites[0].ignite();g.level_stats['shards']=2
        self.enter();parent=copy.deepcopy(g.secret_hades['parent']);initial=g.lives
        for stage in range(1,5):
            self.assertEqual(g.secret_hades['stage'],stage)
            self.assertEqual(g.tower_config is not None,stage==4)
            self.finish();saved=document(g);validate(saved);score=g.score
            restore(g,saved);self.assertEqual(document(g),saved);g.state='win'
            self.assertTrue(g.save_slot(0));self.assertEqual(g.score,score)
            g.continue_or_restart()
        self.assertFalse(g.in_secret_excursion);self.assertEqual(g.level_id,8)
        self.assertFalse(g.in_hades);self.assertIsNone(g.sobek)
        self.assertEqual(g.lives,initial+1)
        self.assertEqual(g.taken,set(parent['secret_olympus']['parent']['taken']))
        self.assertTrue(g.hero.grounded)
        self.assertFalse(g.enter_secret_olympus());self.assertFalse(g.level_bonus_awarded)
        validate(document(g));restore(g,document(g));self.assertFalse(g.enter_hades())

    def test_medals_are_unique_across_restarts_and_stages(self):
        g=self.g;self.enter();before=g.medallions.count
        for stage in range(1,5):
            anchor=g.secret_config.MEDALLION;g.hero=Hero(anchor[0],anchor[1]+45);g.hero.grounded=True
            g.collect_hades_medallion();g.collect_hades_medallion()
            self.assertEqual(g.secret_hades['collected'],list(range(stage)))
            if stage==1:
                g.restart_level();g.collect_hades_medallion();self.assertEqual(g.secret_hades['collected'],[0])
            self.finish();g.continue_or_restart()
        self.assertEqual(g.medallions.count,(before+4)%3)

    def test_death_keeps_current_stage_checkpoint_and_dead_enemies(self):
        from support import finish_respawn
        g=self.g;self.enter();g.checkpoint=g.secret_config.CHECKPOINTS[0];g.check_index=1
        g.hoplites[0].ignite();g.taken={0};lives=g.lives
        g.kill_hero(pit=True);finish_respawn(g)
        self.assertTrue(g.in_hades);self.assertEqual(g.secret_hades['stage'],1)
        self.assertEqual(g.lives,lives-1);self.assertEqual((g.hero.x,g.hero.y),g.checkpoint)
        self.assertFalse(g.hoplites[0].alive);self.assertEqual(g.taken,{0});validate(document(g))

    def test_independent_hotseat_and_rewind(self):
        g=self.g;g.new_game(2);g.start_level(8);g.state='play';g.enter_secret_olympus();self.enter()
        self.finish();g.continue_or_restart();self.assertEqual(g.secret_hades['stage'],2)
        g.hotseat.next_turn(g);self.assertFalse(g.in_hades)
        g.hotseat.next_turn(g);self.assertTrue(g.in_hades);self.assertEqual(g.secret_hades['stage'],2)
        g.state='play';g.timeline.clear(g);g.timeline.record(g,.04);g.hero.x+=40;g.timeline.record(g,.04)
        x=g.hero.x;g.timeline.rewind(g,.04);self.assertLess(g.hero.x,x)
        validate(document(g))

    def test_final_game_over_is_final_and_dead_fall_never_enters_hades(self):
        from support import finish_respawn
        g=self.g;g.hero=Hero(1700,560);g.kill_hero(pit=True);finish_respawn(g)
        self.assertFalse(g.in_hades)
        self.enter();g.lives=1;g.kill_hero(pit=True);finish_respawn(g)
        self.assertEqual((g.state,g.lives),('game_over',0));self.assertTrue(g.in_hades)
        self.assertFalse(g.can_save());self.assertFalse(g.leave_hades())

    def test_malformed_nested_state_is_rejected(self):
        self.enter();data=document(self.g)
        for mutate in (lambda d:d['secret_hades'].update(stage=5),
                       lambda d:d['secret_hades'].update(return_to=[1700,620]),
                       lambda d:d['secret_hades'].update(completed=True),
                       lambda d:d['secret_hades']['parent'].update(level=3)):
            bad=copy.deepcopy(data);mutate(bad)
            with self.assertRaises(ValueError):validate(bad)


if __name__=='__main__':unittest.main()
