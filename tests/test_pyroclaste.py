import os
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
import copy,json,tempfile,unittest
from unittest.mock import patch
from pathlib import Path
from jumpingjack.main import Game,Hero,Platform,STEP
from jumpingjack.pyroclaste import Pyroclaste,FLAME_WARNING,SUMMON_WARNING,DEFEAT_DURATION
from jumpingjack.sobek import platforms
from jumpingjack.solar import SolarRay
from jumpingjack.savegame import capture,validate,restore
from support import finish_respawn

class TitanRules(unittest.TestCase):
    def test_dais_support_stops_at_visible_stone_on_both_sides(self):
        solids=Pyroclaste.arena_platforms(Platform);dais=solids[-1]
        left=dais.x-15;right=dais.x+dais.w+15
        for x,supported in ((680,False),(left-2,False),(left+2,True),(right-2,True),(right+2,False),(1210,False)):
            h=Hero(x,550);h.grounded=True
            for _ in range(10):h.update(STEP,0,False,False,solids,allow_glide=False)
            self.assertEqual(h.grounded,supported,(x,h.y))
            if supported:self.assertEqual(h.y,550)
            else:self.assertGreater(h.y,550)

    def test_corrected_dais_allows_jump_drop_and_foreground_passage(self):
        solids=Pyroclaste.arena_platforms(Platform);dais=solids[-1];x=dais.x+30
        h=Hero(x,550);h.grounded=True;minimum=h.y
        for tick in range(180):
            h.update(STEP,0,False,tick==0,solids,allow_glide=False);minimum=min(minimum,h.y)
        self.assertLess(minimum,400);self.assertEqual(h.y,550);self.assertTrue(h.grounded)
        h.update(STEP,0,False,True,solids,drop=True)
        self.assertIs(h.drop_support,dais)
        for _ in range(180):h.update(STEP,0,False,False,solids,allow_glide=False)
        self.assertEqual(h.y,650);self.assertTrue(h.grounded)
        for axis in (1,-1):
            for _ in range(220):
                h.update(STEP,axis,False,False,solids,allow_glide=False);self.assertEqual(h.y,650)
    def test_all_head_angles_and_both_lanes_use_real_guard_pixels(self):
        solids=platforms(Platform)
        for angle in range(-36,37,3):
            for guard in ('low','high'):
                for y,lane in ((525,'low'),(385,'high'),(245,None),(650,None)):
                    for down in (0,1):
                        boss=Pyroclaste();boss.state='idle';boss.head_pitch=angle;boss.guard=boss.guard_next=guard
                        hero=Hero(260,y);hero.grounded=True;hero.crouch=down;ray=SolarRay();ray.update(.16,hero,True)
                        for _ in range(5):boss.ray(ray,hero,solids)
                        self.assertEqual(boss.hp,14 if lane is not None and lane!=guard else 15,(angle,guard,y,down))

    def test_open_mouth_does_not_bypass_the_high_guard_at_any_aim(self):
        for angle in range(-36,37,3):
            for guard in ('low','high'):
                for y,lane in ((525,'low'),(385,'high')):
                    for down in (0,1):
                        b=Pyroclaste();b.state='volley';b.timer=.4;b.head_pitch=angle;b.guard=b.guard_next=guard
                        h=Hero(260,y);h.grounded=True;h.crouch=down;r=SolarRay();r.update(.16,h,True)
                        b.ray(r,h,platforms(Platform));self.assertEqual(b.hp,15 if guard==lane else 14,(angle,guard,y,down))

    def test_contact_never_reaches_left_platforms_or_full_foreground_floor(self):
        boss=Pyroclaste();boss.state='idle'
        for angle in (-36,0,36):
            boss.head_pitch=angle
            for gi in range(25):
                boss.guard='low';boss.guard_next='high';boss.guard_warning=.3-gi*.3/24 if gi else .3
                for y,width in ((245,240),(385,300),(525,360),(650,1230)):
                    for x in range(35,width,40):self.assertFalse(boss.hits(Hero(x,y)),(angle,gi,x,y))
        self.assertTrue(boss.hits(Hero(900,480)))

    def test_flame_head_tracks_front_then_locks_and_does_not_follow_behind(self):
        b=Pyroclaste();b.state='aim';b.guard_timer=6
        for _ in range(110):b.update(STEP,Hero(300,650),1)
        self.assertGreater(b.head_pitch,20)
        for _ in range(30):b.update(STEP,Hero(300,385),1)
        locked=b.head_pitch
        for _ in range(110):b.update(STEP,Hero(100,245),1)
        self.assertEqual(b.head_pitch,locked)
        self.assertEqual(b.state,'volley')
        start,end=b.flame_segment([]);self.assertEqual(start,b.projectile_origin());self.assertLess(end[0],start[0])
        b.state='idle'
        for _ in range(120):b.update_head(STEP,Hero(1100,245))
        self.assertAlmostEqual(b.head_pitch,0,delta=.1)

    def test_flame_clips_solids_and_dodge_uses_real_hero_physics_without_energy(self):
        b=Pyroclaste();b.state='volley';b.timer=1.;b.head_pitch=0
        wall=Platform(550,0,20,700,True);start,end=b.flame_segment([wall]);self.assertAlmostEqual(end[0],570)
        self.assertFalse(b.flame_hits(Hero(300,330),[wall]))
        # Lock on an elevated hero; dropping with the current controls clears the held aim.
        solids=platforms(Platform);b.state='aim';b.timer=0;b.guard_timer=6;h=Hero(200,385);h.grounded=True
        for _ in range(130):b.update(STEP,h,1)
        self.assertEqual(b.state,'aim');locked=b.head_pitch
        for tick in range(170):
            h.update(STEP,0,False,tick==0,solids,drop=tick==0,allow_glide=False)
            b.update(STEP,h,1)
            self.assertFalse(b.flame_hits(h,solids),(tick,h.y,b.state,b.timer))
        self.assertGreater(h.y,385);self.assertEqual(locked,b.head_pitch)

    def test_scorpions_cap_safe_spawn_and_keep_existing_actor(self):
        for cycle in (1,3,100):
            b=Pyroclaste();h=Hero(300,650)
            for _ in range(120*55):b.update(STEP,h,cycle);b.events.clear()
            self.assertEqual(sum(s is not None for s in b.scorpions),2)
            self.assertEqual(b.hp,15)
            for s in b.scorpions:self.assertEqual((s.left,s.right,s.y),(120.,1150.,650.))
        b=Pyroclaste();b.state='summon';b.spawn_x=1120;b.timer=SUMMON_WARNING;b.guard_timer=6
        b.update(STEP,Hero(1120,650),1);self.assertEqual(b.scorpions,[None,None])
        b.timer=SUMMON_WARNING;b.update(STEP,Hero(200,650),1);self.assertIsNotNone(b.scorpions[0]);self.assertGreater(b.scorpions[0].cooldown,1)

    def test_exact_model_save_contains_head_guard_summon_and_shots(self):
        b=Pyroclaste();b.state='volley';b.hp=9;b.head_pitch=18.;b.timer=.4
        b.scorpions[0]=b.create_scorpion(0)
        from jumpingjack.scorpion import LaserBolt
        b.scorpion_bolts=[LaserBolt(700,600,-660,0)]
        doc=json.loads(json.dumps(b.document()));self.assertEqual(Pyroclaste.from_document(doc).document(),doc)
        for key,value in (('hp',16),('head_pitch',100),('scorpions',[None]*3)):
            invalid=copy.deepcopy(doc);invalid[key]=value
            with self.assertRaises(ValueError):Pyroclaste.from_document(invalid)

    def test_fifteen_separate_rays_and_long_final_inferno(self):
        b=Pyroclaste();h=Hero(260,385);h.grounded=True;solids=platforms(Platform)
        for hp in range(14,-1,-1):
            b.state='idle';b.guard=b.guard_next='low';b.ray_active=False
            r=SolarRay();r.update(.16,h,True);self.assertEqual(b.ray(r,h,solids),'hit');self.assertEqual(b.hp,hp)
        self.assertEqual(b.state,'defeat');b.update(3.1,h,1);self.assertEqual(b.state,'defeat')
        b.update(DEFEAT_DURATION-3.,h,1);self.assertEqual(b.state,'done')

class TitanIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.private=tempfile.TemporaryDirectory(prefix='jj-pyro-tests-');p=Path(cls.private.name)
        cls.g=Game(True,settings_path=p/'settings',saves_path=p/'saves',highscores_path=p/'scores')
    @classmethod
    def tearDownClass(cls):cls.g.close();cls.private.cleanup()
    def setUp(self):
        self.g.hotseat=None;self.g.new_game();self.g.start_level(20);self.g.state='play';self.g.sound_on=False;self.g.enter_sobek();self.g.sobek.state='idle'

    def test_terrace_lighting_uses_game_clock_and_keeps_sky_clear(self):
        import pygame as pg
        g=self.g;art=g.pyroclaste_art
        self.assertTrue(all(image in art.images for image in art.lights.images))
        with patch.object(art.lights,'draw',wraps=art.lights.draw) as draw:
            g.previous_elapsed=1;g.elapsed=2;g.draw(.25,present=False)
            draw.assert_called_once_with(g.canvas.native,1.25)
        def sample(time):
            art.background(g.canvas,time)
            frame=g.canvas.native.capture()
            return [pg.image.tobytes(frame.subsurface(area),'RGB') for area in
                    ((164,190,240,94),(1510,560,60,55),(1030,690,240,78),
                     (330,796,40,52),(295,941,105,24),(600,50,510,260))]
        first,second=sample(0),sample(3)
        self.assertEqual(first,sample(0))
        for a,b in zip(first[:-1],second[:-1]):self.assertNotEqual(a,b)
        self.assertEqual(first[-1],second[-1])

    def test_save_resume_and_hp_persist_through_burning_death(self):
        g=self.g;g.sobek.hp=9;g.sobek.head_pitch=18;g.sobek.scorpions[0]=g.sobek.create_scorpion(0)
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data);self.assertEqual(capture(g),data)
        g.invuln=0;g.hero=Hero(900,480);g.update(STEP,0,False,False)
        self.assertEqual(g.hero_death.kind,'fire');self.assertEqual(g.sobek.hp,9)
        death=json.loads(json.dumps(capture(g)));validate(death);restore(g,death)
        finish_respawn(g);self.assertEqual(g.sobek.hp,9);self.assertEqual(g.sobek.scorpions,[None,None]);self.assertEqual(g.energy.value,60)

    def test_user_flame_sound_is_loaded_and_fires_once_at_the_mouth_emission(self):
        g=self.g;b=g.sobek;g.invuln=100
        self.assertIn('pyroclaste_flame',g.sounds)
        self.assertAlmostEqual(g.sounds['pyroclaste_flame'].get_length(),1.53,delta=.003)
        b.state='aim';b.timer=FLAME_WARNING-STEP;b.guard_timer=6
        with patch.object(g,'sound') as sound:
            for _ in range(90):g.update(STEP,0,False,False)
        calls=[call for call in sound.call_args_list if call.args[0]=='pyroclaste_flame']
        self.assertEqual(len(calls),1);self.assertEqual(calls[0].args[1],b.x)

    def test_dais_save_reference_stays_stable_with_corrected_physical_edges(self):
        from jumpingjack.savegame import platform_key
        g=self.g;p=g.sobek_platforms[-1]
        self.assertEqual(platform_key(p),dict(x=680,y=550,w=520,kind='sobek_dais_top'))
        self.assertGreater(p.x,740);self.assertLess(p.x+p.w,1190)
        g.hero=Hero(p.x+15,550);g.hero.grounded=True;g.update(STEP,0,False,True,drop=True)
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data)
        self.assertIs(g.hero.drop_support,g.sobek_platforms[-1]);self.assertEqual(capture(g),data)

    def test_exact_save_during_flame_and_scorpion_laser_death(self):
        from jumpingjack.scorpion import LaserBolt
        g=self.g;g.sobek.state='volley';g.sobek.head_pitch=27;g.sobek.timer=.2
        g.sobek.scorpions[0]=g.sobek.create_scorpion(0);g.sobek.scorpion_bolts=[LaserBolt(700,600,-660,0)]
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data);self.assertEqual(capture(g),data)
        g.kill_hero(laser=g.sobek.scorpion_bolts[0]);data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data)
        self.assertEqual(g.hero_death.kind,'laser')

    def test_defeat_precedes_bonus_and_return_to_level_one_next_cycle(self):
        g=self.g;before=g.score;g.sobek.hp=0;g.sobek.state='defeat';g.sobek.timer=0
        g.update(STEP,0,False,False);self.assertEqual(g.state,'play');self.assertEqual(g.score,before)
        g.sobek.timer=DEFEAT_DURATION;g.update(STEP,0,False,False);self.assertEqual(g.state,'win');score=g.score
        g.update(STEP,0,False,False);self.assertEqual(g.score,score)
        g.continue_or_restart();self.assertTrue(g.cycle_finale);g.continue_or_restart()
        self.assertEqual(g.level_id,1);self.assertEqual(g.cycle,2);self.assertEqual(g.score,score)

    def test_real_level_twenty_exit_shows_results_then_enters_boss_without_duplicate_bonus(self):
        from jumpingjack.hollywood_levels import LEVELS
        g=self.g;g.start_level(20);g.state='play';g.invuln=100;before=g.score
        g.hero=Hero(LEVELS[20].LENGTH-100,420);g.hero.grounded=True
        g.update(STEP,0,False,False)
        self.assertIsNone(g.sobek);self.assertEqual(g.state,'win');self.assertEqual(g.score,before+20300)
        g.continue_or_restart()
        self.assertIsInstance(g.sobek,Pyroclaste);self.assertEqual(g.state,'play');self.assertEqual(g.score,before+20300)

    def test_zero_energy_renewable_group_pays_one_ray(self):
        g=self.g;g.energy.reset(0);b=g.sobek
        for _i,x,y in list(b.shard_spawns()):b.collect(Hero(x,y+28),g.energy)
        self.assertEqual(g.energy.value,30);self.assertTrue(g.energy.spend_ray());self.assertEqual(g.energy.value,0)
        b.update(2.,g.hero,1);self.assertEqual(sum(b.shards[i]==0 for i,x,y in b.shard_spawns()),3)

    def test_hotseat_separates_titan_hp_and_restart_resets_only_current_attempt(self):
        g=self.g;g.new_game(2);g.start_level(20);g.state='play';g.enter_sobek();g.sobek.hp=8
        g.hotseat.next_turn(g);self.assertIsNone(g.sobek)
        g.start_level(20);g.enter_sobek();g.sobek.hp=13
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data)
        g.hotseat.next_turn(g);self.assertEqual(g.sobek.hp,8)
        g.hotseat.next_turn(g);self.assertEqual(g.sobek.hp,13)
        g.start_level(20);self.assertIsNone(g.sobek);g.enter_sobek();self.assertEqual(g.sobek.hp,15)

    def test_flame_kills_by_burning_and_invi_blocks_it(self):
        g=self.g;g.invuln=0;g.sobek.state='volley';g.sobek.timer=1.;g.sobek.head_pitch=30
        start,end=g.sobek.flame_segment([]);x=500;y=start[1]+(x-start[0])*(end[1]-start[1])/(end[0]-start[0])
        g.hero=Hero(x,y+30);g.hero.px=g.hero.x;g.hero.py=g.hero.y
        g.update(STEP,0,False,False);self.assertEqual(g.hero_death.kind,'fire')
        g.hero_death.active=False;g.resurrection.active=False;g.state='play';g.cheats=['INVI'];g.invuln=0;g.sobek.state='volley';g.sobek.timer=1.
        g.hero=Hero(x,y+30);lives=g.lives;g.update(STEP,0,False,False);self.assertEqual(g.lives,lives)

    def test_summoned_scorpion_keeps_electrical_contact_death_and_save_source(self):
        g=self.g;g.sobek.spawn_x=400;enemy=g.sobek.create_scorpion(1);g.sobek.scorpions[1]=enemy
        g.hero=Hero(400,650);g.hero.grounded=True;g.invuln=0;g.update(STEP,0,False,False)
        self.assertEqual(g.hero_death.kind,'scorpion');self.assertEqual(g.hero_death.index,1)
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data);finish_respawn(g)
        self.assertEqual(g.sobek.hp,15)

if __name__=='__main__':unittest.main()
