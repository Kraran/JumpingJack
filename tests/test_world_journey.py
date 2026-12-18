import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
import math
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.world_journey import DESTINATIONS,WorldJourney,project,route,INTRO,TRACE,ZOOM,DURATION
from jumpingjack.world_atlas import MAP_SIZE
from jumpingjack.gamepad import PadSnapshot
from jumpingjack.savegame import capture,restore


class JourneyGeometryTests(unittest.TestCase):
    def test_egypt_intro_zooms_without_a_route_phase(self):
        travel=WorldJourney();travel.begin_intro()
        self.assertTrue(travel.introducing);self.assertEqual((travel.source,travel.target),(0,0))
        travel.update(INTRO+ZOOM/2);self.assertAlmostEqual(travel.zoom_progress,.5)
        self.assertTrue(travel.update(100));self.assertEqual(travel.elapsed,INTRO+ZOOM+1.15)

    def test_exact_geographic_anchors_and_routes_keep_coasts_in_their_correct_regions(self):
        points=[project(d.longitude,d.latitude) for d in DESTINATIONS]
        self.assertLess(points[4][0],points[3][0]);self.assertLess(points[3][0],points[2][0])
        self.assertLess(points[2][0],points[1][0]);self.assertLess(points[1][0],points[0][0])
        self.assertLess(points[2][1],points[3][1]);self.assertLess(points[3][1],points[1][1])
        self.assertLess(points[1][1],points[4][1]);self.assertLess(points[4][1],points[0][1])
        for source in range(4):
            path=route(source,source+1)
            for a,b in zip(path[0],points[source]):self.assertAlmostEqual(a,b)
            for a,b in zip(path[-1],points[source+1]):self.assertAlmostEqual(a,b)
            self.assertLess(max(abs(b[0]-a[0]) for a,b in zip(path,path[1:])),.01)

    def test_route_finishes_before_zoom_and_timing_is_refresh_independent(self):
        for rate in (30,60,120,144,240):
            travel=WorldJourney();travel.begin(0,1)
            for _ in range(round(rate*INTRO)):travel.update(1/rate)
            self.assertEqual(travel.zoom_progress,0)
            travel.elapsed=INTRO+TRACE
            self.assertEqual(travel.progress,1);self.assertEqual(travel.zoom_progress,0)
            travel.elapsed=0
            for _ in range(math.ceil(rate*DURATION)):finished=travel.update(1/rate)
            self.assertTrue(finished);self.assertEqual(travel.zoom_progress,1)
            camera=pg.Rect(*(round(n) for n in travel.camera(MAP_SIZE)))
            self.assertTrue(pg.Rect(0,0,*MAP_SIZE).contains(camera))
            point=project(DESTINATIONS[1].longitude,DESTINATIONS[1].latitude)
            self.assertLess(abs((point[0]*MAP_SIZE[0]-camera.x)/camera.w-.5),.003)
        for source,target in ((0,2),(-1,0),(4,5)):
            with self.assertRaises(ValueError):WorldJourney().begin(source,target)


class JourneyGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        g=self.g;g.new_game();g.start_level(4);g.score=1234;g.lives=2;g.energy.value=17;g.elapsed=45
        g.medallions.collect(4);g.enter_sobek();g.state='win';g.pad=PadSnapshot()

    def test_world_boundary_freezes_run_then_loads_greece_preserving_progress_once(self):
        g=self.g;before=json.loads(json.dumps(capture(g)))
        g.continue_or_restart();self.assertEqual((g.state,g.level_id),('travel',4))
        g.continue_or_restart();g.draw(1,present=False)
        self.assertEqual(json.loads(json.dumps(capture(g))),before)
        g.finish_world_journey();g.finish_world_journey()
        self.assertEqual((g.state,g.level_id,g.lives,g.score,g.energy.value),('play',5,2,1234,17))
        self.assertEqual(g.run_totals['elapsed'],45);self.assertEqual(g.medallions.claimed_levels,{4})
        restored=capture(g);restore(g,restored);self.assertEqual(g.level_id,5)

    def test_same_world_continues_normally_and_final_world_restarts(self):
        g=self.g
        for level in (1,2,3,5,6,7):
            g.start_level(level);g.state='win';g.continue_or_restart()
            self.assertEqual((g.state,g.level_id),('play',level+1))
        g.start_level(20);g.enter_sobek();g.state='win';g.run_score_handled=True;g.continue_or_restart()
        self.assertTrue(g.cycle_finale);g.continue_or_restart()
        self.assertEqual((g.state,g.level_id),('travel',1))
        self.assertTrue(g.world_journey.introducing)

    def test_new_game_intro_keeps_level_one_pristine_and_does_not_repeat(self):
        g=self.g;g.start_players(1)
        self.assertEqual((g.state,g.level_id),('travel',1))
        before=capture(g);g.draw(1,present=False)
        g.finish_world_journey();self.assertEqual(capture(g),before)
        self.assertEqual(g.state,'play');self.assertEqual(g.run_totals['elapsed'],0)
        g.enter_menu('pause');g.resume_from_menu();self.assertEqual(g.state,'play')
        g.start_players(2);self.assertEqual(g.state,'handoff')
        g.menu_action('activate');self.assertEqual(g.state,'travel')
        g.finish_world_journey();self.assertEqual((g.state,g.hotseat.active),('play',0))

    def test_pad_skip_ignores_initial_confirm_then_blocks_held_jump(self):
        g=self.g;g.continue_or_restart()
        g.handle_pad(PadSnapshot(confirm_pressed=True,jump_pressed=True,jump_held=True))
        self.assertEqual(g.state,'travel')
        g.world_journey.update(.6);g.handle_pad(PadSnapshot(start_pressed=True))
        self.assertEqual(g.level_id,5);self.assertTrue(g.menu_gameplay_blocked);self.assertFalse(g.pending_jump)

    def test_controller_loss_during_travel_leaves_next_level_paused(self):
        g=self.g;g.continue_or_restart();g.pad=PadSnapshot(connected=True)
        g.handle_pad(PadSnapshot(disconnected=True));g.finish_world_journey()
        self.assertEqual((g.level_id,g.state),(5,'pause'));self.assertTrue(g.controller_lost)

    def test_boss_results_stay_silent_and_music_starts_on_the_map(self):
        g=self.g;g.start_level(4);g.enter_sobek();g.complete_level()
        self.assertEqual(g.state,'win');self.assertTrue(g.menu.results_boss)
        g.music_ready=True;g.settings.music=True
        with patch.object(g.menu_music,'update') as update:
            g.sync_menu_music();self.assertFalse(update.call_args.args[0])
            g.continue_or_restart();self.assertEqual(g.state,'travel')
            self.assertTrue(update.call_args.args[0])

    def test_hotseat_keeps_the_same_player_and_music_uses_pause_volume(self):
        g=self.g;g.start_players(2);g.start_level(4);g.enter_sobek();g.state='win';g.continue_or_restart()
        self.assertEqual(g.hotseat.active,0)
        with patch.object(g.menu_music,'update') as update:
            g.settings.music=True;g.settings.music_volume=80;g.sync_menu_music()
            self.assertTrue(update.call_args.args[0]);self.assertAlmostEqual(update.call_args.kwargs['volume'],.56)
        g.finish_world_journey();self.assertEqual((g.hotseat.active,g.level_id),(0,5))
