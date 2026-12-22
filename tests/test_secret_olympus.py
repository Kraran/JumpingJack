"""Olympus geometry, finite resources and independent round-trip state."""
import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import json
import tempfile
import unittest
from pathlib import Path
from jumpingjack.main import Game,Hero,Platform,STEP
from jumpingjack import secret_olympus_level as olympus
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.localization import CODES
from jumpingjack.secret_olympus_catalog import LABELS
from tools.audit_balance import crossing,jump_windows


def document(game):return json.loads(json.dumps(capture(game)))


class OlympusGeometry(unittest.TestCase):
    def test_population_resources_and_supported_patrols(self):
        platforms,gems=olympus.build(Platform)
        self.assertEqual(len(olympus.MEDALLIONS),3)
        self.assertEqual(len(olympus.HOPLITES),24);self.assertEqual(len(olympus.GYROSPHERES),3)
        self.assertEqual(olympus.CHECKPOINTS+olympus.SCORPIONS+olympus.VULTURES+
                         olympus.BEETLES+olympus.CROCODILES,())
        self.assertEqual(len(olympus.VASES),12)
        self.assertGreater(len(gems)*10,27*30)
        self.assertEqual(set(CODES),set(LABELS))
        for x,left,right,a,b,y,_face in olympus.HOPLITES:
            self.assertTrue(a+32<=left<=x<=right<=b-32)
            self.assertTrue(any(p.x==a and p.x+p.w==b and p.y==y for p in platforms))

    def test_every_gap_and_medal_route_without_energy(self):
        platforms,_=olympus.build(Platform);floors=[p for p in platforms if p.ground]
        for source,target in zip(floors,floors[1:]):
            self.assertTrue(crossing(platforms,source,target,8)['valid'],(source.x,target.x))
        for (start,path),medal in zip(olympus.MEDAL_ROUTES,olympus.MEDALLIONS):
            source=next(p for p in floors if p.x==start)
            for x in path:
                target=next(p for p in platforms if p.x==x and not p.ground)
                self.assertTrue(jump_windows(platforms,source,target,8)['valid'],(source.x,target.x))
                source=target
            self.assertEqual(source.w,100);self.assertTrue(source.x<medal[0]<source.x+source.w)


class OlympusIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary=tempfile.TemporaryDirectory(prefix='jj-olympus-test-')
        root=Path(cls.temporary.name)
        cls.g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')

    @classmethod
    def tearDownClass(cls):cls.g.close();cls.temporary.cleanup()

    def setUp(self):self.g.new_game();self.g.start_level(8);self.g.state='play'

    def enter(self):
        g=self.g;g.cam_y=g.prev_cam_y=-180
        g.hero=Hero(10550,0);g.hero.grounded=True
        for tick in range(90):
            g.update(STEP,0,False,tick==0)
            if g.in_secret_olympus:break
        self.assertTrue(g.in_secret_olympus)

    def test_real_upward_entry_finite_energy_and_no_checkpoints(self):
        g=self.g;lives=g.lives;g.energy.value=0;self.enter()
        self.assertEqual((g.lives,g.energy.value,g.level_id),(lives,0,8))
        self.assertEqual((g.cam_y,g.prev_cam_y),(0,0))
        self.assertEqual((g.hero.x,g.hero.y),olympus.START)
        self.assertEqual((len(g.hoplites),len(g.gyrospheres)),(24,3))
        self.assertEqual(g.obelisks,[]);self.assertIsNone(g.obelisk)
        self.assertEqual(g.checkpoint,olympus.START);self.assertFalse(g.can_save())
        validate(document(g))

    def test_fall_after_hades_returns_without_life_loss_and_closes_access(self):
        g=self.g;g.taken={0,42};g.level_stats['shards']=2;g.elapsed=7
        parent_checkpoint=g.checkpoint;self.enter();lives=g.lives
        from jumpingjack.level_results import empty_cycle_stats
        g.secret_hades=dict(active=False,stage=4,collected=[],banked=empty_cycle_stats(),
                           parent=None,return_to=[1500.,620.],completed=True)
        g.award_points(300);g.energy.value=17;g.level_stats['kills']=3
        g.hero=Hero(1700,621);g.hero.vy=220;g.hero.grounded=False
        g.update(STEP,0,False,False)
        self.assertFalse(g.in_secret_olympus);self.assertEqual(g.lives,lives)
        self.assertEqual(g.taken,{0,42});self.assertEqual(g.checkpoint,parent_checkpoint)
        self.assertEqual(g.energy.value,17);self.assertEqual(g.level_stats['kills'],3)
        self.assertEqual((g.hero.x,g.hero.y),olympus.RETURN)
        self.assertFalse(g.enter_secret_olympus())
        self.assertFalse(any((p.x,p.y,p.w)==(10440,0,240) for p in g.platforms))
        data=document(g);restore(g,data);self.assertEqual(document(g),data)
        g.restart_level();self.assertFalse(g.enter_secret_olympus())
        self.assertFalse(any((p.x,p.y,p.w)==(10440,0,240) for p in g.platforms))
        g.start_level(8);self.assertTrue(g.enter_secret_olympus())

    def test_finish_three_unique_medals_and_parent_medal_still_available(self):
        g=self.g;self.enter();lives=g.lives
        for anchor in olympus.MEDALLIONS:
            g.hero=Hero(anchor[0],190);g.collect_secret_medallions();g.collect_secret_medallions()
        self.assertEqual(g.secret_olympus['collected'],[0,1,2]);self.assertEqual(g.lives,lives+1)
        score=g.score;g.hero=Hero(olympus.EXIT_X,620);g.hero.grounded=True
        g.update(STEP,0,False,False)
        self.assertFalse(g.in_secret_olympus);self.assertEqual(g.score,score)
        self.assertEqual(g.secret_olympus['collected'],[0,1,2])
        self.assertTrue(g.medallions.available(8));self.assertFalse(g.level_bonus_awarded)
        validate(document(g))

    def test_enemy_death_keeps_progress_and_restarts_at_entrance(self):
        g=self.g;self.enter();g.hero=Hero(2820,190);g.collect_secret_medallions()
        g.hoplites[0].ignite();lives=g.lives;g.kill_hero(hoplite=g.hoplites[1])
        for _ in range(1000):
            g.update(STEP,0,False,False)
            if not g.hero_death.active and not g.resurrection.active:break
        self.assertTrue(g.in_secret_olympus);self.assertEqual(g.lives,lives-1)
        self.assertEqual(g.secret_olympus['collected'],[0]);self.assertFalse(g.hoplites[0].alive)
        self.assertEqual((g.hero.x,g.hero.y),olympus.START)
        self.assertEqual(g.cam_y,0);validate(document(g))

    def test_waterfall_is_quiet_positioned_unique_and_stops_when_away_or_paused(self):
        from unittest.mock import Mock
        g=self.g;self.enter();g.sound_on=True;g.settings.sound_volume=70;g.apply_sound_volume()
        g.update_sound_positions();self.assertIsNone(g.waterfall_channel)
        g.cam=5000;g.hero.x=5520
        source=g.waterfall_audio_source();self.assertIsNotNone(source)
        self.assertAlmostEqual(source.x-g.cam,g.secret_olympus_art.water.sound_x/1.5-g.cam*.48)
        self.assertEqual((source.strength,source.reach),(.18,1000))
        g.update_sound_positions();channel=g.waterfall_channel
        self.assertIsNotNone(channel);self.assertIs(channel.get_sound(),g.sounds['cave_waterfall'])
        for _ in range(10):g.update_sound_positions();self.assertIs(g.waterfall_channel,channel)
        probe=Mock();g.hero.x=source.x
        g.spatial_audio._position(probe,g.waterfall_audio_source,g.hero.x,True)
        near=sum(probe.set_volume.call_args.args)
        g.hero.x=source.x+500
        g.spatial_audio._position(probe,g.waterfall_audio_source,g.hero.x,True)
        left,right=probe.set_volume.call_args.args
        self.assertLess(left+right,near);self.assertGreater(left,right)
        g.hero.x=source.x-500
        g.spatial_audio._position(probe,g.waterfall_audio_source,g.hero.x,True)
        left,right=probe.set_volume.call_args.args;self.assertGreater(right,left)
        g.hero.x=source.x+1001;g.update_sound_positions()
        self.assertIsNone(g.waterfall_channel);self.assertFalse(channel.get_busy())
        g.hero.x=source.x
        for state in ('pause','save_slots','game_over'):
            g.state='play';g.update_sound_positions();channel=g.waterfall_channel
            self.assertIsNotNone(channel)
            g.state=state;g.update_sound_positions()
            self.assertIsNone(g.waterfall_channel);self.assertFalse(channel.get_busy())
        g.state='play';g.timeline.mode=-1;g.update_sound_positions();self.assertIsNone(g.waterfall_channel)
        g.timeline.mode=0;g.update_sound_positions();self.assertIsNotNone(g.waterfall_channel)
        g.sound_on=False;g.update_sound_positions();self.assertIsNone(g.waterfall_channel)
        g.sound_on=True;g.settings.sound_volume=0;g.update_sound_positions();self.assertIsNone(g.waterfall_channel)
        g.settings.sound_volume=70;g.update_sound_positions();channel=g.waterfall_channel
        g.leave_secret_excursion();self.assertFalse(channel.get_busy())
        g.update_sound_positions();self.assertIsNone(g.waterfall_channel)

    def test_snapshot_hotseat_rewind_and_gameover_are_independent(self):
        g=self.g;g.new_game(2);g.start_level(8);g.state='play';self.enter()
        g.secret_olympus['collected']=[1];g.hoplites[0].ignite()
        data=document(g);restore(g,data);self.assertEqual(document(g),data)
        g.hotseat.next_turn(g);self.assertIsNone(g.secret_olympus)
        g.hotseat.next_turn(g);self.assertTrue(g.in_secret_olympus)
        self.assertEqual(g.secret_olympus['collected'],[1]);self.assertFalse(g.hoplites[0].alive)
        g.state='play';g.timeline.clear(g);g.timeline.record(g,.04);g.hero.x+=40;g.timeline.record(g,.04)
        g.timeline.rewind(g,.04);self.assertEqual(g.hero.x,data['hero']['x'])
        g.hotseat=None;g.lives=1;g.kill_hero(hoplite=g.hoplites[1])
        for _ in range(1000):
            g.update(STEP,0,False,False)
            if g.state=='game_over':break
        self.assertEqual(g.state,'game_over');self.assertEqual(g.lives,0)

    def test_invalid_nested_or_cross_level_parent_is_rejected(self):
        self.enter();data=document(self.g)
        for key,value in (('level',3),('cycle',2)):
            bad=copy.deepcopy(data);bad['secret_olympus']['parent'][key]=value
            with self.assertRaises(ValueError):validate(bad)
        bad=copy.deepcopy(data);bad['secret_olympus']['parent']['secret_olympus']=bad['secret_olympus']
        with self.assertRaises(ValueError):validate(bad)


if __name__=='__main__':unittest.main()
