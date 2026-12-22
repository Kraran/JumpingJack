import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from jumpingjack.best_times import BestTimes,centiseconds,clock_text
from jumpingjack.main import Game,STEP
from jumpingjack.savegame import capture,restore


class BestTimesTests(unittest.TestCase):
    def test_rounding_at_minute_boundary(self):
        for seconds,expected in ((0,'00:00.00'),(59.994,'00:59.99'),(59.995,'01:00.00'),(6089.4,'101:29.40')):
            self.assertEqual(clock_text(centiseconds(seconds)),expected)

    def test_atomic_record_ties_difficulties_and_relaunch(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'best-times.json'
            times=BestTimes(path)
            key='normal/level-1'
            times.submit(key,4123,'ÉLISE')
            for value in (4123,4200,0):times.submit(key,value,'JACK')
            self.assertEqual(BestTimes(path).entries[key],dict(cs=4123,player='ÉLISE'))
            times.submit('veteran/level-1',12100,'JACK')
            times.submit(key,4100,'JENNY')
            with patch('jumpingjack.atomic_io.os.replace',side_effect=OSError):
                with self.assertRaises(OSError):times.submit(key,3000,'JACK')
            self.assertEqual(times.entries[key],dict(cs=4100,player='JENNY'))
            self.assertEqual(BestTimes(path).entries,times.entries)


class TimeGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)

    @classmethod
    def tearDownClass(cls):cls.g.close()

    def setUp(self):
        g=self.g
        g.best_times=BestTimes()
        g.new_game(names=['JACK'],difficulties=['normal'])
        g.state='play'

    def test_frozen_on_pause_restore_and_results(self):
        g=self.g
        g.elapsed=123.45
        g.enter_menu('pause')
        g.advance_simulation(.1,0,False,False,False)
        self.assertAlmostEqual(g.timer_seconds(),123.45)
        g.state='play'
        snapshot=capture(g)
        g.elapsed=0
        restore(g,snapshot)
        self.assertAlmostEqual(g.timer_seconds(),123.45)
        g.complete_level()
        self.assertEqual(g.best_times.entries['normal/level-1'],dict(cs=12345,player='JACK'))
        with patch.object(g.best_times,'submit',side_effect=AssertionError('render write')):
            g.update(STEP,0,False,False)
            g.draw_victory()
            g.complete_level()
        self.assertAlmostEqual(g.timer_seconds(),123.45)

    def test_second_player_and_world_record(self):
        g=self.g
        g.new_game(2,['JACK','JENNY'],difficulties=['normal','veteran'])
        g.hotseat.next_turn(g)
        g.start_level(4)
        g.elapsed=72.34
        g.world_totals['elapsed']=100
        g.complete_level()
        self.assertEqual(g.best_times.entries['veteran/level-4'],dict(cs=7234,player='JENNY'))
        g.enter_sobek()
        g.elapsed+=12
        g.sobek.hp=0;g.sobek.state='done'
        g.complete_level()
        self.assertEqual(g.best_times.entries['veteran/world-1'],dict(cs=18434,player='JENNY'))

    def test_side_trip_freezes_parent_clock_through_save_and_return(self):
        g=self.g
        g.start_level(3)
        g.elapsed=45
        g.enter_secret_cave()
        g.elapsed=12
        self.assertIsNone(g.timer_seconds())
        restore(g,capture(g))
        g.leave_secret_cave()
        self.assertEqual(g.timer_seconds(),45)
        restore(g,capture(g))
        g.elapsed+=3
        self.assertEqual(g.timer_seconds(),48)
        g.bank_run_stats()
        self.assertEqual(g.world_totals['elapsed'],48)

    def test_secret_and_campaign_times_are_separate(self):
        g=self.g
        g.start_level(13)
        g.elapsed=10;g.complete_level()
        g.start_sewer(1);g.elapsed=25;g.complete_sewer()
        self.assertEqual(g.best_times.entries['normal/level-13']['cs'],1000)
        self.assertIsNone(g.timer_seconds())
        self.assertEqual(len(g.best_times.entries),1)

    def test_record_feedback_only_for_improvement_and_only_once(self):
        g=self.g
        self.assertIn('new_record',g.sounds)
        with patch.object(g,'sound') as sound:
            for seconds,improved in ((30,False),(31,False),(30,False),(29,True)):
                g.start_level(1);g.state='play';g.elapsed=seconds
                g.complete_level()
                self.assertEqual(g.new_record,improved)
                g.draw_victory();g.finish_results_reveal();g.draw_victory();g.complete_level()
            self.assertEqual(sound.call_args_list.count(unittest.mock.call('new_record')),1)

    def test_secret_boss_clocks_do_not_include_the_approach(self):
        g=self.g
        for boss in ('zeus','hades'):
            g.start_level(8);g.state='play';g.elapsed=27
            g.enter_secret_olympus();g.elapsed=50
            if boss=='zeus':g.enter_secret_zeus()
            else:
                g.enter_hades(stage=4);g.elapsed=72
                self.assertIsNone(g.timer_seconds())
                g.enter_sobek()
            self.assertEqual(g.timer_seconds(),0)
            g.elapsed+=10
            restore(g,capture(g))
            self.assertEqual(g.timer_seconds(),10)
            g.best_times.submit(g.time_key(),1250,'JENNY')
            g.sobek.hp=0;g.sobek.state='done'
            if boss=='zeus':
                g.finish_secret_zeus()
                self.assertIsNone(g.timer_seconds())
                self.assertTrue(g.new_record)
                self.assertEqual(g.secret_victory,'zeus')
                g.continue_or_restart()
                g.leave_secret_excursion()
            else:
                g.complete_hades_stage()
                self.assertTrue(g.new_record)
                self.assertEqual(g.timer_seconds(),10)
                g.continue_hades()
            self.assertEqual(g.best_times.entries['normal/boss-'+boss],dict(cs=1000,player='JACK'))
            self.assertEqual(g.timer_seconds(),27)

    def test_assisted_or_unnamed_runs_do_not_overwrite_records(self):
        g=self.g
        g.elapsed=10
        g.time_assisted=True;g.record_time()
        g.time_assisted=False;g.cheats=['test'];g.record_time()
        g.cheats=[];g.player=None;g.record_time()
        self.assertEqual(g.best_times.entries,{})
