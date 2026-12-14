"""Secret excursion geometry, independent progress and real game transitions."""
import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from jumpingjack.main import Game,Hero,Platform,STEP
from jumpingjack import secret_cave_level as cave
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.localization import CODES
from jumpingjack.secret_cave_catalog import LABELS
from tools.audit_balance import crossing,jump_windows


def document(game):return json.loads(json.dumps(capture(game)))


class SecretCaveGeometry(unittest.TestCase):
    def test_only_scorpions_three_optional_medals_and_supported_patrols(self):
        platforms,gems=cave.build(Platform)
        self.assertEqual(len(cave.SCORPIONS),24);self.assertEqual(len(cave.MEDALLIONS),3)
        self.assertEqual(cave.CHECKPOINTS,())
        self.assertEqual(cave.BEETLES+cave.VULTURES+cave.CROCODILES+cave.GYROSPHERES+cave.HOPLITES,())
        self.assertGreaterEqual(len(gems)*10,24*30)
        for x,left,right,y,_face in cave.SCORPIONS:
            self.assertTrue(any(p.x<=left and right<=p.x+p.w and p.y==y for p in platforms))
            self.assertTrue(left<=x<=right)
        for x in cave.CHECKPOINTS:self.assertTrue(any(a<=x-60<b for a,b in cave.FLOORS))
        self.assertEqual(set(LABELS),set(CODES))

    def test_every_required_gap_is_crossable_without_energy(self):
        platforms,_=cave.build(Platform)
        floors=[p for p in platforms if p.kind=='cave_floor']
        for a,b in zip(floors,floors[1:]):self.assertTrue(crossing(platforms,a,b,3)['valid'],(a.x,b.x))

    def test_three_medal_routes_require_multiple_real_jumps(self):
        platforms,_=cave.build(Platform)
        for start,path,medal in ((1840,(2010,2260,2530,2770),cave.MEDALLIONS[0]),
                                 (5390,(6640,6880,7120,7330),cave.MEDALLIONS[1]),
                                 (10940,(11080,11230,11470,11700),cave.MEDALLIONS[2])):
            source=next(p for p in platforms if p.x==start and p.kind=='cave_floor')
            for x in path:
                target=next(p for p in platforms if p.x==x and p.kind=='cave_ledge')
                self.assertTrue(jump_windows(platforms,source,target,3)['valid'],(start,source.x,target.x))
                source=target
            self.assertTrue(source.x<=medal[0]<=source.x+source.w)
            self.assertLessEqual(source.w,100)
            hero=Hero(medal[0],620)
            from jumpingjack.medallion import touches
            self.assertFalse(touches(hero,0,medal))


class SecretCaveIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary=tempfile.TemporaryDirectory(prefix='jj-secret-tests-')
        root=Path(cls.temporary.name)
        cls.g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
    @classmethod
    def tearDownClass(cls):cls.g.close();cls.temporary.cleanup()
    def setUp(self):self.g.new_game();self.g.start_level(3);self.g.state='play'

    def enter(self):
        g=self.g;g.hero=Hero(3620,621);g.hero.vy=220;g.hero.grounded=False
        g.update(STEP,0,False,False)
        self.assertTrue(g.hero_death.active);self.assertEqual(g.hero_death.kind,'secret_pit')
        for _ in range(120):
            if g.in_secret_cave:break
            g.update(STEP,0,False,False)
        self.assertTrue(g.in_secret_cave)

    def test_real_second_pit_enters_only_alive_and_does_not_spend_a_life(self):
        g=self.g;g.energy.value=0;lives=g.lives;self.enter()
        self.assertEqual((g.lives,g.energy.value,g.level_id),(lives,0,3))
        self.assertEqual((len(g.scorpions),len(g.beetle_motions),len(g.vultures),len(g.gyrospheres)),(24,0,0,0))
        self.assertEqual((len(g.crocodiles),len(g.hoplites),len(g.vases)),(0,0,0))
        self.assertFalse(g.can_save())
        g.start_level(3);g.state='play';g.hero=Hero(1810,625);g.hero.grounded=False
        g.update(STEP,0,False,False)
        self.assertFalse(g.in_secret_cave);self.assertTrue(g.hero_death.active)
        g.start_level(3);g.state='play';g.hero=Hero(3620,625);g.hero.grounded=False;g.kill_hero(pit=True)
        g.update(STEP,0,False,False);self.assertFalse(g.in_secret_cave)

    def test_three_medals_are_unique_survive_lives_and_award_normal_extra_life(self):
        g=self.g;self.enter();lives=g.lives
        for index,(x,_y) in enumerate(cave.MEDALLIONS):
            g.hero=Hero(x,190);g.collect_secret_medallions();g.collect_secret_medallions()
            self.assertEqual(len(g.secret_cave['collected']),index+1)
        self.assertEqual(g.secret_cave['collected'],[0,1,2])
        self.assertEqual((g.lives,g.medallions.count,g.level_stats['medallions']),(lives+1,0,3))
        score=g.score;g.respawn_hero();g.collect_secret_medallions();self.assertEqual(g.score,score)
        self.assertEqual(g.secret_cave['collected'],[0,1,2])
        self.assertNotIn(3,g.medallions.claimed_levels)

    def test_first_arrival_falls_from_ceiling_but_restart_stays_on_floor(self):
        g=self.g;lives=g.lives;self.enter()
        self.assertFalse(g.hero.grounded);self.assertLess(g.hero.y,0)
        self.assertGreater(g.hero.vy,0);self.assertEqual(g.hero_animation.state,'fall')
        self.assertEqual(g.checkpoint,cave.START)
        for _ in range(30):g.update(STEP,0,False,False)
        self.assertFalse(g.hero.grounded);self.assertGreater(g.hero.y,0)
        data=document(g);validate(data);restore(g,data)
        self.assertFalse(g.hero.grounded);self.assertEqual(g.hero.y,data['hero']['y'])
        for _ in range(180):
            g.update(STEP,0,False,False)
            if g.hero.grounded:break
        self.assertTrue(g.hero.grounded);self.assertEqual(g.hero.y,620)
        self.assertEqual(g.lives,lives)
        g.restart_level();self.assertTrue(g.hero.grounded)
        self.assertEqual((g.hero.x,g.hero.y),cave.START)

    def test_descent_is_silent_and_snapshot_can_resume_the_animation(self):
        g=self.g;lives=g.lives;deaths=g.deaths
        g.hero=Hero(3620,625);g.hero.vy=220;g.hero.grounded=False
        with patch.object(g,'sound') as sound:
            g.update(STEP,0,False,False)
            self.assertFalse(g.in_secret_cave);self.assertEqual(g.hero_death.kind,'secret_pit')
            for _ in range(12):g.update(STEP,0,False,False)
            self.assertGreater(g.hero.y,650)
            data=document(g);validate(data);restore(g,data);self.assertEqual(document(g),data)
            for _ in range(90):
                g.update(STEP,0,False,False)
                if g.in_secret_cave:break
            self.assertTrue(g.in_secret_cave)
            self.assertNotIn('pit_death',[call.args[0] for call in sound.call_args_list])
        self.assertEqual((g.lives,g.deaths),(lives,deaths))

    def test_return_stones_are_solid_and_survive_restore_restart_and_hotseat(self):
        g=self.g;self.enter();g.leave_secret_cave()
        self.assertTrue(g.secret_entry_sealed)
        self.assertEqual(sum(p.kind=='secret_rubble' for p in g.platforms),1)
        g.hero=Hero(3620,590);g.hero.vy=150
        for _ in range(30):g.update(STEP,0,False,False)
        self.assertTrue(g.hero.grounded);self.assertAlmostEqual(g.hero.y,620)
        self.assertFalse(g.hero_death.active)
        data=document(g);validate(data);restore(g,data)
        self.assertTrue(g.secret_entry_sealed);self.assertTrue(g.hero.grounded)
        g.restart_level();self.assertEqual(sum(p.kind=='secret_rubble' for p in g.platforms),1)
        g.new_game(2);g.start_level(3);g.state='play';self.enter();g.leave_secret_cave()
        g.hotseat.next_turn(g);self.assertFalse(g.secret_entry_sealed)
        g.hotseat.next_turn(g);self.assertTrue(g.secret_entry_sealed)
        self.assertEqual(sum(p.kind=='secret_rubble' for p in g.platforms),1)
        g.start_level(3);self.assertFalse(g.secret_entry_sealed)
        self.assertFalse(any(p.kind=='secret_rubble' for p in g.platforms))

    def test_return_restores_temple_objects_and_merges_only_earned_progress(self):
        g=self.g;g.taken={0,1};g.dead_beetles={0};g.level_stats['shards']=2
        g.score=g.level_score=20;g.elapsed=7;checkpoint=g.checkpoint
        self.enter();parent=copy.deepcopy(g.secret_cave['parent'])
        g.award_points(300);g.level_stats['kills']=2;g.elapsed=11
        g.hero=Hero(*cave.MEDALLIONS[0]);g.collect_secret_medallions()
        score=g.score;g.energy.value=27
        self.assertTrue(g.leave_secret_cave())
        self.assertFalse(g.in_secret_cave);self.assertEqual(g.secret_cave['collected'],[0])
        self.assertEqual((g.taken,g.dead_beetles,g.checkpoint),({0,1},{0},checkpoint))
        self.assertEqual((g.score,g.level_score,g.energy.value),(score,score,27))
        self.assertAlmostEqual(g.elapsed,parent['elapsed']+11)
        self.assertEqual((g.level_stats['kills'],g.level_stats['medallions']),(2,1))
        self.assertEqual((g.hero.x,g.hero.y),cave.RETURN)
        self.assertFalse(g.leave_secret_cave());self.assertFalse(g.enter_secret_cave())
        self.assertEqual(len(g.timeline.frames),0)
        validate(document(g))

    def test_death_returns_to_cave_start_without_pylons_and_keeps_progress(self):
        g=self.g;self.enter();g.secret_cave['collected']=[0]
        g.scorpions[0].alive=False;g.scorpions[0].state='dead'
        self.assertEqual(g.obelisks,[]);self.assertIsNone(g.obelisk)
        self.assertEqual(g.checkpoint,cave.START);self.assertEqual(g.check_index,0)
        lives=g.lives;g.kill_hero(scorpion=g.scorpions[1])
        for _ in range(900):
            g.update(STEP,0,False,False)
            if not g.hero_death.active and not g.resurrection.active:break
        self.assertTrue(g.in_secret_cave);self.assertEqual(g.lives,lives-1)
        self.assertEqual(g.secret_cave['collected'],[0]);self.assertFalse(g.scorpions[0].alive)
        self.assertEqual((g.hero.x,g.hero.y),g.checkpoint)
        validate(document(g));restore(g,document(g))
        self.assertEqual(g.obelisks,[]);self.assertEqual(g.checkpoint,cave.START)

    def test_waterfall_ambience_is_unique_positioned_and_stops_outside_gameplay(self):
        g=self.g;self.enter();g.sound_on=True;g.settings.sound_volume=70;g.apply_sound_volume()
        self.assertIn('cave_waterfall',g.sounds)
        self.assertAlmostEqual(g.sounds['cave_waterfall'].get_length(),6.4,delta=.01)
        g.update_sound_positions();self.assertIsNone(g.waterfall_channel)
        g.cam=7200;g.hero.x=g.cam+512
        source=g.waterfall_audio_source();self.assertIsNotNone(source)
        self.assertAlmostEqual(source.x-g.cam,g.secret_cave_art.waterfall.sound_x/1.5-g.cam*.24)
        g.solar.powered=True;g.solar.visual_elapsed=.2
        ray=g.sound('solar');g.update_sound_positions();water=g.waterfall_channel
        self.assertIsNotNone(water);self.assertIsNot(water,ray)
        self.assertIs(water.get_sound(),g.cave_sounds['cave_waterfall'])
        for _ in range(10):g.update_sound_positions();self.assertIs(g.waterfall_channel,water)
        self.assertEqual(sum(callable(s) and s==g.waterfall_audio_source for s in g.spatial_audio.active.values()),1)
        for state in ('pause','save_slots','game_over'):
            g.state=state;g.update_sound_positions()
            self.assertIsNone(g.waterfall_channel);self.assertFalse(water.get_busy())
            g.state='play';g.update_sound_positions();water=g.waterfall_channel
            self.assertIsNotNone(water)
        g.sound_on=False;g.update_sound_positions();self.assertIsNone(g.waterfall_channel)
        g.sound_on=True;g.update_sound_positions();self.assertIsNotNone(g.waterfall_channel)
        g.timeline.mode=-1;g.update_sound_positions();self.assertIsNone(g.waterfall_channel)
        g.timeline.mode=0;g.update_sound_positions();self.assertIsNotNone(g.waterfall_channel)
        g.hero.x=source.x+1500;g.update_sound_positions();self.assertIsNone(g.waterfall_channel)
        g.hero.x=source.x;g.update_sound_positions();water=g.waterfall_channel
        g.leave_secret_cave();self.assertFalse(water.get_busy())
        g.update_sound_positions();self.assertIsNone(g.waterfall_channel)

    def test_cave_reverb_is_preloaded_preserves_dry_sounds_and_respects_volume(self):
        from jumpingjack.cave_audio import SOUNDS,ReverbSource
        g=self.g;self.assertEqual(set(g.cave_sounds),set(SOUNDS))
        dry=g.sounds['gem'].get_raw();self.enter();g.sound_on=True
        self.assertGreater(g.cave_sounds['gem'].get_length(),g.sounds['gem'].get_length()+.65)
        self.assertAlmostEqual(g.cave_sounds['cave_waterfall'].get_length(),g.sounds['cave_waterfall'].get_length(),delta=.01)
        with patch.object(g.spatial_audio,'play') as play,\
             patch('pygame.mixer.Sound',side_effect=AssertionError('late audio preparation')):
            g.sound('gem',g.hero.x+200)
            self.assertIs(play.call_args.args[0],g.cave_sounds['gem'])
            self.assertEqual(play.call_args.args[1],g.hero.x+200)
            g.sound('solar');self.assertIsInstance(play.call_args.args[1],ReverbSource)
            g.sound('menu_confirm');self.assertIs(play.call_args.args[0],g.sounds['menu_confirm'])
            g.state='pause';g.sound('gem');self.assertIs(play.call_args.args[0],g.sounds['gem'])
        g.state='play';g.settings.sound_volume=35;g.apply_sound_volume()
        self.assertAlmostEqual(g.cave_sounds['gem'].get_volume(),g.sounds['gem'].get_volume())
        g.leave_secret_cave()
        with patch.object(g.spatial_audio,'play') as play:
            g.sound('gem');self.assertIs(play.call_args.args[0],g.cave_sounds['gem'])
            g.start_level(2);g.sound('gem');self.assertIs(play.call_args.args[0],g.sounds['gem'])
        self.assertEqual(g.sounds['gem'].get_raw(),dry)

    def test_last_life_in_cave_is_final_game_over(self):
        g=self.g;self.enter();g.lives=1;g.kill_hero(pit=True)
        for _ in range(900):
            g.update(STEP,0,False,False)
            if g.state=='game_over':break
        self.assertEqual((g.state,g.lives),('game_over',0))
        self.assertTrue(g.in_secret_cave)
        elapsed=g.elapsed
        for _ in range(30):g.update(STEP,1,True,True,fire=True)
        self.assertEqual(g.elapsed,elapsed)

    def test_secret_snapshot_roundtrip_rejects_recursive_or_foreign_parent(self):
        g=self.g;self.enter();g.secret_cave['collected']=[1]
        data=document(g);validate(data);restore(g,data);self.assertEqual(document(g),data)
        for field,value in (('run_id','0'*32),('level',4),('cycle',2)):
            bad=copy.deepcopy(data);bad['secret_cave']['parent'][field]=value
            with self.assertRaises(ValueError):validate(bad)
        bad=copy.deepcopy(data);bad['secret_cave']['parent']['secret_cave']=copy.deepcopy(data['secret_cave'])
        with self.assertRaises(ValueError):validate(bad)
        g.start_level(3);self.assertNotIn('secret_cave',capture(g))

    def test_hotseat_and_rewind_keep_secret_runs_independent(self):
        g=self.g;g.new_game(2);g.start_level(3);g.state='play';self.enter()
        g.secret_cave['collected']=[0];g.hotseat.next_turn(g)
        self.assertFalse(g.in_secret_cave);self.assertIsNone(g.secret_cave)
        g.hotseat.next_turn(g);self.assertTrue(g.in_secret_cave)
        self.assertEqual(g.secret_cave['collected'],[0]);validate(document(g))
        g.state='play';g.timeline.clear(g);g.timeline.record(g,.04)
        g.hero=Hero(cave.MEDALLIONS[1][0],190);g.collect_secret_medallions();g.timeline.record(g,.04)
        g.timeline.set_mode(g,-1);g.timeline.rewind(g,.05)
        self.assertEqual(g.secret_cave['collected'],[0]);self.assertTrue(g.time_assisted)

    def test_exit_is_optional_and_restart_does_not_duplicate_medals(self):
        g=self.g;self.enter();g.hero=Hero(cave.MEDALLIONS[0][0],190);g.collect_secret_medallions()
        score=g.score;g.restart_level();self.assertEqual(g.score,score)
        self.assertTrue(g.in_secret_cave);self.assertEqual(g.secret_cave['collected'],[0])
        g.hero=Hero(cave.EXIT_X,620);g.hero.grounded=True;g.update(STEP,0,False,False)
        self.assertFalse(g.in_secret_cave);self.assertEqual(g.level_id,3)
        self.assertFalse(g.level_bonus_awarded)

    def test_cave_render_uses_prepared_assets_and_no_temple_fire_or_rims(self):
        g=self.g;self.enter();g.draw(1,present=False)
        with patch.object(g.temple_art,'foreground',side_effect=AssertionError('Temple fire in cave')),\
             patch.object(g.pit_rims,'draw',side_effect=AssertionError('Old temple pit rims')),\
             patch('pygame.image.load',side_effect=AssertionError('late image')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')):
            for camera in (0,4000,8000,11920):g.cam=g.prev_cam=camera;g.draw(1,present=False)


if __name__=='__main__':unittest.main()
