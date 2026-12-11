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

    def test_quay_keeps_water_and_flag_on_interpolated_saved_level_time(self):
        g=self.g;g.start_level(13);g.state='play'
        g.previous_elapsed=5.;g.elapsed=5.5;g.render_alpha=.5
        with patch.object(g.new_york_art.river,'draw',wraps=g.new_york_art.river.draw) as river,\
             patch.object(g.new_york_art.flag,'draw',wraps=g.new_york_art.flag.draw) as flag,\
             patch('pygame.image.load',side_effect=AssertionError('late image load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')):
            for state in ('play','pause'):
                g.state=state;g.background(5800)
                self.assertEqual(river.call_args.args[-1],5.25)
                self.assertEqual(flag.call_args.args[-1],5.25)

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
