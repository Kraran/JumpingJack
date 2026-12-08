import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import json
import unittest
from jumpingjack.main import Game,Hero,Platform,STEP
from jumpingjack.sobek import Sobek,platforms,SHARD_SURFACES,create_minion,CROC_LEFT,CROC_RIGHT
from jumpingjack.solar import SolarRay
from jumpingjack.energy import SolarEnergy
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.scorpion import LaserBolt
from jumpingjack import tower_level


class SobekRules(unittest.TestCase):
    def test_fireball_impacts_all_solid_faces_once_but_not_on_timeout(self):
        solids=platforms(Platform);hero=Hero(600,650)
        for values in ((600.,630.,0.,340.),(40.,400.,-340.,0.),
                       (1240.,400.,340.,0.),(200.,505.,0.,340.),
                       (400.,540.,-340.,0.),(200.,580.,0.,-340.),
                       (700.,530.,0.,340.)):
            with self.subTest(values=values):
                bolt=LaserBolt(*values);impacts=[]
                bolt.update(.15,hero,solids,can_hit=False,on_impact=lambda x,y,impacts=impacts:impacts.append((x,y)))
                self.assertFalse(bolt.alive);self.assertEqual(impacts,[(bolt.x,bolt.y)])
                bolt.update(.15,hero,solids,on_impact=lambda x,y,impacts=impacts:impacts.append((x,y)))
                self.assertEqual(len(impacts),1)
        bolt=LaserBolt(500.,300.,10.,0.,age=2.49);impacts=[]
        bolt.update(.02,hero,solids,on_impact=lambda x,y,impacts=impacts:impacts.append((x,y)))
        self.assertFalse(bolt.alive);self.assertFalse(impacts)

    def test_one_point_for_entire_beam_and_new_shot_can_hit(self):
        boss=Sobek();boss.state='idle';boss.guard='high';hero=Hero(500,525);hero.grounded=True
        ray=SolarRay();energy=SolarEnergy();energy.reset(100)
        for i in range(50):
            ray.update(STEP,hero,i==0,energy);boss.ray(ray,hero,[])
        self.assertEqual(boss.hp,11)
        for i in range(100):
            ray.update(STEP,hero,i==40,energy);boss.ray(ray,hero,[])
        self.assertEqual(boss.hp,10)

    def test_parried_shot_cannot_damage_after_guard_drops(self):
        boss=Sobek();boss.state='idle';boss.guard='low'
        hero=Hero(500,525);hero.grounded=True;ray=SolarRay()
        ray.update(.16,hero,True);boss.ray(ray,hero,[])
        self.assertEqual(boss.hp,12);self.assertTrue(boss.ray_touched)
        boss.guard='high';ray.update(.02,hero);boss.ray(ray,hero,[])
        self.assertEqual(boss.hp,12)

    def test_only_the_two_attack_platforms_can_hit_in_both_postures(self):
        for guard in ('low','high'):
            for floor,lane in ((650,None),(525,'low'),(385,'high'),(245,None),(450,None)):
                for crouch in (False,True):
                    boss=Sobek();boss.state='idle';boss.guard=guard
                    hero=Hero(260 if floor==385 else 210 if floor==245 else 330,floor);hero.grounded=True;hero.crouch=float(crouch)
                    ray=SolarRay();ray.update(.16,hero,True)
                    boss.ray(ray,hero,platforms(Platform))
                    expected=11 if lane is not None and lane!=guard else 12
                    self.assertEqual(boss.hp,expected,(guard,floor,crouch))

    def test_guard_persists_through_attacks_and_random_schedule_roundtrips(self):
        boss=Sobek(132);hero=Hero(500,525);seen=set()
        for _ in range(3000):
            boss.update(STEP,hero,1);seen.add(boss.guard)
            boss.bolts.clear()
            if boss.hp>0:self.assertIsNotNone(boss.shield)
        self.assertEqual(seen,{'high','low'})
        saved=Sobek.from_document(boss.document())
        for _ in range(800):
            boss.update(STEP,hero,1);saved.update(STEP,hero,1)
            boss.bolts.clear();saved.bolts.clear()
        self.assertEqual(boss.document(),saved.document())
        other=Sobek(387);self.assertNotEqual(boss.rng,other.rng)

    def test_guard_does_not_change_mid_ray(self):
        boss=Sobek();boss.state='idle';boss.guard_next='high';boss.guard_warning=.1
        boss.update_guard(.2,True);self.assertEqual(boss.guard,'low')
        boss.update_guard(.2,False);self.assertEqual(boss.guard,'high')

    def test_physical_shield_does_not_stop_a_beam_above_sobek(self):
        boss=Sobek();boss.state='idle'
        for guard in ('low','high'):
            boss.guard=guard
            self.assertEqual(boss.shield.ray_distance(300.,229.,1,700.),700.)
            self.assertLess(boss.shield.ray_distance(300.,509. if guard=='low' else 369.,1,700.),700.)

    def test_mask_and_render_use_the_same_animation_frame(self):
        from jumpingjack.sobek_shield import geometry,frame_key
        boss=Sobek();boss.guard_next='high';boss.guard_warning=.15
        frame=geometry()['frames'][frame_key(boss)]
        self.assertIs(boss.shield.frame,frame)
        self.assertTrue(frame_key(boss).startswith('move-'))

    def test_random_three_shards_reach_all_four_surfaces_without_energy_impasse(self):
        boss=Sobek();hero=Hero();energy=SolarEnergy();energy.reset(0);seen=set()
        surfaces=[platforms(Platform)[i] for i in (0,3,4,5)]
        for _repeat in range(48):
            seen.add(boss.shard_group);support=surfaces[SHARD_SURFACES[boss.shard_group]]
            sites=list(boss.shard_spawns());self.assertEqual(len(sites),3)
            self.assertEqual(sum(value==0 for value in boss.shards),3)
            for _i,x,y in sites:
                self.assertTrue(support.x+20<x<support.x+support.w-20)
                self.assertEqual(y,support.y-42)
                hero.x=x;hero.y=support.y
                self.assertEqual(len(boss.collect(hero,energy)),1)
            self.assertTrue(energy.spend_ray());self.assertEqual(boss.shard_wait,2)
            group=boss.shard_group;boss.update(1.,hero,1)
            self.assertTrue(all(boss.shards));self.assertEqual(boss.shard_group,group)
            boss.update(1.,hero,1)
        self.assertEqual(seen,{0,1,2,3});self.assertEqual(energy.value,0)

    def test_partial_shards_and_random_future_resume_exactly_at_every_site(self):
        for group in range(4):
            boss=Sobek();boss.shard_group=group
            boss.shards=[0. if i//3==group%2 else 2. for i in range(6)]
            i,x,y=next(boss.shard_spawns());hero=Hero(x,y+42);energy=SolarEnergy()
            boss.collect(hero,energy)
            resumed=Sobek.from_document(json.loads(json.dumps(boss.document())))
            self.assertEqual(resumed.document(),boss.document())
            for _ in range(20):
                boss.spawn_shards();resumed.spawn_shards()
                self.assertEqual(resumed.document(),boss.document())

    def test_spawn_is_bounded_and_delayed_if_gate_occupied(self):
        boss=Sobek();hero=Hero(300,650);boss.state='summon';boss.spawn_x=560.;boss.timer=1.79
        hero.x=560;boss.update(.02,hero,1);self.assertIsNone(boss.minion)
        hero.x=300;boss.update(.7,hero,1);self.assertIsNotNone(boss.minion)
        original=boss.minion;boss.invocation=0;boss.state='idle';boss.timer=1.
        boss.update(STEP,hero,1);self.assertIs(boss.minion,original);self.assertNotEqual(boss.state,'summon')

    def test_cycle_does_not_compress_telegraphs_or_expand_hp(self):
        for cycle in (1,2,3,100):
            boss=Sobek();boss.state='aim';hero=Hero(300,650)
            for _ in range(80):boss.update(STEP,hero,cycle)
            self.assertEqual(boss.state,'aim');self.assertEqual(boss.hp,12)
            boss.timer=.85;boss.update(STEP,hero,cycle);boss.update(STEP,hero,cycle)
            self.assertAlmostEqual((boss.bolts[0].vx**2+boss.bolts[0].vy**2)**.5,340*(1+.1*min(2,cycle-1)))

    def test_model_roundtrip_minion_shots_and_shards(self):
        boss=Sobek();boss.state='summon';boss.spawn_x=560.;boss.timer=1.8
        boss.update(STEP,Hero(300,650),1);boss.shards[2]=1.25
        boss.bolts=[LaserBolt(700.,400.,-100.,100.)]
        doc=json.loads(json.dumps(boss.document()))
        self.assertEqual(Sobek.from_document(doc).document(),doc)
        invalid=copy.deepcopy(doc);invalid['hp']=0
        with self.assertRaises(ValueError):Sobek.from_document(invalid)

    def test_floor_crosses_the_entire_dais_frontage_in_both_directions(self):
        solids=platforms(Platform);hero=Hero(400,650);hero.grounded=True;boss=Sobek();boss.state='idle'
        for axis in (1,-1):
            for _ in range(360):
                hero.update(STEP,axis,False,False,solids,allow_glide=False)
                self.assertTrue(hero.grounded);self.assertEqual(hero.y,650)
                self.assertFalse(boss.hits(hero))
            self.assertGreater(hero.x,1200) if axis==1 else self.assertLess(hero.x,400)

    def test_crocodile_patrol_crosses_the_dais_and_roundtrips_at_right_edge(self):
        enemy=create_minion(144.);hero=Hero(300,245);left=right=enemy.x
        for _ in range(10000):
            enemy.update(STEP,hero,can_attack=False)
            left=min(left,enemy.x);right=max(right,enemy.x)
            self.assertTrue(CROC_LEFT<=enemy.x<=CROC_RIGHT)
        self.assertAlmostEqual(left,CROC_LEFT);self.assertAlmostEqual(right,CROC_RIGHT)
        boss=Sobek();boss.minion=enemy;boss.spawn_x=144.;enemy.x=enemy.px=1100.
        restored=Sobek.from_document(json.loads(json.dumps(boss.document())))
        self.assertEqual(restored.minion.x,1100.)
        self.assertEqual(restored.minion.floor_right,1264.)

    def test_silhouette_removes_empty_head_and_tail_contact_but_sweeps_the_body(self):
        boss=Sobek();boss.state='idle'
        for x,y in ((900,235),(1080,545),(810,270),(900,650)):
            hero=Hero(x,y);self.assertFalse(boss.hits(hero),(x,y))
        self.assertTrue(boss.hits(Hero(900,480)))
        hero=Hero(900,650);hero.py=200
        self.assertTrue(boss.hits(hero),'A fast crossing must not tunnel through the painted body')

    def test_a_shield_behind_the_body_cannot_parry_a_rear_shot(self):
        boss=Sobek();boss.state='idle';boss.guard='low'
        hero=Hero(1100,525);hero.grounded=True;hero.face=-1
        ray=SolarRay();ray.update(.16,hero,True);boss.ray(ray,hero,platforms(Platform))
        self.assertEqual(boss.hp,11)

    def test_normal_jump_landing_and_drop_work_on_the_dais_top(self):
        solids=platforms(Platform);boss=Sobek();boss.state='idle'
        hero=Hero(610,650);hero.grounded=True
        landed=False
        for tick in range(220):
            error=720-(hero.x+hero.vx*abs(hero.vx)/3500)
            axis=1 if error>4 else -1 if error<-4 else 0
            hero.update(STEP,axis,False,tick==0,solids,allow_glide=False)
            self.assertFalse(boss.hits(hero))
            if tick>2 and hero.grounded and hero.y==550:landed=True;break
        self.assertTrue(landed)
        hero.vx=0;minimum=hero.y
        for tick in range(160):
            hero.update(STEP,0,False,tick==0,solids,allow_glide=False);minimum=min(minimum,hero.y)
            self.assertFalse(boss.hits(hero))
        self.assertLess(minimum,400);self.assertTrue(hero.grounded);self.assertEqual(hero.y,550)
        hero.update(STEP,0,False,True,solids,drop=True)
        self.assertEqual(hero.drop_support.kind,'sobek_dais_top')
        for _ in range(160):hero.update(STEP,0,False,False,solids,allow_glide=False)
        self.assertTrue(hero.grounded);self.assertEqual(hero.y,650)


class SobekIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        self.g.hotseat=None;self.g.new_game();self.g.start_level(4);self.g.state='play';self.g.sound_on=False
        self.g.enter_sobek();self.g.sobek.state='idle'

    def test_summit_shows_results_then_enters_arena_without_duplicate_bonus(self):
        g=self.g;g.start_level(4);g.state='play';g.taken={0,1};g.vases[0].shatter()
        tower_platforms=g.platforms;g.hero=Hero(*tower_level.SUMMIT);g.hero.grounded=True
        g.invuln=100;before=g.score;g.update(STEP,0,False,False)
        self.assertIsNone(g.sobek);self.assertEqual(g.state,'win');self.assertEqual(g.score,before+4300)
        g.continue_or_restart()
        self.assertIsNotNone(g.sobek);self.assertEqual(g.state,'play');self.assertEqual(g.score,before+4300)
        self.assertIs(g.platforms,tower_platforms);self.assertEqual(g.taken,{0,1});self.assertTrue(g.vases[0].broken)

    def test_exact_save_resume_and_current_nonboss_save(self):
        g=self.g;g.sobek.hp=8;g.sobek.shards[0]=1.25;g.sobek.timer=.2
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data)
        self.assertEqual(capture(g),data)
        g.start_level(4);data=capture(g);self.assertNotIn('sobek',data)
        restore(g,data);self.assertIsNone(g.sobek)

    def test_save_drop_support_uses_arena_platforms(self):
        g=self.g;p=g.sobek_platforms[3];g.hero=Hero(p.x+80,p.y);g.hero.grounded=True
        g.hero.update(STEP,0,False,True,g.collision_platforms(),drop=True)
        data=capture(g);restore(g,json.loads(json.dumps(data)))
        self.assertIs(g.hero.drop_support,g.sobek_platforms[3])

    def test_dais_drop_save_load_keeps_the_platform_and_damaged_boss(self):
        g=self.g;g.sobek.hp=5;g.sobek.phase=2
        g.hero=Hero(720,550);g.hero.grounded=True
        g.update(STEP,0,False,True,drop=True)
        data=json.loads(json.dumps(capture(g)));restore(g,data)
        self.assertEqual(g.hero.drop_support.kind,'sobek_dais_top')
        for _ in range(160):g.update(STEP,0,False,False)
        self.assertTrue(g.hero.grounded);self.assertEqual(g.hero.y,650)
        self.assertEqual(g.sobek.hp,5)

    def test_death_resets_attempt_preserves_progress_and_final_game_over(self):
        g=self.g;g.sobek.hp=3;g.taken={0};g.sobek.bolts=[LaserBolt(400.,400.,-100.,100.)]
        g.kill_hero();self.assertTrue(g.resurrection.active)
        g.respawn_hero();self.assertEqual(g.sobek.hp,3);self.assertEqual(g.sobek.phase,2);self.assertFalse(g.sobek.bolts)
        self.assertEqual(g.taken,{0});self.assertEqual(g.energy.value,60);self.assertEqual(g.hero.y,650)
        g.lives=1;g.resurrection.active=False;g.kill_hero();self.assertEqual(g.state,'game_over')

    def test_body_contact_burns_once_then_respawns_with_boss_hp_preserved(self):
        from support import finish_respawn
        g=self.g;g.sobek.hp=5;g.sobek.phase=2;g.invuln=0
        g.hero=Hero(900,550);g.hero.grounded=True
        self.assertTrue(g.sobek.hits(g.hero))
        lives=g.lives;deaths=g.deaths
        g.update(STEP,0,False,False)
        self.assertTrue(g.hero_death.active);self.assertEqual(g.hero_death.kind,'fire')
        for _ in range(30):g.update(STEP,1,True,True,fire=True)
        self.assertEqual((g.lives,g.deaths),(lives-1,deaths+1))
        self.assertFalse(g.solar.active)
        g.draw(1,present=False)
        saved=json.loads(json.dumps(capture(g)));validate(saved);restore(g,saved)
        self.assertEqual(g.hero_death.kind,'fire')
        finish_respawn(g)
        self.assertEqual((g.lives,g.deaths,g.sobek.hp,g.sobek.phase),(lives-1,deaths+1,5,2))

    def test_sobek_fireball_burns_and_plays_fire_sound_once(self):
        from unittest.mock import patch
        g=self.g;g.invuln=0;g.sobek.hp=7
        g.hero=Hero(600,650);g.hero.grounded=True
        g.sobek.bolts=[LaserBolt(590.,620.,340.,0.)]
        with patch.object(g,'sound') as sound:
            g.update(STEP,0,False,False)
            self.assertTrue(g.hero_death.active);self.assertEqual(g.hero_death.kind,'fire')
            self.assertFalse(g.sobek.bolts)
            self.assertEqual(len(g.sobek.impacts),1)
            for _ in range(30):g.update(STEP,0,False,False)
            self.assertEqual(sum(c.args==('fire_death',) for c in sound.call_args_list),1)
        self.assertEqual(g.sobek.hp,7)

    def test_fire_impact_animates_during_death_freezes_in_pause_and_expires(self):
        g=self.g;g.invuln=0;g.hero=Hero(600,650);g.hero.grounded=True
        g.sobek.bolts=[LaserBolt(590.,620.,340.,0.)]
        g.update(STEP,0,False,False)
        self.assertEqual(len(g.sobek.impacts),1)
        g.update(.1,0,False,False);self.assertAlmostEqual(g.sobek.impacts[0][2],.1)
        g.state='pause';g.update(.2,0,False,False)
        self.assertAlmostEqual(g.sobek.impacts[0][2],.1)
        g.state='play';g.draw(1,present=False)
        saved=capture(g);restore(g,saved)
        self.assertFalse(g.sobek.impacts)  # Visuals never leak across restored players.
        g.sobek.fire_impact(500.,400.)
        for _ in range(65):g.update(STEP,0,False,False)
        self.assertFalse(g.sobek.impacts)

    def test_protected_hero_detonates_fireball_without_losing_a_life(self):
        g=self.g
        for cheat,invuln in ((['INVI'],0),([],1)):
            g.cheats=cheat;g.invuln=invuln;g.hero=Hero(600,650);g.hero.grounded=True
            g.sobek.bolts=[LaserBolt(590.,620.,340.,0.)];g.sobek.impacts=[]
            lives=g.lives;g.update(STEP,0,False,False)
            self.assertEqual(g.lives,lives);self.assertFalse(g.sobek.bolts)
            self.assertEqual(len(g.sobek.impacts),1)

    def test_damaged_boss_stays_damaged_after_saved_death_and_next_life(self):
        g=self.g;g.sobek.hp=5;g.sobek.phase=2
        g.kill_hero();saved=json.loads(json.dumps(capture(g)));restore(g,saved)
        self.assertEqual(g.sobek.hp,5);self.assertTrue(g.resurrection.active)
        for _ in range(500):
            g.update(STEP,0,False,False)
            if not g.resurrection.active:break
        self.assertEqual(g.sobek.hp,5);self.assertEqual(g.sobek.phase,2)
        validate(capture(g))
        g.sobek.hp=2;g.kill_hero();g.respawn_hero()
        self.assertEqual(g.sobek.hp,2);self.assertEqual(g.sobek.phase,2)
        g.restart_level();g.enter_sobek();self.assertEqual(g.sobek.hp,12)

    def test_pause_fixes_clock_and_camera_during_death(self):
        g=self.g;g.state='pause';before=capture(g);g.update(1.,0,False,False)
        self.assertEqual(capture(g),before)
        g.state='play';g.kill_hero(laser=LaserBolt(300.,620.,1.,0.))
        for _ in range(30):g.update(STEP,0,False,False)
        self.assertEqual((g.cam,g.cam_y),(0,0));validate(capture(g))

    def test_zero_energy_collection_has_no_score_or_finite_counter(self):
        g=self.g;g.sobek.shard_group=0;g.sobek.shards=[0.]*3+[2.]*3
        g.energy.reset(0);g.hero=Hero(135,650);g.hero.grounded=True
        before=g.score;taken=set(g.taken);g.update(STEP,0,False,False)
        self.assertEqual(g.energy.value,10);self.assertEqual(g.score,before);self.assertEqual(g.taken,taken)

    def test_defeat_rewards_once_and_continues_to_atlas(self):
        g=self.g;g.sobek.hp=0;g.sobek.state='defeat';g.sobek.timer=3.
        g.update(STEP,0,False,False);self.assertEqual(g.state,'win');score=g.score
        g.state='play';g.update(STEP,0,False,False);self.assertEqual(g.score,score)
        g.continue_or_restart();self.assertEqual(g.state,'travel');g.finish_world_journey()
        self.assertEqual(g.level_id,5);self.assertIsNone(g.sobek)

    def test_hotseat_preserves_separate_bosses_and_resurrection(self):
        g=self.g;g.start_players(2);g.finish_world_journey();g.state='play'
        g.start_level(4);g.enter_sobek();g.sobek.hp=7
        g.hotseat.next_turn(g);g.start_level(4);g.enter_sobek();g.sobek.hp=4
        g.hotseat.next_turn(g);self.assertEqual(g.sobek.hp,7)
        g.state='play';g.kill_hero();self.assertEqual(g.sobek.hp,4)
        validate(capture(g));g.hotseat.next_turn(g);self.assertTrue(g.resurrection.active)
        g.respawn_hero();self.assertEqual(g.sobek.hp,7)

    def test_invincibility_protects_from_projectile(self):
        g=self.g;g.cheats=['INVI'];g.invuln=0;g.sobek.bolts=[LaserBolt(295.,620.,200.,0.)]
        lives=g.lives;g.update(.05,0,False,False);self.assertEqual(g.lives,lives)
        g.cheats=[]

    def test_boss_contact_is_lethal_and_invincibility_protects_it(self):
        g=self.g;g.invuln=0;g.hero=Hero(900,550);g.hero.grounded=True
        lives=g.lives;g.update(STEP,0,False,False)
        self.assertEqual(g.lives,lives-1);self.assertTrue(g.hero_death.active)
        validate(capture(g))
        self.setUp();g.invuln=0;g.cheats=['INVI'];g.hero=Hero(900,550);g.hero.grounded=True
        lives=g.lives;g.update(STEP,0,False,False);self.assertEqual(g.lives,lives)

    def test_summoned_crocodile_death_roundtrip(self):
        g=self.g;boss=g.sobek;boss.state='summon';boss.timer=1.8;boss.spawn_x=560.
        boss.update(STEP,g.hero,1);g.kill_hero(crocodile=boss.minion)
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data)
        self.assertTrue(g.hero_death.active);self.assertEqual(g.hero_death.kind,'crocodile')
        g.draw(1,present=False)

    def test_caption_catalog_covers_all_languages(self):
        from jumpingjack.localization import CODES,translate
        from jumpingjack.sobek_catalog import TEXTS,ROWS
        self.assertEqual(set(ROWS),set(CODES)-{'fr'})
        for language in ROWS:
            for text in TEXTS:self.assertNotEqual(translate(text,language),text)
