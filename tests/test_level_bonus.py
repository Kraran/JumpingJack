import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch,call
from jumpingjack.level_bonus import sample
from jumpingjack.main import Game
from jumpingjack.savegame import capture
from jumpingjack.balance import CYCLE_MULTIPLIER_CAP,cycle_multiplier


class BonusTimingTests(unittest.TestCase):
    def test_cycle_scales_points_without_speeding_up_life_count(self):
        for elapsed in (0,.5,.9,1.05,1.4,2.2,4):
            base=sample(elapsed,3)
            for cycle in (2,3,4,25):
                view=sample(elapsed,3,cycle)
                self.assertEqual(view.points,base.points*cycle)
                self.assertEqual((view.remaining,view.counted,view.progress,view.flying),
                                 (base.remaining,base.counted,base.progress,base.flying))
    def test_count_is_time_based_monotonic_and_bounded(self):
        for lives in (0,1,3,4,99):
            for hz in (30,60,75,144,240):
                last=0
                for frame in range(hz*4+1):
                    view=sample(frame/hz,lives)
                    self.assertLessEqual(last,view.points);self.assertLessEqual(view.points,lives*100)
                    self.assertEqual(view.remaining+view.counted,lives)
                    self.assertGreaterEqual(view.remaining,0)
                    last=view.points
                self.assertEqual((view.points,view.remaining),(lives*100,0))
        self.assertFalse(sample(.49,3).flying)
        self.assertEqual(sample(.5+.55,3).counted,1)
        self.assertEqual(sample(.5+1.1,3).counted,2)


class BonusGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()

    def test_all_levels_count_without_changing_real_lives_or_score(self):
        g=self.g
        for level in (1,2,3,4):
            g.new_game();g.start_level(level);g.time=10.;g.award_points(40);g.complete_level()
            before=capture(g);score=g.score
            for elapsed in (0,.6,.9,1.4,2.15,4):
                g.time=10+elapsed
                with patch.object(g.results_art,'number',wraps=g.results_art.number) as number:g.draw_victory()
                values=[call.args[1] for call in number.call_args_list]
                points=sample(elapsed*2,3).points
                self.assertIn(f'+{points}' if level%4==0 else f'3 × 100 = +{points}',values)
                self.assertEqual(capture(g),before);self.assertEqual(g.lives,3)
            self.assertGreaterEqual(values.count(f'{score:,}'.replace(',',' ')),2)

    def test_skipping_and_duplicate_completion_keep_the_full_bonus(self):
        g=self.g;g.new_game();g.time=5.;g.complete_level()
        g.time=6.;g.complete_level()
        self.assertEqual(g.victory_started,5.);self.assertEqual(g.score,1300)
        g.continue_or_restart()
        self.assertEqual((g.level_id,g.score,g.lives),(2,1300,3))
        self.assertIsNone(g.victory_started)

    def test_cycle_bonus_is_scaled_in_summary_and_animated_hud(self):
        g=self.g;g.new_game();g.cycle=3;g.time=10;g.award_points(40);g.complete_level();score=g.score
        self.assertEqual(score,(40+1000+300)*3)
        for elapsed in (0,.9,1.4,4):
            g.time=10+elapsed;bonus=sample(elapsed*2,3,3)
            with patch.object(g.results_art,'number',wraps=g.results_art.number) as number:g.draw_victory()
            values=[call.args[1] for call in number.call_args_list]
            self.assertIn(f'3 × 300 = +{bonus.points}',values)
            fraction=1-(1-min(1.,elapsed/1.25))**3
            result_score=round((score-900)*fraction)+bonus.points
            self.assertGreaterEqual(values.count(f'{result_score:,}'.replace(',',' ')),2)
            shown=score-(900-sample(elapsed,3,3).points)
            with patch.object(g,'text') as text:g.hud()
            labels=[call.args[0] for call in text.call_args_list];start=labels.index('SCORE  ')+1
            self.assertEqual(labels[start:start+len(str(shown))],list(str(shown)))
            self.assertEqual((g.score,g.lives),(score,3))

    def test_capped_cycle_bonus_uses_the_multiplier_cap_on_screen(self):
        g=self.g
        for cycle in (11,20,25):
            with self.subTest(cycle=cycle):
                factor=cycle_multiplier(cycle);self.assertEqual(factor,CYCLE_MULTIPLIER_CAP)
                g.new_game();g.cycle=cycle;g.time=10;g.award_points(40);g.complete_level();score=g.score
                self.assertEqual(score,(40+1000+300)*factor)
                elapsed=1.4;bonus=sample(elapsed*2,3,factor);shown=score-(300*factor-bonus.points)
                g.time=10+elapsed
                with patch.object(g.results_art,'number',wraps=g.results_art.number) as number:g.draw_victory()
                values=[call.args[1] for call in number.call_args_list]
                self.assertIn(f'3 × {100*factor} = +{bonus.points}',values)
                self.assertIn(f'{shown:,}'.replace(',',' '),values)
                self.assertEqual((g.score,g.cycle),(score,cycle))

    def test_each_counted_life_sounds_once_even_after_repeated_draws(self):
        g=self.g;g.new_game();g.time=10.;g.complete_level()
        with patch.object(g,'sound') as sound:
            for elapsed in (0,.5,1.05,1.05,1.6,1.6,2.15,4,4):
                g.time=10+elapsed;g.draw_victory()
            self.assertEqual(sound.call_args_list,[call('life')]*3)
        self.assertEqual((g.lives,g.score),(3,1300))
        g.continue_or_restart();self.assertEqual(g.victory_lives_sounded,0)

    def test_muted_counter_does_not_replay_past_lives_on_unmute(self):
        g=self.g;g.new_game();g.time=0.;g.complete_level();g.sound_on=False
        with patch.object(g.spatial_audio,'play') as play:
            g.time=.8;g.draw_victory();play.assert_not_called()
            g.sound_on=True;g.draw_victory();play.assert_not_called()
            g.time=1.075;g.draw_victory();play.assert_called_once()

    def test_victory_music_uses_pause_gain_and_respects_music_setting(self):
        g=self.g;g.new_game();g.music_ready=True;g.settings.music=True
        g.settings.music_volume=60
        with patch.object(g.menu_music,'update') as update:
            for level in range(1,9):
                g.start_level(level);g.complete_level();g.sync_menu_music()
                self.assertTrue(update.call_args.args[0])
                self.assertAlmostEqual(update.call_args.kwargs['volume'],.6*.7)
            g.settings.music=False;g.sync_menu_music()
            self.assertFalse(update.call_args.args[0])
            g.settings.music=True;g.state='title';g.sync_menu_music()
            self.assertAlmostEqual(update.call_args.kwargs['volume'],.6)
            g.state='play';g.sync_menu_music();self.assertFalse(update.call_args.args[0])

    def test_game_over_music_matches_pause_and_honors_mute(self):
        g=self.g;g.new_game();g.music_ready=True;g.settings.music=True
        g.settings.music_volume=45
        with patch.object(g.menu_music,'update') as update:
            g.state='pause';g.sync_menu_music();pause_gain=update.call_args.kwargs['volume']
            g.state='game_over';g.sync_menu_music()
            self.assertTrue(update.call_args.args[0])
            self.assertEqual(update.call_args.kwargs['volume'],pause_gain)
            self.assertAlmostEqual(pause_gain,.45*.7)
            g.settings.music=False;g.sync_menu_music();self.assertFalse(update.call_args.args[0])
            g.settings.music=True;g.state='play';g.sync_menu_music()
            self.assertFalse(update.call_args.args[0])
