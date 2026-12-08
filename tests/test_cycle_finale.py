import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.savegame import SaveSlots,capture,restore,validate
from jumpingjack.localization import CODES,translate
from jumpingjack.level_results_catalog import CYCLE_ROWS,CYCLE_SOURCES


class CycleFinaleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        self.g.new_game();self.g.state='play';self.g.saves=SaveSlots()

    def finish_world(self,cycle=1):
        g=self.g;g.cycle=cycle;g.start_level(20);g.enter_sobek()
        g.sobek.hp=0;g.sobek.state='done';g.complete_level()
        return g

    def test_world_results_then_triumph_then_next_cycle_without_extra_awards(self):
        g=self.finish_world();before=capture(g);g.continue_or_restart()
        self.assertTrue(g.cycle_finale);self.assertEqual((g.level_id,g.cycle,g.state),(20,1,'win'))
        self.assertEqual((g.score,g.lives),(before['score'],before['lives']))
        g.results_action('activate');self.assertTrue(g.cycle_finale);self.assertTrue(g.results_ready())
        g.results_action('activate');self.assertEqual((g.level_id,g.cycle,g.state),(1,2,'travel'))
        self.assertFalse(g.cycle_finale);self.assertEqual(g.score,before['score'])
        self.assertTrue(all(value==0 for value in g.cycle_totals.values()))

    def test_all_twenty_levels_and_five_bosses_are_counted_once(self):
        g=self.g
        for level in range(1,21):
            self.assertEqual(g.level_id,level)
            g.level_stats['kills']=level;g.elapsed=level;g.award_points(10);g.complete_level()
            if level%4==0:
                g.continue_or_restart();g.level_stats['kills']+=2;g.elapsed+=1
                g.sobek.hp=0;g.sobek.state='done';g.complete_level()
            if level<20:g.continue_or_restart();g.finish_world_journey()
        summary=g.cycle_summary();self.assertEqual(summary['kills'],225);self.assertEqual(summary['elapsed'],215)
        self.assertEqual(summary['score'],216200);self.assertEqual(summary['score'],g.score)
        g.continue_or_restart();g.draw_victory();self.assertEqual(g.cycle_summary(),summary)

    def test_saves_resume_at_the_next_presentation_or_the_next_cycle(self):
        g=self.finish_world();g.energy.value=27;g.lives=2;score=g.score
        self.assertTrue(g.save_slot(0));g.new_game();self.assertTrue(g.load_slot(0))
        self.assertTrue(g.cycle_finale);self.assertEqual((g.cycle,g.state),(1,'win'))
        self.assertTrue(g.save_slot(1));g.new_game();self.assertTrue(g.load_slot(1))
        self.assertEqual((g.level_id,g.cycle,g.state,g.score,g.lives,g.energy.value),(1,2,'travel',score,2,27))
        self.assertFalse(g.cycle_finale)

    def test_hotseat_saves_keep_the_other_players_cycle_independent(self):
        g=self.g;g.new_game(2);self.finish_world();g.continue_or_restart();g.save_slot(0)
        g.new_game();g.load_slot(0)
        self.assertEqual((g.hotseat.active,g.cycle),(0,2))
        g.hotseat.next_turn(g);self.assertEqual((g.hotseat.active,g.cycle),(1,1))
        self.assertTrue(all(value==0 for value in g.cycle_totals.values()))

    def test_rewind_restores_cycle_counters_and_leaves_the_presentation(self):
        g=self.g;g.start_level(20);g.enter_sobek();g.state='play'
        g.cycle_totals['kills']=10;g.timeline.clear(g);g.timeline.record(g,.04)
        g.cycle_totals['kills']=12;g.timeline.record(g,.04)
        g.sobek.hp=0;g.sobek.state='done';g.complete_level();g.continue_or_restart()
        self.assertTrue(g.cycle_finale);g.timeline.set_mode(g,-1);g.timeline.rewind(g,1)
        self.assertFalse(g.cycle_finale);self.assertEqual(g.cycle_totals['kills'],10)
        g.timeline.set_mode(g,0)

    def test_keyboard_pointer_and_prepared_rendering(self):
        g=self.finish_world();g.continue_or_restart();g.finish_results_reveal();g.draw_victory()
        before=capture(g)
        with patch('pygame.transform.smoothscale',side_effect=AssertionError('render transform')),\
             patch('pygame.image.load',side_effect=AssertionError('render load')),\
             patch('pygame.font.SysFont',side_effect=AssertionError('render font')):
            for _ in range(5):g.time+=.1;g.draw_victory()
        self.assertEqual(capture(g),before)
        g.menu_key(pg.K_RIGHT);self.assertEqual(g.menu.selected['win'],1)
        g.menu_key(pg.K_RETURN);self.assertEqual(g.state,'save')
        g.menu_key(pg.K_ESCAPE);self.assertTrue(g.cycle_finale)
        self.assertTrue(g.menu.pointer('win',g.menu.rectangles('win')[0].center))
        self.assertEqual(g.menu.selected['win'],0)

    def test_multipliers_keep_the_actual_cap_in_later_cycles(self):
        for cycle,factor in ((1,2),(2,3),(9,10),(10,10),(20,10)):
            g=self.g;g.new_game();self.finish_world(cycle);g.continue_or_restart();g.finish_results_reveal()
            with patch.object(g,'text',wraps=g.text) as labels:g.draw_victory()
            strings=[call.args[0] for call in labels.call_args_list]
            self.assertIn(f'GIZEH · CYCLE {cycle+1} · SCORE ×{factor}',strings)

    def test_catalogs_and_optional_save_fields(self):
        self.assertEqual(set(CYCLE_ROWS),set(CODES))
        for code in CODES:
            for source,localized in zip(CYCLE_SOURCES,CYCLE_ROWS[code]):
                self.assertEqual(translate(source,code),localized)
        data=capture(self.g);del data['cycle_totals'];del data['cycle_finale'];restore(self.g,data)
        self.assertFalse(self.g.cycle_finale)
        for field,value in (('cycle_finale',True),('cycle_finale',1),('cycle_totals',{}),
                            ('cycle_totals',dict(self.g.cycle_totals,kills=-1))):
            bad=copy.deepcopy(capture(self.g));bad[field]=value
            with self.assertRaises(ValueError):validate(bad)
