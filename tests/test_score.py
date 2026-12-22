import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,Hero,STEP,EXIT_MARGIN
from jumpingjack.campaign import LAST_LEVEL,PLAYABLE_LEVELS
from jumpingjack.medallion import position
from jumpingjack.savegame import capture,restore,validate
from support import finish_respawn
from jumpingjack.localization import CODES,translate
from jumpingjack.balance import CYCLE_MULTIPLIER_CAP,cycle_multiplier
from jumpingjack.gyrosphere import Titan


class ScoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        self.g.new_game();self.g.state='play';self.g.invuln=100

    def test_collectibles_award_once_even_at_full_energy(self):
        g=self.g;g.energy.value=100
        x,y=g.gems[0];g.hero=Hero(x,y+28)
        g.update(STEP,0,False,False)
        self.assertEqual((g.score,g.level_score),(10,10))
        g.update(STEP,0,False,False);self.assertEqual(g.score,10)
        x,y=position(g.elapsed,g.medallion_anchor);g.hero=Hero(x,y+28)
        g.update(STEP,0,False,False)
        self.assertEqual((g.score,g.level_score),(510,510))
        g.update(STEP,0,False,False);self.assertEqual(g.score,510)

    def test_cycle_multiplier_applies_once_to_collectibles_and_not_energy(self):
        g=self.g
        for cycle in (1,2,3,4,10,11,17,20,10**6):
            factor=cycle_multiplier(cycle)
            g.new_game();g.state='play';g.invuln=100;g.cycle=cycle;g.energy.value=60
            x,y=g.gems[0];g.hero=Hero(x,y+28);g.update(STEP,0,False,False)
            self.assertEqual((g.score,g.level_score,g.energy.value,g.cycle),(10*factor,10*factor,70,cycle))
            g.update(STEP,0,False,False);self.assertEqual(g.score,10*factor)
            x,y=position(g.elapsed,g.medallion_anchor);g.hero=Hero(x,y+28);g.update(STEP,0,False,False)
            self.assertEqual(g.score,510*factor)

    def test_cycle_score_multiplier_is_capped_on_awards_hud_and_level_bonus(self):
        g=self.g
        for cycle in (3,10,11,20,10**6):
            with self.subTest(cycle=cycle):
                factor=cycle_multiplier(cycle)
                self.assertEqual(factor,min(cycle,CYCLE_MULTIPLIER_CAP))
                g.new_game();g.state='play';g.invuln=100;g.cycle=cycle;g.lives=3
                g.award_points(10);self.assertEqual((g.score,g.level_score,g.cycle),(10*factor,10*factor,cycle))
                g.complete_level();self.assertEqual(g.score,(10+1000+300)*factor)
                with patch.object(g,'text',wraps=g.text) as text:g.hud()
                cycle_digits,factor_digits=[],[]
                for args,_kwargs in text.call_args_list:
                    if len(args)<2:continue
                    label,pos=args[0],args[1]
                    if not (isinstance(label,str) and label.isdigit() and isinstance(pos,tuple) and pos[1]==70):continue
                    (cycle_digits if pos[0]<1110 else factor_digits).append((pos[0],label))
                self.assertEqual(''.join(d for _,d in cycle_digits),str(cycle))
                self.assertEqual(''.join(d for _,d in factor_digits),str(factor))
                with patch.object(g.results_art,'number',wraps=g.results_art.number) as number:g.draw_victory()
                values=[call.args[1] for call in number.call_args_list]
                self.assertTrue(any(str(value).startswith(f'3 × {100*factor} = +') for value in values))

    def test_cycle_multiplier_covers_every_ray_target_and_breakable(self):
        g=self.g
        for cycle in (2,3,4):
            for level in (1,3,5,12,16,20):
                g.new_game();g.cycle=cycle;g.start_level(level);g.solar.elapsed=.2;g.solar.powered=True
                gyro_points = sum(400 if isinstance(orb,Titan) else 200 for orb in g.gyrospheres)
                base=(len(g.beetle_motions)*100+len(g.vultures)*200+len(g.crocodiles)*100+
                      len(g.hoplites)*100+len(g.scorpions)*300+gyro_points+len(g.sharks)*400+len(g.vases)*10)
                with patch.object(g.solar,'bounds',return_value=pg.Rect(-1000,-100000,100000,200000)):
                    g.solar_hits();self.assertEqual((g.score,g.level_score),(base*cycle,base*cycle),(cycle,level))
                    g.solar_hits();self.assertEqual(g.score,base*cycle)

    def test_cycle_bonus_and_next_cycle_never_multiply_the_existing_total(self):
        g=self.g
        for cycle in (1,2,3,4):
            g.new_game();g.cycle=cycle;g.start_level(20);g.enter_sobek();g.score=12345;g.lives=3
            g.award_points(10);g.complete_level();expected=12345+(10+20000+300)*cycle
            g.complete_level();self.assertEqual(g.score,expected)
            g.continue_or_restart();self.assertTrue(g.cycle_finale);g.continue_or_restart()
            self.assertEqual((g.cycle,g.score,g.level_score),(cycle+1,expected,0))
            if g.state=='travel':g.finish_world_journey()
            g.award_points(10);self.assertEqual(g.score,expected+10*(cycle+1))

    def test_saved_and_hotseat_scores_keep_each_players_cycle(self):
        g=self.g;g.new_game(2);g.cycle=2;g.award_points(10)
        g.hotseat.next_turn(g);g.cycle=4;g.award_points(10)
        data=copy.deepcopy(capture(g));validate(data);restore(g,data)
        g.hotseat.next_turn(g);self.assertEqual((g.cycle,g.score),(2,20));g.award_points(100)
        self.assertEqual(g.score,220)
        g.hotseat.next_turn(g);self.assertEqual((g.cycle,g.score),(4,40));g.award_points(100)
        self.assertEqual(g.score,440)

    def test_all_ray_targets_award_exactly_once(self):
        g=self.g
        for level in (1,2,3,4):
            with self.subTest(level=level):
                g.new_game();g.start_level(level);g.solar.elapsed=.2;g.solar.powered=True
                expected=(len(g.beetle_motions)*100+len(g.vultures)*200+
                          len(g.crocodiles)*100+len(g.scorpions)*300+len(g.gyrospheres)*200+len(g.vases)*10)
                with patch.object(g.solar,'bounds',return_value=pg.Rect(-1000,-1000,100000,100000)):
                    g.solar_hits();self.assertEqual((g.score,g.level_score),(expected,expected))
                    g.solar_hits();self.assertEqual(g.score,expected)
                g.solar.powered=False;g.solar_hits();self.assertEqual(g.score,expected)

    def test_completion_bonus_and_level_transition_do_not_duplicate_points(self):
        g=self.g
        for level in PLAYABLE_LEVELS:
            for lives in (1,3,4):
                g.new_game();g.start_level(level);g.lives=lives;g.award_points(50)
                expected=50+level*1000+lives*100
                g.complete_level();g.complete_level();g.draw_victory()
                self.assertEqual((g.score,g.level_score),(expected,expected))
                g.update(STEP,0,False,False);self.assertEqual(g.score,expected)
                if level==LAST_LEVEL:g.run_score_handled=True
                g.continue_or_restart()
                if level%4==0:
                    self.assertIsNotNone(g.sobek);self.assertEqual(g.score,expected)
                    g.sobek.hp=0;g.sobek.state='done';g.complete_level();g.complete_level()
                    self.assertEqual(g.score,expected);g.continue_or_restart()
                    if level==LAST_LEVEL:self.assertTrue(g.cycle_finale);g.continue_or_restart()
                if g.state=='travel':g.finish_world_journey()
                self.assertEqual(g.level_score,0)
                self.assertEqual(g.score,expected)
                self.assertFalse(g.level_bonus_awarded)

    def test_real_level_end_triggers_bonus(self):
        g=self.g;g.hero=Hero(g.world_length+EXIT_MARGIN,620);g.hero.grounded=True
        g.update(STEP,0,False,False)
        self.assertEqual(g.state,'win');self.assertEqual(g.score,1300)

    def test_desert_temple_and_tower_completion_paths_award_their_bonus(self):
        g=self.g
        for level in (2,3,4):
            g.new_game();g.start_level(level);g.state='play';g.invuln=100
            if level==3:
                g.temple_exit.begin(g.hero)
                with patch.object(g.temple_exit,'update',return_value=True):g.update(STEP,0,False,False)
            else:
                path='jumpingjack.desert_level.temple_entered' if level==2 else 'jumpingjack.tower_level.completed'
                with patch(path,return_value=True):g.update(STEP,0,False,False)
            if level==4:
                self.assertEqual(g.state,'win');self.assertTrue(g.level_bonus_awarded)
                self.assertIsNone(g.sobek);g.continue_or_restart()
                self.assertIsNotNone(g.sobek)
                g.sobek.hp=0;g.sobek.state='defeat';g.sobek.timer=3.
                g.update(STEP,0,False,False)
            self.assertEqual(g.state,'win');self.assertTrue(g.level_bonus_awarded)
            self.assertGreaterEqual(g.score,level*1000+300)

    def test_death_save_and_restart_preserve_total_new_game_clears_it(self):
        g=self.g;g.award_points(810);g.kill_hero();finish_respawn(g)
        self.assertEqual((g.score,g.level_score),(810,810))
        data=capture(g);g.new_game();restore(g,data)
        self.assertEqual((g.score,g.level_score),(810,810))
        g.restart_level();self.assertEqual((g.score,g.level_score),(810,0))
        g.new_game();self.assertEqual((g.score,g.level_score),(0,0))

    def test_legacy_saves_start_at_zero_and_invalid_scores_are_rejected(self):
        g=self.g;g.award_points(510);data=capture(g)
        legacy=copy.deepcopy(data)
        for key in ('score','level_score','level_bonus_awarded'):del legacy[key]
        restore(g,legacy);self.assertEqual((g.score,g.level_score),(0,0))
        for key,value in (('score',-1),('score',True),('score',1.5),('score',float('nan')),
                          ('level_score',511),('level_bonus_awarded',1)):
            bad=copy.deepcopy(data);bad[key]=value
            with self.assertRaises(ValueError):validate(bad)
        del data['score']
        with self.assertRaises(ValueError):validate(data)

    def test_hud_and_both_summaries_show_total_without_changing_it(self):
        g=self.g;g.award_points(12340)
        for draw in (g.hud,g.draw_victory,g.draw_game_over):
            with patch.object(g,'text',wraps=g.text) as text,patch.object(g.results_art,'number',wraps=g.results_art.number) as number:draw()
            labels=[call.args[0] for call in text.call_args_list]
            if draw==g.hud:
                self.assertIn('SCORE  ',labels)
                for digit in '12340':self.assertIn(digit,labels)
            elif draw==g.draw_victory:
                self.assertIn('Score total : ',labels)
                self.assertIn('POINTS DU NIVEAU',labels)
                self.assertEqual(sum(call.args[1]=='12 340' for call in number.call_args_list),2)
            else:self.assertTrue(any('SCORE  12 340' in label for label in labels))
            self.assertEqual(g.score,12340)

    def test_score_label_is_localized_without_changing_digits(self):
        for language in CODES:
            label=translate('SCORE  12 340   (+1 300)',language)
            self.assertIn('12 340   (+1 300)',label)
            for source in ('Score total : 12 340','Points du niveau : 1 300'):
                translated=translate(source,language)
                self.assertTrue(translated.endswith(source.split(' : ')[1]))
                if language!='fr':self.assertNotEqual(translated,source)
