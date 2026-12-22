import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import json
import tempfile
from pathlib import Path
import unittest
from unittest.mock import Mock,patch
import pygame as pg
from jumpingjack.main import Game,Hero,STEP,SCALE
from jumpingjack.campaign import LAST_LEVEL,TOWERS,CONFIGS
from jumpingjack.new_york_levels import LEVELS,HUD_LABELS,PORTAL_X
from jumpingjack.balance import PROFILES,RESERVED_WORLD_ENDS
from jumpingjack.localization import CODES,translate
from jumpingjack.savegame import capture,restore,validate
from tools.verify_new_york import verify


class NewYorkGeometryTests(unittest.TestCase):
    def test_all_routes_medals_checkpoints_and_vertical_steps(self):
        report=verify()
        self.assertEqual(report['tower']['platforms_reached'],96)
        self.assertEqual(report['tower']['unsafe_spike_rows'],[])
        self.assertEqual([r['balconies'] for r in report['optional_routes']],[29,30,31])

    def test_profiles_reach_world_four_target_with_hollywood_headroom(self):
        self.assertEqual(LAST_LEVEL,20)
        self.assertEqual(PROFILES[16],RESERVED_WORLD_ENDS[16])
        for i in range(12,16):
            self.assertLess(PROFILES[i].beetle_speed,PROFILES[i+1].beetle_speed)
            self.assertGreater(PROFILES[i].scorpion_charge,PROFILES[i+1].scorpion_charge)
            self.assertGreater(PROFILES[i].hoplite_alert,PROFILES[i+1].hoplite_alert)
        self.assertLess(PROFILES[16].hoplite_speed,RESERVED_WORLD_ENDS[20].hoplite_speed)
        self.assertIn(16,TOWERS)
        self.assertTrue(any(a<PORTAL_X<b for a,b,y in LEVELS[14].FLOORS))

    def test_hud_names_translate_in_every_language(self):
        for language in CODES:
            for level,label in HUD_LABELS.items():
                result=translate(label,language)
                self.assertIn(str(level),result)
                if language!='fr':self.assertNotEqual(result,label)


class NewYorkIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary=tempfile.TemporaryDirectory(prefix='jumpingjack-new-york-tests-')
        root=Path(cls.temporary.name)
        cls.g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
    @classmethod
    def tearDownClass(cls):cls.g.close();cls.temporary.cleanup()
    def setUp(self):self.g.new_game()

    def test_street_landmarks_are_unique_with_resident_prepared_supports(self):
        art=self.g.new_york_art;street=art.street_scenery
        self.assertEqual([row[0] for row in street.landmarks],
                         ['shops','limestone-corner','maintenance','courtyards','last-brick','gateway-annex'])
        self.assertEqual([layer.ratio for layer in street.layers],[.24,.48])
        for image in street.images:self.assertTrue(any(image is resident for resident in art.images))
        for layer in street.layers:
            target=Mock();layer.draw(target,1000000);target.blit.assert_not_called()
            target=Mock();layer.draw(target,4200.375);before=target.blit.call_args_list
            layer.draw(Mock(),0);layer.draw(Mock(),13120)
            target=Mock();layer.draw(target,4200.375)
            self.assertEqual(before,target.blit.call_args_list)
        self.assertEqual(sum(image is street.train[0] for image,_x,_y in street.layers[0].objects),1)

    def test_street_grounds_cover_pits_and_building_feet_at_every_camera(self):
        street=self.g.new_york_art.street_scenery
        target=pg.Surface((1920,1080),pg.SRCALPHA)
        cameras=[0,13120]
        floors=LEVELS[14].FLOORS
        cameras += [max(0,min(13120,(a[1]+b[0])/2-640)) for a,b in zip(floors,floors[1:])]
        for layer in street.layers:
            for camera in cameras:
                target.fill((0,0,0,0));offset=layer.offset(camera)
                for image,x,y in street.foundations[layer.ratio]:target.blit(image,(x-offset,y))
                for x in range(0,1920,43):
                    for y in (900,930,1000,1079):self.assertEqual(target.get_at((x,y)).a,255)
        # Entire near-building lower contour has opaque support on the same
        # plane, including stepped corners and the courtyard gate.
        near=street.layers[1]
        for image,origin,top in street.supports.values():
            checked=0
            for column in range(10,image.get_width()-10,37):
                bottom=next((y for y in range(image.get_height()-1,image.get_height()-28,-1)
                             if image.get_at((column,y)).a>180),None)
                if bottom is None:continue
                camera=max(0,(origin+column-800)/(.48*SCALE));offset=near.offset(camera)
                target.fill((0,0,0,0))
                for tile,x,y in street.foundations[.48]:target.blit(tile,(x-offset,y))
                self.assertEqual(target.get_at((origin+column-offset,top+bottom+1)).a,255)
                checked+=1
            self.assertGreater(checked,5)
        for layer in street.layers:
            target=Mock();layer.draw(target,4200,300,1500)
            for call in target.blit.call_args_list:
                self.assertGreaterEqual(call.args[1][0],300)
                self.assertLessEqual(call.args[1][0]+call.args[2][2],1500)

    def test_street_render_preserves_geometry_and_does_not_prepare_assets(self):
        g=self.g;g.start_level(14);g.state='play'
        geometry=[vars(p).copy() for p in g.platforms]
        progress=(g.score,g.lives,g.energy.value)
        before=pg.image.tobytes(g.new_york_art.gateway,'RGBA')
        with patch('pygame.Surface',side_effect=AssertionError('late surface')),\
             patch('pygame.image.load',side_effect=AssertionError('late load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')):
            for camera in (0,4200,8400,13120,8400,0):g.background(camera)
        self.assertEqual([vars(p) for p in g.platforms],geometry)
        self.assertEqual((g.score,g.lives,g.energy.value),progress)
        self.assertEqual(pg.image.tobytes(g.new_york_art.gateway,'RGBA'),before)

    def test_scintillation_is_confined_to_lamp_glass_not_windows_or_walls(self):
        g=self.g;art=g.new_york_art;street=art.street_scenery
        g.start_level(14);g.state='play'
        original={name:pg.image.tobytes(image,'RGBA') for name,(image,_x,_y) in street.supports.items()}
        for camera in (0,2300,4200,8400,13120):
            pictures=[]
            with patch.object(art.chimney_smoke,'draw'):
                for time in (.2,1.3):
                    g.native_canvas.begin();art.background(g.canvas,camera,14,animation_time=time)
                    pictures.append(g.native_canvas.capture())
            self.assertNotEqual(pg.image.tobytes(pictures[0],'RGB'),pg.image.tobytes(pictures[1],'RGB'))
            rectangles=[];offset=round(camera*SCALE*.48)
            for _name,lights,x,y in street.lights:
                rectangles.extend(area.move(x-offset,y) for area in lights.areas)
            left=round((PORTAL_X-camera)*SCALE)-art.gateway.get_width()//2
            rectangles.extend(area.move(left,930-art.gateway_threshold) for area in street.gateway_lights.areas)
            for picture in pictures:
                for area in rectangles:pg.draw.rect(picture,(0,0,0),area)
            self.assertEqual(pg.image.tobytes(pictures[0],'RGB'),pg.image.tobytes(pictures[1],'RGB'))
        self.assertEqual(original,{name:pg.image.tobytes(image,'RGBA') for name,(image,_x,_y) in street.supports.items()})

    def test_lamp_time_follows_interpolated_level_clock_in_play_and_pause(self):
        g=self.g;g.start_level(14);g.state='play'
        g.previous_elapsed=.2;g.elapsed=.6;g.render_alpha=.5
        street=g.new_york_art.street_scenery
        with patch.object(street,'draw_lights',wraps=street.draw_lights) as lights,\
             patch.object(street,'draw_entrance',wraps=street.draw_entrance) as gate:
            for state in ('play','pause'):
                g.state=state;g.background(13120)
                self.assertAlmostEqual(lights.call_args.args[2],.4)
                self.assertAlmostEqual(gate.call_args.args[-1],.4)

    def test_lamps_are_resident_reversible_and_share_facade_camera_rounding(self):
        from jumpingjack.street_lights import PERIOD
        g=self.g;street=g.new_york_art.street_scenery
        groups=[lights for _name,lights,_x,_y in street.lights]+[street.gateway_lights]
        self.assertEqual(sum(len(lights.lamps) for lights in groups),29)
        for lights in groups:
            for image in lights.images:self.assertTrue(any(image is resident for resident in g.new_york_art.images))
        def alone(camera,time):
            g.native_canvas.begin();street.draw_lights(g.native_canvas,camera,time)
            return g.native_canvas.capture()
        first=alone(0,.25);alone(8400,2.1)
        self.assertEqual(pg.image.tobytes(first,'RGB'),pg.image.tobytes(alone(0,.25),'RGB'))
        self.assertEqual(pg.image.tobytes(first,'RGB'),pg.image.tobytes(alone(0,PERIOD+.25),'RGB'))
        second=alone(100,.25)
        self.assertEqual(pg.image.tobytes(first.subsurface((72,0,1848,1080)),'RGB'),
                         pg.image.tobytes(second.subsurface((0,0,1848,1080)),'RGB'))
        with patch('pygame.Surface',side_effect=AssertionError('late surface')),\
             patch('pygame.image.load',side_effect=AssertionError('late image')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')):
            street.draw_lights(g.native_canvas,4200,1.2,100,1700)
            street.draw_entrance(g.native_canvas,13120,PORTAL_X,g.new_york_art.gateway,
                                 g.new_york_art.gateway_threshold,1.2)

    def test_quay_landmarks_are_unique_resident_and_do_not_wrap(self):
        art=self.g.new_york_art;quay=art.quay_scenery
        self.assertEqual([row[0] for row in quay.landmarks],
            ['original-warehouse','sawtooth-warehouse','metal-transit-shed',
             'dock-cargo','cargo-gantry','water-tower'])
        self.assertEqual([layer.ratio for layer in art.layers[13]],[.24,.48])
        for image in quay.images:self.assertTrue(any(image is resident for resident in art.images))
        for layer in quay.layers:
            target=Mock();layer.draw(target,1000000);target.blit.assert_not_called()
            target=Mock();layer.draw(target,6200.375);before=target.blit.call_args_list
            layer.draw(Mock(),0);layer.draw(Mock(),11520)
            target=Mock();layer.draw(target,6200.375)
            self.assertEqual(before,target.blit.call_args_list)
            target=Mock();layer.draw(target,6200.375,400,1200)
            for call in target.blit.call_args_list:
                self.assertGreaterEqual(call.args[1][0],400)
                self.assertLessEqual(call.args[1][0]+call.args[2][2],1200)

    def test_quay_foundations_cover_every_pit_on_their_own_planes(self):
        quay=self.g.new_york_art.quay_scenery
        target=pg.Surface((1920,1080),pg.SRCALPHA)
        for layer,base in zip(quay.layers,(875,890)):
            for image,_x,_y in quay.foundations[layer.ratio]:
                self.assertEqual(image.get_at((100,0)).a,0,'Floor depths must blend at their rear edge')
                self.assertEqual(image.get_at((100,20)).a,255)
            for camera in (0,1600,4500,7900,11200,11520):
                target.fill((0,0,0,0));offset=layer.offset(camera)
                for image,x,y in quay.foundations[layer.ratio]:target.blit(image,(x-offset,y))
                for x in range(0,1920,37):
                    for y in (base,1000,1079):self.assertEqual(target.get_at((x,y)).a,255)

    def test_quay_lights_follow_each_plane_and_clip_at_the_view_edges(self):
        g=self.g;lights=g.new_york_art.quay_scenery.lights
        def render(plane,offset,time):
            g.native_canvas.begin()
            lights.draw(g.native_canvas,plane,offset,0,1920,time)
            return g.native_canvas.capture()
        for plane,offset in (('bridge',400),(.24,0),(.24,2000),(.24,4000),(.48,5000),(.48,8000)):
            a=render(plane,offset,0)
            b=render(plane,offset,1.9)
            self.assertNotEqual(pg.image.tobytes(a,'RGB'),pg.image.tobytes(b,'RGB'))
            moved=render(plane,offset+30,0)
            self.assertEqual(pg.image.tobytes(a.subsurface((30,0,1890,1080)),'RGB'),
                             pg.image.tobytes(moved.subsurface((0,0,1890,1080)),'RGB'))
            target=Mock();lights.draw(target,plane,offset,250,1010,2.)
            for call in target.blit_faded.call_args_list:
                image,(x,_),area,_=call.args
                self.assertIn(image,g.new_york_art.images)
                self.assertGreaterEqual(x,250)
                self.assertLessEqual(x+area[2],1010)

    def test_quay_keeps_water_and_flag_on_interpolated_saved_level_time(self):
        g=self.g;g.start_level(13);g.state='play'
        g.previous_elapsed=5.;g.elapsed=5.5;g.render_alpha=.5
        lights=g.new_york_art.quay_scenery.lights
        with patch.object(lights,'draw',wraps=lights.draw) as lighting,\
             patch.object(g.new_york_art.river,'draw',wraps=g.new_york_art.river.draw) as river,\
             patch.object(g.new_york_art.flag,'draw',wraps=g.new_york_art.flag.draw) as flag,\
             patch('pygame.image.load',side_effect=AssertionError('late image load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')):
            for state in ('play','pause'):
                g.state=state;g.background(5800)
                self.assertEqual(river.call_args.args[-1],5.25)
                self.assertEqual(flag.call_args.args[-1],5.25)
                self.assertEqual([c.args[1] for c in lighting.call_args_list[-3:]],['bridge',.24,.48])
                self.assertTrue(all(c.args[-1]==5.25 for c in lighting.call_args_list))

    def test_tower_lighting_uses_interpolated_game_time_and_pauses(self):
        g=self.g;g.start_level(16);g.state='play'
        g.previous_elapsed=5.;g.elapsed=5.5
        view=g.new_york_art.tower_windows
        with patch.object(view,'draw',wraps=view.draw) as draw:
            g.draw(.5,present=False)
            self.assertEqual(draw.call_args.args[-1],5.25)
            g.state='pause'
            with patch.object(g,'close'),patch.object(g.pacer,'wait'):g.run(frames=2)
            self.assertEqual(draw.call_args.args[-1],5.5)

    def test_twelve_to_thirteen_atlas_keeps_run_and_banks_once(self):
        g=self.g;g.start_level(12);g.enter_sobek();g.state='win';g.score=1234;g.lives=2;g.energy.value=17
        g.cheats=['LV12'];g.elapsed=45
        before=g.run_id
        g.continue_or_restart()
        self.assertEqual((g.state,g.world_journey.source,g.world_journey.target),('travel',2,3))
        self.assertEqual(g.level_id,12)
        g.finish_world_journey()
        self.assertEqual((g.level_id,g.state,g.score,g.lives,g.energy.value),(13,'play',1234,2,17))
        self.assertEqual((g.run_id,g.cheats),(before,['LV12']))
        data=json.loads(json.dumps(capture(g)));g.finish_world_journey()
        self.assertEqual(json.loads(json.dumps(capture(g))),data)

    def test_new_levels_and_old_levels_save_roundtrip(self):
        g=self.g
        for i in range(1,17):
            g.new_game();g.start_level(i);g.state='play';g.cheats=[f'LV{i:02}'] if i>=13 else []
            g.dead_beetles={0};g.taken={0}
            data=json.loads(json.dumps(capture(g)));restore(g,data)
            self.assertEqual(json.loads(json.dumps(capture(g))),data,i)
            for enemy in [*g.beetle_motions,*g.scorpions,*g.hoplites]:self.assertIs(enemy.difficulty,PROFILES[i])

    def test_checkpoint_recovery_has_support_and_a_safe_first_second(self):
        g=self.g
        for i,config in LEVELS.items():
            for x,y in (config.START,*((x-60,y) for x,y in config.CHECKPOINTS)):
                g.start_level(i);g.state='play';g.checkpoint=(x,y);g.respawn_hero()
                for _ in range(120):g.update(STEP,0,False,False)
                self.assertFalse(g.hero_death.active,(i,x,y));self.assertEqual(g.lives,3)

    def test_death_keeps_current_level_and_game_over_is_definitive(self):
        g=self.g
        for i,config in LEVELS.items():
            g.new_game();g.start_level(i);g.state='play';g.lives=2
            g.kill_hero(pit=True)
            for _ in range(900):
                g.update(STEP,0,False,False)
                if not g.hero_death.active and not g.resurrection.active:break
            self.assertEqual((g.level_id,g.lives,g.hero.x,g.hero.y),(i,1,*config.START))
            g.kill_hero(pit=True)
            for _ in range(900):
                g.update(STEP,0,False,False)
                if g.state=='game_over':break
            self.assertEqual((g.state,g.lives),('game_over',0))
            point=(g.hero.x,g.hero.y);g.update(STEP,0,False,False)
            self.assertEqual((g.hero.x,g.hero.y),point)

    def test_new_progression_and_sixteen_to_hollywood(self):
        g=self.g
        for i,config in LEVELS.items():
            g.new_game();g.start_level(i);g.state='play';g.invuln=10
            g.hero=Hero(*(config.SUMMIT if i==16 else (config.LENGTH+96,620)))
            g.hero.grounded=True;g.update(STEP,0,False,False)
            if i==14:
                self.assertTrue(g.temple_exit.active)
                for _ in range(400):
                    if g.state=='win':break
                    g.update(STEP,0,False,False)
            if i==16:
                from jumpingjack.m16 import M16
                self.assertEqual(g.state,'win');self.assertIsNone(g.sobek);g.continue_or_restart()
                self.assertIsInstance(g.sobek,M16);self.assertTrue(g.level_bonus_awarded)
                g.sobek.hp=0;g.sobek.state='done';g.sobek.timer=3.
                g.update(STEP,0,False,False)
            self.assertEqual(g.state,'win',i)
            score=g.score;g.complete_level();self.assertEqual(g.score,score)
            g.run_score_handled=True;g.continue_or_restart()
            self.assertEqual((g.level_id,g.state),(i+1,'play') if i<16 else (16,'travel'))
            if i==16:
                g.finish_world_journey();self.assertEqual((g.level_id,g.state),(17,'play'))

    def test_hotseat_independent_codes_levels_checkpoints_and_saves(self):
        g=self.g;g.new_game(2);g.start_level(15);g.state='play';g.cheats=['LV15']
        g.checkpoint=(4230,620);g.score=4321
        g.hotseat.next_turn(g)
        self.assertEqual((g.level_id,g.cheats),(1,[]))
        g.start_level(13);g.cheats=['INVI'];g.score=765
        data=json.loads(json.dumps(capture(g)));restore(g,data)
        g.hotseat.next_turn(g)
        self.assertEqual((g.level_id,g.cheats,g.score,g.checkpoint),(15,['LV15'],4321,(4230,620)))
        g.hotseat.next_turn(g)
        self.assertEqual((g.level_id,g.cheats,g.score),(13,['INVI'],765))

    def test_lv_codes_hud_highscores_and_invi_falls(self):
        g=self.g
        for i in LEVELS:
            g.menu.code='';self.assertTrue(g.menu.feed_code(f'LV{i:02}',g.time))
            self.assertEqual(g.menu.code_level,i)
            g.start_level(i);g.state='play';g.cheats=[f'LV{i:02}']
            with patch.object(g,'text') as text:g.hud()
            self.assertIn(f'CHEAT : LV{i:02}',[call.args[0] for call in text.call_args_list])
        g.start_level(16);g.cheats=['LV16'];g.score=999999;g.state='win'
        with patch.object(g.high_scores,'qualifies') as qualifies:
            g.continue_or_restart();qualifies.assert_not_called()
        for i in (13,16):
            g.new_game();g.start_level(i);g.state='play';g.cheats=['INVI'];g.invuln=0
            with patch.object(g,'enemy_positions',return_value=[(g.hero.x,g.hero.y-27)]):g.update(STEP,0,False,False)
            self.assertEqual(g.deaths,0)
            g.hero=Hero(1800,900) if i==13 else Hero(600,14700)
            for _ in range(2):g.update(STEP,0,False,False)
            self.assertEqual(g.deaths,1)

    def test_art_covers_ends_and_draw_does_not_load_or_scale_assets(self):
        g=self.g
        for i in LEVELS:
            g.start_level(i);g.state='play'
            if i<16:g.cam=g.prev_cam=CONFIGS[i].LENGTH-1280
            g.draw(.5,present=False)
            with patch('pygame.image.load',side_effect=AssertionError('load during draw')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('scale during draw')):
                g.draw(.5,present=False)
            if i<16:self.assertGreaterEqual(g.new_york_art.far[i].get_width(),(CONFIGS[i].LENGTH-1280)*SCALE*.08+1920)
        bad=copy.deepcopy(capture(g));bad['level']=LAST_LEVEL+1
        with self.assertRaises(ValueError):validate(bad)
