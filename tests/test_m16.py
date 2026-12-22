import os
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
import copy,json,math,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from jumpingjack.main import Game,Hero,Platform,STEP
from jumpingjack.sobek import platforms
from jumpingjack.m16 import M16,MAX_GYROS,BODY_SOURCE,SUMMON_WARNING,LASER_WARNING,LASER_DURATION,SPAWN_GRACE,LASER_CUE_LEAD,LASER_INTERVAL,LASER_SPEED,LASER_PULSE
from jumpingjack.solar import SolarRay
from jumpingjack.savegame import capture,validate,restore
from support import finish_respawn

class ColossusRules(unittest.TestCase):
    def test_sparks_begin_once_per_eye_when_the_front_reaches_solid_geometry(self):
        solids=platforms(Platform)
        for target in ((0,320),(450,700),(180,623)):
            boss=M16();boss.state='volley';boss.target=list(target);born=[]
            for tick in range(math.ceil(LASER_DURATION/STEP)):
                boss.timer=(tick+1)*STEP;boss.update_laser_sparks(STEP,solids)
                born.extend(s.copy() for s in boss._laser_sparks if s[3]==0)
            self.assertEqual(len(born),2,target)
            expected=[end for start,end,normal in boss.laser_paths(solids)]
            for spark,end in zip(born,expected):
                self.assertAlmostEqual(spark[0],end[0]);self.assertAlmostEqual(spark[1],end[1])
        boss=M16();boss.state='volley';boss.timer=1.5;boss.update_laser_sparks(STEP,[])
        self.assertEqual(boss._laser_sparks,[])

    def test_hero_sparks_are_local_rate_limited_and_not_added_to_save_schema(self):
        boss=M16();boss.state='volley';boss.timer=1.05;boss.target=[300.,623.]
        hero=Hero(300,650);hit=boss.laser_impact(hero,[]);self.assertIsNotNone(hit)
        document=boss.document();boss.hero_laser_spark(hit);boss.hero_laser_spark(hit)
        self.assertEqual(len(boss._laser_sparks),1)
        self.assertLess(abs(boss._laser_sparks[0][0]-hero.x),40)
        self.assertEqual(boss.document(),document)
        boss.update_death_effects(.1,[]);self.assertGreater(boss._laser_sparks[0][3],0)
        for _ in range(60):boss.update_death_effects(STEP,[])
        self.assertEqual(boss._laser_sparks,[])
    def test_armour_arcs_only_at_four_hp_or_less_and_accelerate_as_hp_falls(self):
        boss=M16();boss.state='idle';counts=[]
        for hp in (12,5):
            boss.hp=hp;boss.clock=0;self.assertIsNone(boss.damage_arc_frame())
        for hp in (4,3,2,1):
            boss.hp=hp;starts=0;was_on=False
            for tick in range(120*8):
                boss.clock=tick/120;frame=boss.damage_arc_frame();on=frame is not None
                if on:self.assertIn(frame,range(8))
                if on and not was_on:starts+=1
                was_on=on
            counts.append(starts)
        self.assertTrue(all(a<b for a,b in zip(counts,counts[1:])),counts)
        boss.hp=0;boss.state='defeat';self.assertIsNone(boss.damage_arc_frame())
        boss=M16();boss.hp=2;boss.clock=.7
        self.assertEqual(M16.from_document(boss.document()).damage_arc_frame(),boss.damage_arc_frame())
    def test_electrical_cue_occurs_once_shortly_before_each_laser(self):
        boss=M16();boss.state='aim';boss.guard_timer=6;hero=Hero(300,650);cue=None;shot=None
        for tick in range(240):
            boss.update(STEP,hero,1)
            for event in boss.events:
                if event=='laser_charge':self.assertIsNone(cue);cue=(tick+1)*STEP
                if event=='laser':shot=(tick+1)*STEP
            boss.events.clear()
            if shot is not None:break
        self.assertIsNotNone(cue);self.assertIsNotNone(shot)
        self.assertAlmostEqual(shot-cue,LASER_CUE_LEAD,delta=2*STEP)
        restored=M16.from_document(boss.document());restored.events.clear()
        restored.update(STEP,hero,1);self.assertNotIn('laser_charge',restored.events)
        for phase in (1,2):
            boss=M16();boss.state='volley';boss.phase=phase;boss.timer=LASER_DURATION;boss.guard_timer=6
            boss.update(STEP,hero,1);self.assertEqual(boss.laser_wait,LASER_INTERVAL[phase-1])
    def test_body_contact_never_reaches_any_left_platform_or_foreground_floor(self):
        boss=M16();boss.state='idle'
        for step in range(37):
            boss.guard='low';boss.guard_next='high';boss.guard_warning=.3-step/36*.3 if step else .3
            for y,width in ((245,240),(385,300),(525,360),(650,1200)):
                for x in range(35,width,19):
                    hero=Hero(x,y);hero.grounded=True
                    self.assertFalse(boss.hits(hero),(step,x,y))

    def test_contact_discharge_origin_stays_next_to_the_hero(self):
        boss=M16()
        for x,y in ((800,550),(1000,550),(300,385)):
            hero=Hero(x,y);source=boss.electric_source(hero)
            self.assertLessEqual(abs(source.x-hero.x),12)
            self.assertLessEqual(abs(source.y-(hero.y-27)),4)
    def test_random_guards_parry_both_standing_and_crouching_beams(self):
        for guard in ('low','high'):
            for y,lane in ((525,'low'),(385,'high'),(245,None),(650,None)):
                for down in (0,1):
                    with self.subTest(guard=guard,y=y,down=down):
                        boss=M16();boss.state='idle';boss.guard=boss.guard_next=guard
                        hero=Hero(260,y);hero.grounded=True;hero.crouch=down;ray=SolarRay();ray.update(.16,hero,True)
                        for _ in range(5):boss.ray(ray,hero,platforms(Platform))
                        self.assertEqual(boss.hp,11 if lane is not None and lane!=guard else 12)

    def test_synthesis_caps_at_eight_without_bolts_at_all_cycles(self):
        for cycle in (1,2,100):
            boss=M16();hero=Hero(300,650)
            for _ in range(120*140):boss.update(STEP,hero,cycle);boss.events.clear()
            self.assertEqual(sum(g is not None for g in boss.gyros),MAX_GYROS)
            self.assertEqual(boss.bolts,[])
            self.assertEqual([g.index for g in boss.gyros],list(range(MAX_GYROS)))

    def test_spawning_waits_for_clearance_and_the_drone_has_grace(self):
        boss=M16();boss.state='summon';boss.timer=SUMMON_WARNING;boss.guard_timer=6
        x,y=boss.summon_position;boss.update(STEP,Hero(x,y+27),1)
        self.assertTrue(all(g is None for g in boss.gyros))
        boss.timer=SUMMON_WARNING;boss.update(STEP,Hero(200,650),1)
        gyro=boss.gyros[0];origin=(gyro.x,gyro.y)
        for _ in range(60):boss.update_gyros(STEP,Hero(200,650),platforms(Platform),True)
        self.assertEqual((gyro.x,gyro.y),origin);self.assertLess(gyro.clock,SPAWN_GRACE)

    def test_eyes_track_then_lock_and_emit_two_clipped_segments(self):
        boss=M16();boss.state='aim';boss.guard_timer=6;hero=Hero(300,650)
        boss.timer=.3;boss.update(STEP,hero,1);target=boss.target.copy()
        boss.timer=LASER_WARNING-.2;hero.x=400;boss.update(STEP,hero,1)
        self.assertEqual(boss.target,target)
        self.assertEqual(boss.laser_segments(platforms(Platform)),[])
        boss.timer=LASER_WARNING;boss.update(STEP,hero,1)
        self.assertEqual(boss.state,'volley');self.assertEqual(boss.laser_segments([]),[])
        boss.timer=.1;segments=boss.laser_segments(platforms(Platform))
        self.assertEqual(len(segments),2);self.assertEqual([s for s,e in segments],boss.eye_origins())
        self.assertTrue(all(16<=e[0]<=1264 and e[1]<=650 for s,e in segments))
        wall=Platform(600,0,20,700,True)
        boss.timer=.55
        self.assertTrue(all(abs(e[0]-620)<1e-5 for s,e in boss.laser_segments([wall])))
        boss.timer=LASER_DURATION;boss.update(STEP,hero,1);self.assertEqual(boss.laser_segments([]),[])

    def test_committed_laser_can_be_dodged_and_cover_stops_damage(self):
        boss=M16();boss.state='volley';boss.timer=1.05;boss.target=[300.,623.]
        hero=Hero(300,650);self.assertTrue(boss.laser_hits(hero,[]))
        hero=Hero(100,650);self.assertFalse(boss.laser_hits(hero,[]))
        self.assertFalse(boss.laser_hits(Hero(300,650),[Platform(600,0,20,700,True)]))
        boss.target=[180.,623.]
        boss.timer=1.24
        self.assertTrue(boss.laser_hits(Hero(180,650),[]))
        self.assertFalse(boss.laser_hits(Hero(180,650),platforms(Platform)))

    def test_real_physics_can_evade_after_lock_at_all_four_resource_heights(self):
        solids=platforms(Platform)
        for x,y in ((200,650),(220,525),(180,385),(140,245)):
            with self.subTest(y=y):
                boss=M16();boss.state='aim';boss.timer=.9;boss.guard_timer=6
                hero=Hero(x,y);hero.grounded=True;boss.target=[x,y-27]
                observed=False
                for tick in range(480):
                    hero.update(STEP,1 if y==650 else 0,False,y!=650 and tick==0,solids,drop=y!=650 and tick==0,allow_glide=False)
                    boss.update(STEP,hero,1)
                    if boss.state=='volley':observed=True;self.assertFalse(boss.laser_hits(hero,solids))
                    elif observed:break
                self.assertTrue(observed)

    def test_slow_pulse_can_be_ducked_or_jumped_with_real_hero_physics(self):
        solids=platforms(Platform)
        for mode,sites in (('crouch',((300,650),(220,525),(180,385),(140,245))),
                           ('jump',((430,650),(355,525),(300,385),(180,245)))):
            for x,y in sites:
                with self.subTest(mode=mode,y=y):
                    boss=M16();boss.state='volley';boss.guard_timer=6
                    hero=Hero(x,y);hero.grounded=True;boss.target=boss.aim_point(hero)
                    # The locked shot would hit a standing, stationary hero.
                    still=Hero(x,y);arrival=math.dist(boss.eye_origins()[0],boss.target)/LASER_SPEED
                    hit_still=False;seen=False
                    for tick in range(math.ceil(LASER_DURATION/STEP)):
                        t=tick*STEP;jump=mode=='jump' and t<arrival-.25<=t+STEP
                        hero.update(STEP,0,False,jump,solids,down=mode=='crouch',allow_glide=False)
                        boss.update(STEP,hero,1)
                        seen=seen or bool(boss.laser_segments(solids))
                        hit_still=hit_still or boss.laser_hits(still,solids)
                        self.assertFalse(boss.laser_hits(hero,solids))
                    self.assertTrue(seen);self.assertTrue(hit_still)

    def test_laser_front_advances_at_the_configured_speed_and_tail_follows(self):
        boss=M16();boss.state='volley';boss.target=[300.,600.]
        for t in (.1,.4,.7):
            boss.timer=t;segments=boss.laser_segments([])
            self.assertEqual(len(segments),2)
            for origin,(start,end) in zip(boss.eye_origins(),segments):
                self.assertAlmostEqual(math.dist(origin,end),LASER_SPEED*t)
                self.assertAlmostEqual(math.dist(origin,start),LASER_SPEED*max(0.,t-LASER_PULSE))

    def test_eight_drones_route_around_platforms_without_changing_normal_speed(self):
        from jumpingjack.gyrosphere import SPEED
        boss=M16();boss.gyros=[boss.create_gyro(i) for i in range(MAX_GYROS)]
        for gyro in boss.gyros:gyro.clock=2
        solids=platforms(Platform);hero=Hero(140,245)
        for _ in range(1200):
            boss.update_gyros(STEP,hero,solids,True)
            for gyro in boss.gyros:
                self.assertLessEqual(math.hypot(gyro.vx,gyro.vy),SPEED+.01)
                self.assertFalse(any(p.rect.collidepoint(gyro.x,gyro.y) for p in solids))
        self.assertTrue(all(math.hypot(g.x-140,g.y-218)<12 for g in boss.gyros))

    def test_crouching_on_a_support_does_not_stop_drone_pursuit(self):
        for y in (650,525,385,245):
            with self.subTest(y=y):
                boss=M16();gyro=boss.create_gyro(0);gyro.clock=2;boss.gyros[0]=gyro
                hero=Hero(140,y);hero.grounded=True;hero.crouch=1
                for _ in range(1200):boss.update_gyros(STEP,hero,platforms(Platform),True)
                self.assertTrue(gyro.hits(hero))

    def test_one_ray_can_destroy_multiple_drones_without_score_farming(self):
        boss=M16();boss.state='idle';hero=Hero(260,385);hero.grounded=True
        for i in range(3):
            gyro=boss.create_gyro(i);gyro.x=gyro.px=400+i*70;gyro.y=gyro.py=337;boss.gyros[i]=gyro
        ray=SolarRay();ray.update(.16,hero,True);boss.ray(ray,hero,platforms(Platform))
        self.assertTrue(all(not g.alive for g in boss.gyros[:3]))
        self.assertEqual(boss.events.count('gyro_burn'),3)

    def test_exact_document_roundtrip_during_laser_and_with_eight_drones(self):
        boss=M16();boss.state='volley';boss.timer=.1;boss.target=[240.,490.]
        boss.gyros=[boss.create_gyro(i) for i in range(MAX_GYROS)]
        boss.gyros[2].destroy();doc=json.loads(json.dumps(boss.document()));other=M16.from_document(doc)
        self.assertEqual(other.document(),doc)
        self.assertEqual(other.laser_segments(platforms(Platform)),boss.laser_segments(platforms(Platform)))
        bad=copy.deepcopy(doc);bad['gyros'].append(None)
        with self.assertRaises(ValueError):M16.from_document(bad)
        bad=copy.deepcopy(doc);bad['gyros'][0]['vx']=1000
        with self.assertRaises(ValueError):M16.from_document(bad)

class ColossusGame(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='jj-m16-tests-');p=Path(cls.temp.name)
        cls.g=Game(True,settings_path=p/'settings',saves_path=p/'saves',highscores_path=p/'scores')
    @classmethod
    def tearDownClass(cls):cls.g.close();cls.temp.cleanup()
    def setUp(self):
        g=self.g;g.hotseat=None;g.new_game();g.start_level(16);g.state='play';g.enter_sobek();g.sobek.state='idle';g.sound_on=False

    def test_contact_electrocutes_and_save_resumes_without_world_actor(self):
        g=self.g;g.sobek.hp=5;g.sobek.phase=2;g.invuln=0;g.hero=Hero(900,550);g.hero.grounded=True
        g.update(STEP,0,False,False)
        self.assertTrue(g.hero_death.electrical);self.assertEqual(g.hero_death.index,BODY_SOURCE)
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data);finish_respawn(g)
        self.assertEqual((g.sobek.hp,g.sobek.phase,g.energy.value),(5,2,60))
        self.assertTrue(all(g is None for g in g.sobek.gyros))

    def test_drone_electrocutes_but_eye_beam_uses_a_local_laser_death(self):
        g=self.g;g.invuln=0;boss=g.sobek;boss.gyros[7]=boss.create_gyro(7);gyro=boss.gyros[7]
        gyro.x=gyro.px=g.hero.x;gyro.y=gyro.py=g.hero.y-27;gyro.clock=2
        with patch.object(g,'sound') as sound:g.update(STEP,0,False,False)
        self.assertTrue(g.hero_death.electrical);self.assertEqual(g.hero_death.index,7)
        self.assertIn('electric_death',[call.args[0] for call in sound.call_args_list])
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data);finish_respawn(g)
        boss=g.sobek;g.invuln=0;boss.state='volley';boss.timer=1.05;boss.guard_timer=6;boss.target=[g.hero.x,g.hero.y-27]
        g.update(STEP,0,False,False)
        self.assertEqual(g.hero_death.kind,'laser');self.assertFalse(g.hero_death.electrical)
        self.assertTrue(boss._laser_sparks)
        self.assertLess(abs(g.hero_death.x-g.hero_death.hero_x),40)
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data)
        for _ in range(math.ceil(LASER_DURATION/STEP)+1):g.update(STEP,0,False,False)
        self.assertNotEqual(g.sobek.state,'volley')

    def test_distant_heroes_survive_without_an_actual_beam_or_drone_contact(self):
        g=self.g
        for y in (650,525,385,245):
            for state in ('idle','summon','aim'):
                g.new_game();g.start_level(16);g.enter_sobek();g.state='play';g.invuln=0
                g.sobek.state=state;g.sobek.timer=0;g.sobek.guard_timer=6
                g.hero=Hero(180,y);g.hero.grounded=True
                g.update(STEP,0,False,False)
                self.assertFalse(g.hero_death.active,(state,y))

    def test_invi_protects_from_body_drones_and_beams(self):
        g=self.g;g.cheats=['INVI'];g.invuln=0;g.hero=Hero(900,550);g.hero.grounded=True
        g.update(STEP,0,False,False);self.assertFalse(g.hero_death.active)
        g.hero=Hero(300,650);g.hero.grounded=True;g.sobek.state='volley';g.sobek.timer=1.05;g.sobek.target=[300.,623.]
        g.update(STEP,0,False,False);self.assertFalse(g.hero_death.active)

    def test_warning_crackle_is_preloaded_and_spatialized_once_before_the_shot(self):
        g=self.g;boss=g.sobek;boss.state='aim';boss.guard_timer=6
        boss.timer=LASER_WARNING-LASER_CUE_LEAD-STEP/2
        self.assertIn('m16_laser_charge',g.sounds)
        self.assertAlmostEqual(g.sounds['m16_laser_charge'].get_length(),.28,places=3)
        with patch.object(g,'sound') as sound:
            g.update(STEP,0,False,False);g.update(STEP,0,False,False)
            cues=[call for call in sound.call_args_list if call.args[0]=='m16_laser_charge']
        self.assertEqual(len(cues),1);self.assertEqual(cues[0].args[1],boss.x)

    def test_dedicated_explosion_and_small_impact_sounds_are_preloaded(self):
        g=self.g
        self.assertAlmostEqual(g.sounds['m16_explosion'].get_length(),2.,places=3)
        self.assertAlmostEqual(g.sounds['m16_laser_impact'].get_length(),.40,places=3)
        boss=g.sobek;boss.add_laser_spark(376,530,(1,0));boss.add_laser_spark(376,537,(1,0))
        with patch.object(g,'sound') as sound:
            g.play_m16_spark_sounds();g.play_m16_spark_sounds()
            sound.assert_called_once_with('m16_laser_impact',376)

    def test_fatal_laser_impact_still_plays_the_small_electric_crackle(self):
        g=self.g;g.invuln=0;g.sobek.state='volley';g.sobek.timer=1.05;g.sobek.guard_timer=6
        g.sobek.target=[300.,623.]
        with patch.object(g,'sound') as sound:g.update(STEP,0,False,False)
        self.assertEqual(g.hero_death.kind,'laser')
        impacts=[call for call in sound.call_args_list if call.args[0]=='m16_laser_impact']
        self.assertEqual(len(impacts),1)
        self.assertLess(abs(impacts[0].args[1]-g.hero_death.hero_x),40)

    def test_saved_m16_hotseat_is_independent_of_lohengrin(self):
        g=self.g;g.new_game(2);g.start_level(16);g.enter_sobek();g.sobek.hp=7
        g.sobek.gyros=[g.sobek.create_gyro(i) for i in range(MAX_GYROS)];first=g.sobek.document()
        g.hotseat.next_turn(g);g.start_level(12);g.enter_sobek();g.sobek.hp=3
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data);g.hotseat.next_turn(g)
        self.assertEqual(g.sobek.document(),first);g.hotseat.next_turn(g)
        self.assertEqual((g.sobek.save_key,g.sobek.hp),('lohengrin',3))

    def test_death_and_game_over_do_not_recharge_the_boss(self):
        g=self.g;g.sobek.hp=4;g.lives=1;g.kill_hero(gyrosphere=g.sobek.electric_source(g.hero))
        for _ in range(500):g.update(STEP,0,False,False)
        self.assertEqual((g.state,g.lives,g.sobek.hp),('game_over',0,4))

    def test_defeat_rewards_once_and_travels_to_hollywood(self):
        g=self.g;g.sobek.hp=0;g.sobek.state='done';g.update(STEP,0,False,False)
        self.assertEqual(g.state,'win');score=g.score;g.complete_level();self.assertEqual(g.score,score)
        g.continue_or_restart();self.assertEqual(g.state,'travel');g.finish_world_journey();self.assertEqual(g.level_id,17)

    def test_last_hit_plays_dedicated_explosion_once_and_ends_with_no_corpse(self):
        g=self.g;boss=g.sobek;boss.hp=1;boss.phase=2;boss.guard=boss.guard_next='low';boss.guard_timer=6
        g.hero=Hero(260,385);g.hero.grounded=True;g.solar.elapsed=.16;g.solar.powered=True
        with patch.object(g,'sound') as sound:
            g.update(STEP,0,False,False);g.update(STEP,0,False,False)
            self.assertEqual(sum(call.args[0]=='m16_explosion' for call in sound.call_args_list),1)
            self.assertNotIn('sobek_defeat',[call.args[0] for call in sound.call_args_list])
        self.assertEqual((boss.hp,boss.state),(0,'defeat'))
        document=json.loads(json.dumps(capture(g)));validate(document);restore(g,document)
        self.assertEqual(g.sobek.state,'defeat')
        from unittest.mock import Mock
        for state,timer in (('defeat',2.8),('done',0)):
            g.sobek.state=state;g.sobek.timer=timer;canvas=Mock();g.m16_art.draw(canvas,g.sobek,1)
            canvas.native.blit.assert_not_called()

    def test_terrace_lights_follow_game_time_and_leave_sky_unchanged(self):
        import pygame as pg
        g=self.g;art=g.m16_art
        self.assertTrue(all(image in art.images for image in art.lights.images))
        with patch.object(art.lights,'draw',wraps=art.lights.draw) as draw:
            g.previous_elapsed=1;g.elapsed=2;g.draw(.25,present=False)
            draw.assert_called_once_with(g.canvas.native,1.25)
        def sample(time):
            art.background(g.canvas,time)
            frame=g.canvas.native.capture()
            return [pg.image.tobytes(frame.subsurface(area),'RGB') for area in
                    ((680,490,35,35),(210,700,400,110),(160,850,33,50),(125,938,100,30),(250,80,900,300))]
        first,second=sample(0),sample(.5)
        self.assertEqual(first,sample(0))
        for a,b in zip(first[:-1],second[:-1]):self.assertNotEqual(a,b)
        self.assertEqual(first[-1],second[-1])

    def test_normal_draw_uses_prepared_images_for_both_guard_and_synthesis(self):
        g=self.g
        for state in ('idle','summon','aim','volley','defeat'):
            g.sobek.state=state;g.sobek.timer=.2
            with patch('pygame.image.load',side_effect=AssertionError('runtime load')),patch('pygame.transform.rotate',side_effect=AssertionError('runtime rotate')):
                g.draw(1,present=False)

    def test_gpu_lasers_draw_exactly_one_continuous_strip_per_eye_at_every_angle(self):
        from unittest.mock import Mock
        art=self.g.m16_art;boss=self.g.sobek;boss.state='volley'
        boss.timer=.1
        for target in ((100,100),(180,218),(180,358),(220,498),(300,623),(1200,650)):
            boss.target=list(target);canvas=Mock();canvas.native.gpu=True
            canvas.native.draw_calls=0;canvas.point=lambda p:(round(p[0]*1.5),round(p[1]*1.5))
            art.lasers(canvas,boss,self.g.collision_platforms())
            self.assertEqual(canvas.native.texture.return_value.draw.call_count,2)
            self.assertEqual(canvas.native.draw_calls,2)
            canvas.native.renderer.draw_line.assert_not_called()
