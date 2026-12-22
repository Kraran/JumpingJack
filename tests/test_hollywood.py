import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import json
import tempfile
import unittest
import pygame as pg
from pathlib import Path
from unittest.mock import patch,Mock
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.hollywood_levels import LEVELS,HUD_LABELS,completed
from jumpingjack.hollywood_catalog import VICTORIES,WORLD,ENDING
from jumpingjack.balance import PROFILES,RESERVED_WORLD_ENDS
from jumpingjack.campaign import LAST_LEVEL,TOWERS,PLAYABLE_LEVELS
from jumpingjack.cheat_codes import LEVELS as CODES
from jumpingjack.localization import CODES as LANGUAGES,translate
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.hollywood_art import supported_sprite


class HollywoodConfigTests(unittest.TestCase):
    def test_gyrosphere_counts_and_spawn_clearance(self):
        from jumpingjack.main import Platform
        from jumpingjack.gyrosphere import Gyrosphere
        for level,count in ((17,1),(18,2),(19,7),(20,6)):
            config=LEVELS[level]
            platforms,_=config.build(Platform)
            self.assertEqual(len(config.GYROSPHERES),count)
            for index,(x,_y) in enumerate(config.GYROSPHERES):
                with self.subTest(level=level,index=index):
                    sphere=Gyrosphere(index,config.GYROSPHERES)
                    self.assertFalse(any(sphere.rect.inflate(8,8).colliderect(p.rect) for p in platforms))
                    self.assertGreater(abs(x-config.START[0]),500)
                    self.assertTrue(all(abs(x-cx)>250 for cx,_ in config.CHECKPOINTS))
                    if level==20:self.assertLess(x,config.LENGTH-1000)

    def test_campaign_bounds_profiles_and_codes(self):
        self.assertEqual(LAST_LEVEL,20);self.assertNotIn(20,TOWERS)
        self.assertEqual(PROFILES[20],RESERVED_WORLD_ENDS[20])
        for i in range(16,20):
            self.assertLess(PROFILES[i].beetle_speed,PROFILES[i+1].beetle_speed)
            self.assertGreater(PROFILES[i].scorpion_reload,PROFILES[i+1].scorpion_reload)
            self.assertGreater(PROFILES[i].hoplite_alert,PROFILES[i+1].hoplite_alert)
        for i in LEVELS:
            self.assertEqual(CODES[f'LV{i:02}'],i);self.assertEqual(CODES[f'IN{i:02}'],i)
        self.assertNotIn('IN21',CODES)

    def test_translations_include_finale_and_every_level(self):
        for language in LANGUAGES:
            for text in (*HUD_LABELS.values(),*VICTORIES,WORLD,ENDING):
                if language!='fr':self.assertNotEqual(translate(text,language),text,(language,text))

    def test_final_arrival_requires_grounded_lookout(self):
        hero=Hero(14300,420)
        self.assertFalse(completed(hero));hero.grounded=True;self.assertTrue(completed(hero))
        hero.y=421;self.assertFalse(completed(hero))
        hero.y=420;hero.x=13000;self.assertFalse(completed(hero))


class HollywoodIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary=tempfile.TemporaryDirectory(prefix='jumpingjack-hollywood-tests-')
        root=Path(cls.temporary.name)
        cls.g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
    @classmethod
    def tearDownClass(cls):cls.g.close();cls.temporary.cleanup()
    def setUp(self):self.g.new_game()

    def test_boulevard_lights_move_with_facades_and_foreground(self):
        art=self.g.hollywood_art;canvas=self.g.canvas
        self.assertTrue(all(image in art.images for image in art.boulevard_lights.images))
        def sample(camera,time,area):
            canvas.native.begin()
            # Isolate the faded lights from the hills visible through the facades.
            with patch.object(canvas.native,'blit'):
                art.background(canvas,camera,17,0,time)
            return pg.image.tobytes(canvas.native.capture().subsurface(area),'RGB')
        # A 50-unit camera movement shifts buildings by 36 pixels and props by 75.
        for camera,area,shift in ((1400,(840,490,250,15),36),(4000,(108,630,24,36),36),
                                  (8000,(300,570,260,15),36),(12000,(1610,742,18,35),36),
                                  (0,(212,800,24,30),75),(11400,(866,651,22,32),75)):
            with self.subTest(camera=camera):
                initial=sample(camera,0,area)
                self.assertNotEqual(initial,sample(camera,1.65,area))
                self.assertEqual(initial,sample(camera+50,0,pg.Rect(area).move(-shift,0)))

    def test_backlot_lights_follow_the_sets_and_near_stage_door(self):
        art=self.g.hollywood_art;canvas=self.g.canvas
        self.assertTrue(all(image in art.images for image in art.backlot_lights.images))
        def sample(camera,time,area):
            canvas.native.begin()
            with patch.object(canvas.native,'blit'):
                art.background(canvas,camera,18,0,time)
            return pg.image.tobytes(canvas.native.capture().subsurface(area),'RGB')
        # Saloon, western window, projector beam, balcony, arch, workshop and exit.
        for camera,x,y,shift in ((0,446,598,36),(2000,595,666,36),(4400,714,413,36),
                                 (6000,511,648,36),(8000,1170,486,36),
                                 (11700,1531,350,36),(13050,923,510,75)):
            with self.subTest(camera=camera):
                area=pg.Rect(x-15,y-15,30,30)
                initial=sample(camera,0,area)
                self.assertNotEqual(initial,sample(camera,1.3,area))
                self.assertEqual(initial,sample(camera+50,0,area.move(-shift,0)))

    def test_soundstage_lights_follow_wall_and_sets_at_different_speeds(self):
        art=self.g.hollywood_art;canvas=self.g.canvas
        def sample(camera,time,area):
            canvas.native.begin()
            with patch.object(canvas.native,'blit'):
                art.background(canvas,camera,19,0,time)
            return pg.image.tobytes(canvas.native.capture().subsurface(area),'RGB')
        # Wall lamp, palace lantern, star, console, projector and miniature street.
        for camera,x,y,shift in ((3300,804,286,18),(0,554,456,36),(3300,553,597,36),
                                 (3300,725,727,36),(5600,1000,364,36),(8500,277,666,36)):
            with self.subTest(camera=camera):
                area=pg.Rect(x-10,y-10,20,20)
                initial=sample(camera,0,area)
                self.assertNotEqual(initial,sample(camera,1.3,area))
                self.assertEqual(initial,sample(camera+50,0,area.move(-shift,0)))
        # Clear sky inside the open door, above the projector beam.
        opening=pg.Rect(270,350,240,40)
        self.assertEqual(sample(5600,0,opening),sample(5600,1.3,opening))

    def test_cockpit_needles_and_radar_follow_the_ship_and_game_clock(self):
        from jumpingjack.cockpit_instruments import GAUGES
        art=self.g.hollywood_art;canvas=self.g.canvas
        cockpit=art.backlot_lights.cockpit
        self.assertTrue(all(image in art.images for image in cockpit.images))
        blit=canvas.native.blit
        def instruments_only(image,*args):
            if image in cockpit.images:blit(image,*args)
        def panel(camera,time):
            canvas.native.begin()
            with patch.object(canvas.native,'blit',side_effect=instruments_only),patch.object(canvas.native,'blit_faded'),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError):
                art.background(canvas,camera,19,0,time)
            left=cockpit.x-art.layers[19][-1].offset(camera)
            return canvas.native.capture().subsurface((left,cockpit.y,1680,537))
        def pixels(frame,area):return pg.image.tobytes(frame.subsurface(area),'RGB')
        a=panel(3300,0);b=panel(3300,.8)
        radar=(808,331,62,48)
        self.assertNotEqual(pixels(a,radar),pixels(b,radar))
        self.assertEqual(pixels(a,radar),pixels(panel(3300,3.2),radar))
        moved=panel(3350,0)
        for area in [radar]+[(x-9,y-9,18,18) for x,y,*_ in GAUGES]:
            self.assertEqual(pixels(a,area),pixels(moved,area))
            self.assertNotEqual(pixels(a,area),pixels(b,area))

    def test_hillside_lights_follow_their_own_planes(self):
        art=self.g.hollywood_art;canvas=self.g.canvas
        lights=art.hillside_lights
        self.assertTrue(all(image in art.images for image in lights.images))
        self.assertEqual(len(pg.mask.from_surface(lights.letters).connected_components(1500)),9)
        def sample(camera,time,area):
            canvas.native.begin()
            with patch.object(canvas.native,'blit'):
                art.background(canvas,camera,20,0,time)
            return pg.image.tobytes(canvas.native.capture().subsurface(area),'RGB')
        # A camera step of 50 shifts the foreground, sign and panorama by 75, 18 and 6.
        for camera,area,shift in ((0,(555,450,34,32),75),(1950,(665,633,32,36),75),
                                  (13000,(265,270,35,90),18),(0,(1050,825,500,165),6)):
            with self.subTest(camera=camera):
                initial=sample(camera,2,area)
                self.assertNotEqual(initial,sample(camera,0,area))
                self.assertEqual(initial,sample(camera+50,2,pg.Rect(area).move(-shift,0)))

    def test_studio_landmarks_are_unique_fixed_and_resident(self):
        art=self.g.hollywood_art;studios=art.studios
        self.assertEqual([r[0] for r in studios.landmarks[18]],
            ['saloon','western-pair','projector','flowered-facade','mediterranean-gate','reverse-workshop'])
        self.assertEqual([r[0] for r in studios.landmarks[19]],
            ['palace','starship','projector','miniature-city','service-rack'])
        for stage in (18,19):
            for layer in art.layers[stage]:
                for image in layer.images:self.assertTrue(any(image is resident for resident in art.images))
                target=Mock();layer.draw(target,1000000);target.blit.assert_not_called()
                target=Mock();layer.draw(target,6100.375);before=target.blit.call_args_list
                layer.draw(Mock(),0);layer.draw(Mock(),13120)
                target=Mock();layer.draw(target,6100.375)
                self.assertEqual(before,target.blit.call_args_list)

    def test_studio_aprons_cover_all_pits_on_their_own_plane(self):
        target=pg.Surface((1920,1080),pg.SRCALPHA)
        for stage in (18,19):
            studios=self.g.hollywood_art.studios
            layer=studios.layers[stage][-1]
            for image,_x,_y in studios.foundations[stage]:
                self.assertEqual(image.get_at((100,0)).a,0)
                self.assertEqual(image.get_at((100,22)).a,255)
            for camera in range(0,LEVELS[stage].LENGTH-1280+1,350):
                target.fill((0,0,0,0))
                for image,x,y in studios.foundations[stage]:target.blit(image,(x-layer.offset(camera),y))
                for x in range(0,1920,47):
                    for y in (901,1000,1079):self.assertEqual(target.get_at((x,y)).a,255)

    def test_soundstage_exterior_moves_only_inside_actual_openings(self):
        from jumpingjack.gpu_render import NativeCanvas,SCALE
        from jumpingjack.new_york_art import region_blit
        from jumpingjack.rendering import pixel
        art=self.g.hollywood_art;studios=art.studios
        wall=studios.layers[19][0]
        self.assertEqual((wall.ratio,studios.layers[19][1].ratio),(.24,.48))
        self.assertEqual(len(studios.openings),1)
        def render(camera):
            native=NativeCanvas();native.begin()
            region_blit(native,art.sunset,-pixel(camera*SCALE*.08))
            wall.draw(native,camera)
            return native.capture()
        a=render(5000).subsurface((36,0,1884,1080)).copy()
        b=render(5100).subsurface((0,0,1884,1080)).copy()
        self.assertNotEqual(pg.image.tobytes(a,'RGB'),pg.image.tobytes(b,'RGB'))
        for _image,x,y in wall.objects:
            for pane in studios.openings:
                rect=pane.move(x-wall.offset(5100),y)
                pg.draw.rect(a,(0,0,0),rect);pg.draw.rect(b,(0,0,0),rect)
        self.assertEqual(pg.image.tobytes(a,'RGB'),pg.image.tobytes(b,'RGB'))
        before=pg.image.tobytes(render(5000),'RGB');render(12320);render(0)
        self.assertEqual(before,pg.image.tobytes(render(5000),'RGB'))
        raw=pg.image.tobytes(studios.wall,'RGBA')
        self.assertFalse(any(raw[i]>180 and raw[i+1]<70 and raw[i+2]>180 and raw[i+3]>100
                             for i in range(0,len(raw),4)))

    def test_foundations_continue_each_foot_without_filling_openings(self):
        image=pg.Surface((120,70),pg.SRCALPHA)
        pg.draw.rect(image,(210,185,150),(5,5,110,15))
        for x in (15,85):pg.draw.rect(image,(180,165,140),(x,20,20,40))
        material=pg.Surface((20,20));material.fill((110,100,90))
        grounded,baseline=supported_sprite(image,material,120)
        self.assertEqual(baseline,60)
        for x in (15,25,34,85,95,104):
            self.assertGreater(grounded.get_at((x,170)).a,240)
        for x in (0,50,65,119):self.assertEqual(grounded.get_at((x,170)).a,0)
        self.assertEqual(grounded.get_at((50,10)),image.get_at((50,10)))

    def test_rock_foundation_reaches_bottom_under_the_full_silhouette(self):
        image=pg.Surface((90,70),pg.SRCALPHA)
        pg.draw.polygon(image,(190,150,100),((10,30),(45,5),(80,25),(70,55),(30,65)))
        material=pg.Surface((20,20));material.fill((160,120,80))
        grounded,baseline=supported_sprite(image,material,120,rock=True)
        for x in (10,30,45,70,79):
            self.assertGreater(grounded.get_at((x,baseline+100)).a,240)
        self.assertEqual(grounded.get_at((0,baseline+100)).a,0)

    def test_atlas_sixteen_to_seventeen_banks_once(self):
        g=self.g;g.start_level(16);g.enter_sobek();g.state='win';g.score=1234;g.lives=2;g.energy.value=17
        g.cheats=['IN16'];g.elapsed=45;run_id=g.run_id
        g.continue_or_restart()
        self.assertEqual((g.state,g.world_journey.source,g.world_journey.target),('travel',3,4))
        g.finish_world_journey()
        self.assertEqual((g.level_id,g.state,g.score,g.lives,g.energy.value),(17,'play',1234,2,17))
        self.assertEqual((g.run_id,g.cheats),(run_id,['IN16']))
        data=json.loads(json.dumps(capture(g)));g.finish_world_journey()
        self.assertEqual(json.loads(json.dumps(capture(g))),data)

    def test_save_roundtrips_all_current_levels_and_terrace_camera(self):
        g=self.g
        for i in PLAYABLE_LEVELS:
            g.new_game();g.start_level(i);g.state='play';g.cheats=[f'IN{i:02}']
            if i==20:
                g.hero=Hero(10120,420);g.hero.grounded=True;g.cam=9600;g.cam_y=-200
                g.prev_cam=g.cam;g.prev_cam_y=g.cam_y
            data=json.loads(json.dumps(capture(g)));restore(g,data)
            self.assertEqual(json.loads(json.dumps(capture(g))),data,i)
            self.assertIs(g.beetle_motions[0].difficulty,PROFILES[i])

    def test_checkpoints_survive_first_second_without_cheat(self):
        g=self.g
        for i,config in LEVELS.items():
            for point in (config.START,*((x-60,y) for x,y in config.CHECKPOINTS)):
                g.new_game();g.start_level(i);g.state='play';g.checkpoint=point;g.respawn_hero()
                for _ in range(120):g.update(STEP,0,False,False)
                self.assertFalse(g.hero_death.active,(i,point));self.assertEqual(g.lives,3)

    def test_progression_bonus_once_and_actual_campaign_end(self):
        g=self.g
        for i,config in LEVELS.items():
            g.new_game();g.start_level(i);g.state='play';g.invuln=10
            g.hero=Hero(config.LENGTH+96,config.FLOORS[-1][2]);g.hero.grounded=True
            g.update(STEP,0,False,False)
            if i==20:
                from jumpingjack.pyroclaste import Pyroclaste,DEFEAT_DURATION
                self.assertEqual(g.state,'win');self.assertIsNone(g.sobek);g.continue_or_restart()
                self.assertIsInstance(g.sobek,Pyroclaste);self.assertEqual(g.state,'play');self.assertTrue(g.level_bonus_awarded)
                g.sobek.hp=0;g.sobek.state='defeat';g.sobek.timer=DEFEAT_DURATION
                g.update(STEP,0,False,False)
            self.assertEqual(g.state,'win',i)
            score=g.score;g.complete_level();self.assertEqual(g.score,score)
            g.run_score_handled=True;g.continue_or_restart()
            if i==20:self.assertTrue(g.cycle_finale);g.continue_or_restart()
            self.assertEqual((g.level_id,g.state),(i+1,'play') if i<20 else (1,'travel'))

    def test_hotseat_codes_checkpoint_and_final_win_remain_independent(self):
        g=self.g;g.new_game(2);g.start_level(20);g.state='play';g.cheats=['IN20']
        g.checkpoint=(10010,420);g.score=4321;g.cam_y=-200
        g.hotseat.next_turn(g);self.assertEqual((g.level_id,g.cheats),(1,[]))
        g.start_level(17);g.cheats=['LV17'];g.score=765
        data=json.loads(json.dumps(capture(g)));restore(g,data);g.hotseat.next_turn(g)
        self.assertEqual((g.level_id,g.cheats,g.score,g.checkpoint),(20,['IN20'],4321,(10010,420)))
        g.enter_sobek();g.state='win';g.run_score_handled=True;g.continue_or_restart()
        self.assertTrue(g.cycle_finale);g.continue_or_restart()
        self.assertEqual((g.level_id,g.cheats,g.score,g.cycle),(1,['IN20'],4321,2))
        self.assertEqual(g.hotseat.active,0)
        self.assertFalse(any(g.hotseat.finished))

    def test_invincibility_hud_scores_and_falls(self):
        g=self.g
        for i in LEVELS:
            g.new_game();g.start_level(i);g.state='play';g.cheats=[f'IN{i:02}'];g.invuln=0
            with patch.object(g,'enemy_positions',return_value=[(g.hero.x,g.hero.y-27)]):g.update(STEP,0,False,False)
            self.assertEqual(g.deaths,0)
            with patch.object(g,'text') as text:g.hud()
            self.assertIn(f'CHEAT : IN{i:02}',[call.args[0] for call in text.call_args_list])
            g.hero=Hero(1800,900);g.update(STEP,0,False,False)
            self.assertEqual(g.deaths,1)
        g.state='win';g.start_level(20);g.state='win';g.cheats=['IN20']
        with patch.object(g.high_scores,'qualifies') as qualifies:
            g.continue_or_restart();qualifies.assert_not_called()

    def test_death_recovery_and_definitive_game_over(self):
        g=self.g
        for i,config in LEVELS.items():
            g.new_game();g.start_level(i);g.state='play';g.lives=2
            g.checkpoint=(config.CHECKPOINTS[0][0]-60,config.CHECKPOINTS[0][1]);g.check_index=1
            g.kill_hero(pit=True)
            for _ in range(900):
                g.update(STEP,0,False,False)
                if not g.hero_death.active and not g.resurrection.active:break
            self.assertEqual((g.level_id,g.lives,g.hero.x,g.hero.y),(i,1,*g.checkpoint))
            g.kill_hero(pit=True)
            for _ in range(900):
                g.update(STEP,0,False,False)
                if g.state=='game_over':break
            self.assertEqual((g.state,g.lives),('game_over',0))

    def test_art_preloaded_at_both_ends_and_finale(self):
        g=self.g
        for i,config in LEVELS.items():
            g.start_level(i);g.state='play'
            for x in (0,config.LENGTH-1280):
                g.cam=g.prev_cam=x
                if i==20:g.cam_y=g.prev_cam_y=config.floor_height(x)-620
                g.draw(.5,present=False)
                with patch('pygame.image.load',side_effect=AssertionError('load during draw')),\
                     patch('pygame.transform.smoothscale',side_effect=AssertionError('scale during draw')):
                    g.draw(.5,present=False)
        bad=copy.deepcopy(capture(g));bad['level']=21
        with self.assertRaises(ValueError):validate(bad)

    def test_cycles_keep_run_resources_and_only_game_over_ends_run(self):
        g=self.g;g.cheats=['IN20'];g.score=1200;g.lives=5;g.energy.value=17
        g.medallions.count=2;g.medallions.claimed_levels={1,20}
        identity=g.run_id
        for expected in (2,3):
            g.start_level(20,preserve_energy=True);g.enter_sobek();g.elapsed=12;g.deaths=1;g.complete_level()
            score=g.score
            with patch.object(g.high_scores,'qualifies') as qualifies:
                g.continue_or_restart();qualifies.assert_not_called()
                self.assertTrue(g.cycle_finale);g.continue_or_restart();qualifies.assert_not_called()
            self.assertEqual((g.cycle,g.level_id,g.state),(expected,1,'travel'))
            self.assertEqual((g.run_id,g.score,g.lives,g.energy.value,g.cheats),(identity,score,5,17,['IN20']))
            self.assertEqual(g.medallions.count,2);self.assertTrue(g.medallions.available(1))
            g.finish_world_journey();self.assertEqual((g.cycle,g.state),(expected,'play'))
        self.assertEqual(g.run_totals['elapsed'],24)
        self.assertEqual(g.run_totals['deaths'],2)
        g.start_level(17);g.respawn_hero();g.restart_level();self.assertEqual(g.cycle,3)
        g.new_game();self.assertEqual(g.cycle,1)

    def test_cycle_speed_scales_guards_gyrospheres_and_shots_but_not_hero_time(self):
        from jumpingjack.main import Platform
        from jumpingjack.hoplite import Hoplite,WALK_SPEED
        from jumpingjack.gyrosphere import Gyrosphere,SPEED
        from jumpingjack.scorpion import LaserBolt
        g=self.g
        for cycle in (1,2,3):
            g.new_game();g.cycle=cycle;g.state='play';g.invuln=100
            g.platforms=[Platform(0,620,5000,200,True)]
            g.hero=Hero(1100,620);g.hero.grounded=True
            g.beetle_motions=[];g.vultures=[];g.crocodiles=[];g.scorpions=[];g.gems=[]
            g.hoplites=[Hoplite(3000,2500,3500,0,5000,620,1)]
            g.gyrospheres=[Gyrosphere(0,((600.,592.),))];g.gyrospheres[0].vx=SPEED
            g.laser_bolts=[LaserBolt(1600,200,660,0)]
            for _ in range(30):g.update(STEP,0,False,False)
            self.assertAlmostEqual(g.hoplites[0].x-3000,WALK_SPEED*.25*cycle)
            self.assertAlmostEqual(g.gyrospheres[0].x-600,SPEED*.25*cycle,places=3)
            self.assertAlmostEqual(g.laser_bolts[0].x-1600,660*.25*cycle)
            self.assertAlmostEqual(g.elapsed,.25)
            self.assertEqual((g.hero.x,g.hero.y),(1100,620))

    def test_cycle_saves_defaults_and_hotseat_remain_independent(self):
        g=self.g;g.start_level(17);g.cycle=3
        data=json.loads(json.dumps(capture(g)));g.new_game();restore(g,data)
        self.assertEqual(g.cycle,3);self.assertEqual(json.loads(json.dumps(capture(g))),data)
        without_cycle=copy.deepcopy(data);del without_cycle['cycle'];restore(g,without_cycle)
        self.assertEqual(g.cycle,1)
        for invalid in (0,-1,2.5,True,'2'):
            bad=copy.deepcopy(data);bad['cycle']=invalid
            with self.assertRaises(ValueError):validate(bad)
        g.new_game(2);g.cycle=3;g.hotseat.next_turn(g)
        self.assertEqual(g.cycle,1);g.cycle=2
        session=json.loads(json.dumps(capture(g)));restore(g,session);g.hotseat.next_turn(g)
        self.assertEqual(g.cycle,3)
        g.hotseat.next_turn(g);self.assertEqual(g.cycle,2)

    def test_vulture_dive_keeps_normal_speed_in_every_cycle(self):
        from jumpingjack.main import Platform
        from jumpingjack.vulture import Vulture,DIVE_SPEED
        g=self.g
        for cycle in (1,2,3,10):
            g.new_game();g.cycle=cycle;g.state='play';g.invuln=0
            g.platforms=[Platform(0,620,4000,200,True)]
            g.hero=Hero(1800,620);g.hero.grounded=True
            g.beetle_motions=[];g.crocodiles=[];g.scorpions=[];g.hoplites=[];g.gyrospheres=[];g.gems=[]
            enemy=Vulture(0,((1000,150),));g.vultures=[enemy]
            enemy.x=enemy.px=1000;enemy.y=enemy.py=150
            enemy.state='dive';enemy.target=(2000,500)
            enemy.vx=DIVE_SPEED*.6;enemy.vy=DIVE_SPEED*.8
            g.update(STEP,0,False,False)
            self.assertAlmostEqual(enemy.x-1000,DIVE_SPEED*.6*STEP)
            self.assertAlmostEqual(enemy.y-150,DIVE_SPEED*.8*STEP)
            self.assertAlmostEqual(enemy.timer,STEP)
            self.assertEqual(enemy.state,'dive')
            enemy.change('warning');enemy.vx=enemy.vy=0
            g.update(STEP,0,False,False)
            self.assertAlmostEqual(enemy.timer,STEP*cycle)
