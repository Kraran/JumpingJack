import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
import unittest
from unittest.mock import Mock,patch
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.campaign import CONFIGS,TOWERS,LAST_LEVEL
from jumpingjack.bavaria_levels import LEVELS,HUD_LABELS
from jumpingjack.balance import PROFILES,RESERVED_WORLD_ENDS
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.localization import CODES,translate
from tools.audit_balance import audit_level,audit_balconies
import tools.verify_tower as tower_verifier


class BavarianGeometryTests(unittest.TestCase):
    def test_all_new_balconies_including_acropolis_are_accessible(self):
        reports=audit_balconies((8,9,10,11))
        self.assertEqual([r['balconies'] for r in reports],[30,25,30,37])

    def test_castle_climb_has_galleries_and_a_growing_jump_height(self):
        tower=TOWERS[12]
        gaps=[(tower.BASE_Y if i==0 else tower.LEDGES[i-1][1])-y
              for i,(x,y,w) in enumerate(tower.LEDGES)]
        self.assertEqual(sum(gap==0 for gap in gaps),4)
        positive=lambda group:[gap for gap in group if gap]
        lower=positive(gaps[:32]);middle=positive(gaps[32:64]);upper=positive(gaps[64:])
        self.assertLess(sum(lower)/len(lower),sum(middle)/len(middle))
        self.assertLess(sum(middle)/len(middle),sum(upper)/len(upper))
        self.assertLessEqual(max(gaps),180)

    def test_horizontal_routes_checkpoints_and_all_medals_without_energy(self):
        for level in LEVELS:
            with self.subTest(level=level):
                row=audit_level(level)
                self.assertTrue(all(gap['valid'] for gap in row['gaps']),row['gaps'])
                self.assertTrue(all(spawn['supported'] and spawn['edge_margin']>=60 for spawn in row['respawns']))
                self.assertTrue(row['medallion_vertical_jump'])

    def test_castle_tower_complete_ascent_without_glide_teleports_or_blades(self):
        with patch.object(tower_verifier,'tower',TOWERS[12]):report=tower_verifier.verify(inspect_spikes=True)
        self.assertEqual(report['platforms_reached'],96)
        self.assertFalse(report['glide_used']);self.assertFalse(report['teleports_used'])
        self.assertEqual(report['unsafe_spike_rows'],[])

    def test_encounter_progression_reaches_reserved_world_three_target(self):
        self.assertEqual(PROFILES[12],RESERVED_WORLD_ENDS[12])
        for a,b in zip(range(8,12),range(9,13)):
            self.assertLess(PROFILES[a].beetle_speed,PROFILES[b].beetle_speed)
            self.assertGreater(PROFILES[a].scorpion_charge,PROFILES[b].scorpion_charge)
        self.assertLess(PROFILES[12].hoplite_speed,RESERVED_WORLD_ENDS[16].hoplite_speed)

    def test_labels_translate_in_every_supported_language(self):
        for language in CODES:
            for level,label in HUD_LABELS.items():
                result=translate(label,language)
                self.assertIn(f'{level:02}',result)
                if language!='fr':self.assertNotEqual(result,label,(language,label))


class BavarianGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):self.g.new_game();self.g.settings.language='fr'

    def test_castle_roof_landing_shows_results_across_the_crown_without_a_door(self):
        g=self.g;tower=TOWERS[12]
        for x in (200,640,800):
            g.start_level(12);g.state='play';g.invuln=100
            roof=next(p for p in g.platforms if p.kind=='bavarian_roof')
            self.assertEqual((roof.x,roof.x+roof.w,roof.y),
                             (tower.ROOF_LEFT,tower.ROOF_RIGHT,tower.SUMMIT[1]))
            g.hero=Hero(x,tower.SUMMIT[1]-100)
            self.assertFalse(tower.completed(g.hero))
            with patch.object(g,'enter_sobek') as enter:
                for _ in range(120):
                    g.update(STEP,0,False,False)
                    if g.state=='win':break
                enter.assert_not_called()
            self.assertEqual(g.state,'win',x)
            self.assertTrue(g.level_bonus_awarded)
            self.assertTrue(g.hero.grounded)
            self.assertAlmostEqual(g.hero.y,tower.SUMMIT[1])
            self.assertFalse(g.temple_exit.active)

    def test_castle_roof_is_reached_by_the_last_real_jump(self):
        g=self.g;tower=TOWERS[12]
        g.start_level(12);g.state='play';g.invuln=100
        x,y,w=tower.LEDGES[-1]
        g.hero=Hero(x+w/2,y);g.hero.grounded=True
        with patch.object(g,'enter_sobek') as enter:
            for tick in range(240):
                error=tower.ROOF_RIGHT-80-(g.hero.x+g.hero.vx*abs(g.hero.vx)/3500)
                axis=1 if error>2 else -1 if error<-2 else 0
                g.update(STEP,axis,False,tick==0)
                if g.state=='win':break
            enter.assert_not_called()
        self.assertEqual(g.state,'win')
        self.assertAlmostEqual(g.hero.y,tower.SUMMIT[1])

    def test_atlas_eight_to_nine_keeps_run_and_banks_stats_once(self):
        g=self.g;g.start_level(8);g.lives=2;g.energy.value=17;g.score=1234;g.elapsed=45
        g.medallions.collect(8);g.enter_sobek();g.state='win';g.continue_or_restart()
        self.assertEqual((g.state,g.level_id),('travel',8))
        self.assertEqual((g.world_journey.source,g.world_journey.target),(1,2))
        before=capture(g);g.continue_or_restart();self.assertEqual(capture(g),before)
        g.finish_world_journey();g.finish_world_journey()
        self.assertEqual((g.level_id,g.lives,g.score,g.energy.value),(9,2,1234,17))
        self.assertEqual(g.run_totals['elapsed'],45);self.assertEqual(g.medallions.claimed_levels,{8})

    def test_save_roundtrips_each_level_checkpoint_and_defeated_enemies(self):
        g=self.g
        for level in LEVELS:
            g.start_level(level);g.state='play';g.score=1230;g.level_score=20;g.taken={0}
            g.medallions.claimed_levels=set(range(1,level+1));g.medallions.count=2
            point=g.obelisks[-1];point.active=True;g.check_index=2;g.checkpoint=(point.x-60,point.y)
            g.respawn_hero()
            if g.hoplites:g.hoplites[0].ignite()
            if g.gyrospheres:g.gyrospheres[0].destroy()
            expected=json.loads(json.dumps(capture(g)))
            g.new_game();restore(g,expected)
            self.assertEqual(json.loads(json.dumps(capture(g))),expected,level)
            self.assertEqual((g.hero.x,g.hero.y),g.checkpoint)
            for name in ('beetle_motions','vultures','scorpions','hoplites'):
                for enemy in getattr(g,name):self.assertIs(enemy.difficulty,PROFILES[level])

    def test_every_entrance_and_checkpoint_survives_first_second(self):
        g=self.g
        for level,config in LEVELS.items():
            for point in (config.START,*((x-60,y) for x,y in config.CHECKPOINTS)):
                g.start_level(level);g.state='play';g.checkpoint=point;g.respawn_hero()
                for _ in range(120):g.update(STEP,0,False,False)
                self.assertEqual(g.lives,3,(level,point));self.assertFalse(g.hero_death.active,(level,point))

    def test_vertical_checkpoint_and_no_checkpoint_death_resume_current_level(self):
        g=self.g
        for level in LEVELS:
            g.start_level(level);g.state='play';g.lives=2
            g.hero=Hero(700,800 if level!=12 else 14450)
            g.kill_hero(pit=True)
            for _ in range(900):
                g.update(STEP,0,False,False)
                if not g.hero_death.active and not g.resurrection.active:break
            self.assertEqual((g.level_id,g.lives),(level,1))
            self.assertEqual((g.hero.x,g.hero.y),LEVELS[level].START)
            g.kill_hero(pit=True)
            for _ in range(900):
                g.update(STEP,0,False,False)
                if g.state=='game_over':break
            self.assertEqual((g.state,g.lives),('game_over',0))
            before=(g.hero.x,g.hero.y);g.update(STEP,0,False,False)
            self.assertEqual((g.hero.x,g.hero.y),before)

    def test_each_bavarian_level_can_finish_and_twelve_leads_to_new_york(self):
        g=self.g
        for level,config in LEVELS.items():
            g.new_game();g.start_level(level);g.state='play'
            g.hero=Hero(*(config.SUMMIT if level==12 else (config.LENGTH+96,config.FLOORS[-1][2])))
            g.hero.grounded=True;g.invuln=10;g.update(STEP,0,False,False)
            if level==10:
                self.assertTrue(g.temple_exit.active)
                for _ in range(400):
                    if g.state=='win':break
                    g.update(STEP,0,False,False)
            if level==12:
                from jumpingjack.lohengrin import Lohengrin
                self.assertEqual(g.state,'win');self.assertIsNone(g.sobek);g.continue_or_restart()
                self.assertIsInstance(g.sobek,Lohengrin);self.assertTrue(g.level_bonus_awarded)
                g.sobek.hp=0;g.sobek.state='done';g.sobek.timer=3.
                g.update(STEP,0,False,False)
            self.assertEqual(g.state,'win',level)
            expected=level*1000+300;self.assertEqual(g.score,expected)
            g.complete_level();self.assertEqual(g.score,expected)
            g.run_score_handled=True;g.continue_or_restart()
            if level<12:self.assertEqual((g.level_id,g.state),(level+1,'play'))
            else:
                self.assertEqual((g.level_id,g.state,g.world_journey.target),(12,'travel',3))
                g.finish_world_journey();self.assertEqual((g.level_id,g.state),(13,'play'))

    def test_hotseat_atlas_and_new_level_saves_keep_both_runs(self):
        g=self.g;g.start_players(2);g.start_level(8);g.enter_sobek();g.state='win';g.continue_or_restart();g.finish_world_journey()
        self.assertEqual((g.level_id,g.hotseat.active),(9,0))
        document=json.loads(json.dumps(capture(g)));restore(g,document)
        self.assertEqual(json.loads(json.dumps(capture(g))),document)
        g.lives=2;g.finish_death()
        self.assertEqual((g.hotseat.active,g.level_id,g.state),(1,1,'handoff'))

    def test_codes_scores_and_invalid_future_level(self):
        g=self.g
        for level in LEVELS:
            g.menu.code='';self.assertTrue(g.menu.feed_code(f'LV{level:02}',g.time));self.assertEqual(g.menu.code_level,level)
            g.high_scores.submit('ABC',level*100,level,'game_over',f'{level:032x}')
        g.start_level(12);data=capture(g);data['level']=LAST_LEVEL+1
        with self.assertRaises(ValueError):validate(data)
        data=capture(g);data['medallions']['claimed']=[LAST_LEVEL+1]
        with self.assertRaises(ValueError):validate(data)

    def test_parallax_variants_are_resident_and_follow_absolute_camera(self):
        art=self.g.bavaria_art
        for level in (9,10):
            # The non-repeating castle panorama covers the final camera crop as well as the start.
            end=(CONFIGS[level].LENGTH-1280)*1.5*.08+400+1920
            self.assertGreaterEqual(art.far[level].get_width(),end)
        for _level,layers in art.layers.items():
            for layer in layers:
                self.assertEqual(len(layer.images),3)
                for tile in (0,1,2,3,2,1,0,-1):
                    target=Mock();target.get_width.return_value=1920
                    layer.draw(target,tile*layer.image.get_width()*25/layer.numerator)
                    self.assertIs(target.blit.call_args_list[0].args[0],layer.images[tile%3])
                for image in layer.images:self.assertTrue(any(image is resident for resident in art.images))

    def test_horizontal_blade_hazards_render_their_visible_warning(self):
        g=self.g
        for level in (9,10,11):
            g.start_level(level);support=next(p for p in g.platforms if p.spiked)
            with patch.object(g.bavaria_art,'platform'),patch.object(g.spike_sprites,'draw') as blades:
                g.platform(support,support.x)
                blades.assert_called_once_with(g.canvas,support,support.x)

    def test_bridge_water_uses_interpolated_level_time_and_freezes_during_pause(self):
        g=self.g;g.start_level(9);g.state='play'
        g.hero=Hero(4600,620);g.hero.grounded=True;g.cam=g.prev_cam=4000
        g.previous_elapsed=.7;g.elapsed=.75
        with patch.object(g.bavaria_art,'water',wraps=g.bavaria_art.water) as water:
            g.draw(.5,present=False)
            self.assertAlmostEqual(water.call_args.args[-1],.725)
            g.state='pause';before=g.elapsed
            # The real frame loop owns pause scheduling; update() is a physics step.
            with patch.object(g,'close'),patch.object(g.pacer,'wait'):
                g.run(frames=2)
            self.assertEqual(g.elapsed,before)
            self.assertEqual(water.call_args.args[-1],before)

    def test_knight_has_all_motion_phases_and_separate_resident_art(self):
        g=self.g
        self.assertIsNot(g.knight_sprites.atlas,g.hoplite_sprites.atlas)
        self.assertEqual({name:len(poses) for name,poses in g.knight_sprites.clips.items()},
                         dict(walk=16,run=16,turn=8,attack=8,death=12))
        for poses in g.knight_sprites.clips.values():
            for pose in poses:
                self.assertTrue(pose.atlas.subsurface(pose.areas[0]).get_bounding_rect(min_alpha=64).w)
