import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,STEP
from jumpingjack.savegame import SaveSlots,capture,restore,validate
from jumpingjack.gamepad import PadSnapshot
from jumpingjack.menu import LABELS
from jumpingjack.level_results_catalog import ROWS,SOURCES,EXTRA,EXTRA_SOURCES
from jumpingjack.localization import CODES,translate
from support import finish_respawn


class ColdStartLoadTests(unittest.TestCase):
    def test_title_load_without_starting_a_new_game(self):
        g=Game(True)
        try:
            self.assertEqual(g.state,'title');self.assertFalse(g.pending_world_intro)
            data=capture(g)
            data.update(score=1300,level_score=1300,level_bonus_awarded=True,between_levels=True)
            g.saves.write(0,data)
            g.menu.selected['title']=LABELS['title'].index('Charger une partie')
            g.handle_pad(PadSnapshot(confirm_pressed=True));self.assertEqual(g.state,'load')
            g.menu.selected['load']=0;g.handle_pad(PadSnapshot(confirm_pressed=True))
            self.assertEqual((g.state,g.level_id,g.score,g.lives),('play',2,1300,3))
            self.assertFalse(g.pending_world_intro);self.assertFalse(g.pending_jump)
            self.assertFalse(g.world_journey.active)
        finally:g.close()


class LevelResultsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        self.g.new_game();self.g.state='play';self.g.saves=SaveSlots()
        self.g.quick_operation=self.g.quick_return=None

    def test_saving_is_only_available_after_completion(self):
        g=self.g
        self.assertNotIn('Sauvegarder',LABELS['pause'])
        for state in ('play','pause','game_over','title','win','save'):
            g.state=state
            self.assertFalse(g.save_slot(0));self.assertEqual(g.saves.read(0).status,'empty')
            g.system_action('quick_save');self.assertEqual(g.saves.read(0).status,'empty')
        g.complete_level();self.assertTrue(g.can_save());self.assertTrue(g.save_slot(0))
        self.assertEqual(g.state,'win');self.assertTrue(g.saves.read(0).data['between_levels'])

    def test_both_choices_and_return_work_with_keyboard_and_pad(self):
        g=self.g;g.complete_level();g.finish_results_reveal();g.menu_key(pg.K_RIGHT);g.menu_key(pg.K_RETURN)
        self.assertEqual(g.state,'save');g.menu_key(pg.K_ESCAPE);self.assertEqual(g.state,'win')
        g.handle_pad(PadSnapshot(menu_axis=-1));self.assertEqual(g.menu.selected['win'],0)
        g.handle_pad(PadSnapshot(confirm_pressed=True));self.assertEqual((g.level_id,g.state),(2,'play'))

    def test_summary_is_frozen_and_has_both_mouse_targets(self):
        g=self.g;g.elapsed=87;g.complete_level();before=capture(g)
        g.draw_victory();g.update(STEP,1,True,True,fire=True)
        self.assertEqual(capture(g),before)
        self.assertTrue(g.menu.pointer('win',g.menu.rectangles('win')[1].center))
        g.finish_results_reveal();g.menu_action('activate');self.assertEqual(g.state,'save')

    def test_results_fonts_are_prepared_before_rendering(self):
        g=self.g;g.complete_level()
        with patch('jumpingjack.main.pg.font.SysFont',side_effect=AssertionError('lazy font')):
            g.draw_victory()

    def test_first_confirmation_finishes_count_then_second_uses_selected_choice(self):
        g=self.g;g.complete_level();score=g.score;lives=g.lives;g.menu.selected['win']=1
        g.results_action('activate');self.assertEqual(g.state,'win');self.assertTrue(g.results_ready())
        self.assertEqual((g.score,g.lives),(score,lives))
        g.results_action('activate');self.assertEqual(g.state,'save')

    def test_render_uses_prepared_art_for_all_worlds_and_both_layouts(self):
        g=self.g
        for level in (1,4,5,8,9,12,13,16,17,20):
            g.start_level(level)
            if level%4==0:g.enter_sobek();g.sobek.hp=0;g.sobek.state='done'
            g.complete_level();g.finish_results_reveal()
            before=capture(g);g.draw(present=False)
            with patch('pygame.transform.smoothscale',side_effect=AssertionError('render transform')),\
                 patch('pygame.image.load',side_effect=AssertionError('render load')),\
                 patch('pygame.font.SysFont',side_effect=AssertionError('render font')):
                g.draw(present=False)
            self.assertEqual(capture(g),before)
            self.assertEqual(g.menu.results_boss,level%4==0)
            for rect in g.menu.rectangles('win'):self.assertTrue(pg.Rect(0,0,1280,720).contains(rect))

    def test_boundary_load_resumes_next_level_without_duplicate_bonus(self):
        g=self.g;g.level_stats.update(shards=12,kills=4);g.energy.value=78;g.complete_level()
        score=g.score;lives=g.lives;run_id=g.run_id
        self.assertTrue(g.save_slot(0));g.new_game();g.load_slot(0)
        self.assertEqual((g.level_id,g.score,g.lives,g.run_id),(2,score,lives,run_id))
        self.assertEqual(g.energy.value,78);self.assertEqual(g.elapsed,0)
        self.assertEqual(g.level_stats,dict(shards=0,medallions=0,kills=0,props=0))
        self.assertEqual((g.world_totals['shards'],g.world_totals['kills']),(12,4))
        self.assertFalse(g.can_save());self.assertEqual(g.state,'play')

    def test_world_and_cycle_boundaries_preserve_transitions(self):
        g=self.g
        for level,target in ((4,5),(8,9),(12,13),(16,17),(20,1)):
            g.new_game();g.start_level(level);g.cycle=3;g.enter_sobek();g.complete_level();score=g.score
            self.assertTrue(g.save_slot(0));self.assertIn(f'Niveau {target:02}',g.menu.slot_text(0)[0])
            g.new_game();g.load_slot(0)
            if level==20:self.assertTrue(g.cycle_finale);g.continue_or_restart()
            self.assertEqual(g.state,'travel')
            g.finish_world_journey();self.assertEqual(g.level_id,target)
            self.assertEqual(g.cycle,4 if level==20 else 3);self.assertEqual(g.score,score)

    def test_stats_survive_death_save_restore_hotseat_and_rewind(self):
        g=self.g;g.new_game(2);g.state='play';g.level_stats['kills']=7
        g.timeline.clear(g);g.timeline.record(g,.04);g.level_stats['kills']=9;g.timeline.record(g,.04)
        g.timeline.set_mode(g,-1);g.timeline.rewind(g,1);self.assertEqual(g.level_stats['kills'],7)
        g.timeline.set_mode(g,0);g.kill_hero();finish_respawn(g)
        self.assertEqual(g.hotseat.active,1);self.assertEqual(g.level_stats['kills'],0)
        g.level_stats['kills']=2;g.complete_level();g.save_slot(0)
        data=g.saves.read(0).data;validate(data);g.new_game();g.load_slot(0)
        self.assertEqual(g.hotseat.active,1);self.assertEqual(g.level_id,2)
        g.hotseat.next_turn(g);self.assertEqual(g.level_id,1);self.assertEqual(g.level_stats['kills'],7)

    def test_each_preboss_boundary_is_a_normal_result_and_load_enters_that_boss(self):
        g=self.g
        from jumpingjack.results_view import next_stage
        for level in (4,8,12,16,20):
            with self.subTest(level=level):
                g.new_game();g.start_level(level);g.state='play';g.complete_level()
                self.assertIsNone(g.sobek);self.assertFalse(g.menu.results_boss)
                self.assertTrue(g.can_save());self.assertIn(g.encounter_class().name,next_stage(g))
                score=g.score;cycle=g.cycle
                self.assertTrue(g.save_slot(0));self.assertIn(f'Niveau {level:02}',g.menu.slot_text(0)[0])
                g.new_game();self.assertTrue(g.load_slot(0))
                self.assertEqual((g.level_id,g.state,g.cycle,g.score),(level,'play',cycle,score))
                self.assertIsNotNone(g.sobek);self.assertFalse(g.can_save())
                self.assertFalse(capture(g)['between_levels'])
                g.sobek.hp=0;g.sobek.state='done';g.complete_level()
                self.assertTrue(g.menu.results_boss);self.assertEqual(g.score,score)
                kills=g.level_stats['kills'];g.complete_level();self.assertEqual(g.level_stats['kills'],kills)

    def test_boss_summary_adds_all_four_levels_and_the_fight_without_duplicate_bonus(self):
        g=self.g
        for world in range(5):
            with self.subTest(world=world):
                g.new_game();g.start_level(world*4+1);g.state='play'
                for stage in range(1,5):
                    g.level_stats.update(shards=stage,medallions=1,kills=stage*2,props=stage)
                    g.elapsed=stage*10;g.deaths=stage-1;g.award_points(40);g.complete_level()
                    g.continue_or_restart()
                self.assertEqual(g.level_id,(world+1)*4);self.assertIsNotNone(g.sobek)
                before=g.score;g.level_stats['shards']+=3;g.level_stats['kills']+=2
                g.elapsed+=7;g.deaths+=1;g.lives=2;g.award_points(300)
                g.sobek.hp=0;g.sobek.state='done';g.complete_level()
                summary=g.results_summary()
                self.assertEqual({key:summary[key] for key in ('shards','medallions','kills','props','elapsed','deaths')},
                                 dict(shards=13,medallions=4,kills=23,props=10,elapsed=107,deaths=7))
                self.assertEqual((summary['score'],g.score),(before+300,before+300))
                self.assertEqual(g.results_bonus_lives(),12)
                g.finish_results_reveal()
                with patch.object(g,'text',wraps=g.text) as labels:g.draw_victory()
                strings=[call.args[0] for call in labels.call_args_list]
                self.assertIn('POINTS DU MONDE',strings)
                self.assertTrue(any(f'MONDE {world+1} TERMINÉ' in value for value in strings))
                g.continue_or_restart()
                if world==4:self.assertTrue(g.cycle_finale);g.continue_or_restart()
                g.finish_world_journey()
                self.assertTrue(all(value==0 for value in g.world_totals.values()))

    def test_world_stats_survive_boss_death_hotseat_save_and_rewind(self):
        g=self.g;g.new_game(2);g.state='play'
        g.level_stats['kills']=7;g.complete_level();g.continue_or_restart()
        self.assertEqual(g.world_totals['kills'],7)
        g.hotseat.next_turn(g);self.assertEqual(g.world_totals['kills'],0)
        g.level_stats['kills']=2;g.complete_level();g.continue_or_restart()
        g.hotseat.next_turn(g);self.assertEqual(g.world_totals['kills'],7)
        g.resume_from_menu()
        g.timeline.clear(g);g.timeline.record(g,.04);g.world_totals['kills']=9;g.timeline.record(g,.04)
        g.timeline.set_mode(g,-1);g.timeline.rewind(g,1);g.timeline.set_mode(g,0)
        self.assertEqual(g.world_totals['kills'],7)
        g.start_level(4);g.complete_level();g.save_slot(0);g.new_game();g.load_slot(0)
        self.assertEqual(g.world_totals['kills'],7)
        g.sobek.hp=5;g.kill_hero();finish_respawn(g)
        g.hotseat.next_turn(g)
        self.assertEqual((g.world_totals['kills'],g.sobek.hp),(7,5))

    def test_world_fields_validate_and_remain_optional_for_existing_slots(self):
        data=capture(self.g);del data['world_totals'];restore(self.g,data)
        self.assertTrue(all(value==0 for value in self.g.world_totals.values()))
        data=capture(self.g)
        for totals in (None,{},dict(data['world_totals'],kills=-1),dict(data['world_totals'],elapsed='bad')):
            bad=copy.deepcopy(data);bad['world_totals']=totals
            with self.assertRaises(ValueError):validate(bad)

    def test_language_change_from_world_results_keeps_the_boss_and_totals(self):
        g=self.g;g.start_level(20);g.enter_sobek();g.sobek.hp=0;g.sobek.state='done';g.complete_level()
        before=capture(g);g.set_language('en');g.draw_victory()
        self.assertEqual(capture(g),before);self.assertTrue(g.menu.results_boss)
        g.set_language('fr');g.draw_victory();self.assertEqual(capture(g),before)

    def test_defeated_enemies_and_props_are_counted_once(self):
        g=self.g;g.start_level(4);g.solar.elapsed=.2;g.solar.powered=True
        count=sum(map(len,(g.beetle_motions,g.vultures,g.crocodiles,g.hoplites,g.scorpions,g.gyrospheres)))
        with patch.object(g.solar,'bounds',return_value=pg.Rect(-10000,-10000,100000,100000)):
            g.solar_hits();g.solar_hits()
        self.assertEqual(g.level_stats['kills'],count);self.assertEqual(g.level_stats['props'],len(g.vases))
        g.enter_sobek();g.sobek.hp=0;g.sobek.state='done';g.complete_level();g.complete_level()
        self.assertEqual(g.level_stats['kills'],count+1)

    def test_failed_write_preserves_previous_slot_and_results(self):
        g=self.g;g.complete_level();g.save_slot(0);previous=copy.deepcopy(g.saves.memory)
        g.enter_menu('save')
        with patch.object(g.saves,'write',side_effect=OSError('full')):self.assertFalse(g.save_slot(0))
        self.assertEqual(g.state,'save');self.assertEqual(g.saves.memory,previous)
        g.menu_action('back');self.assertEqual(g.state,'win');self.assertTrue(g.can_save())

    def test_existing_slots_remain_loadable_without_new_fields(self):
        g=self.g;g.hero.x=321;data=capture(g)
        del data['between_levels'];del data['level_stats'];g.saves.write(0,data)
        g.new_game();g.load_slot(0);self.assertEqual((g.state,g.level_id,g.hero.x),('play',1,321))
        self.assertFalse(g.can_save())

    def test_load_discards_an_unrelated_pending_world_intro(self):
        g=self.g;data=capture(g);g.saves.write(0,data)
        g.pending_world_intro=True;g.enter_menu('title')
        self.assertTrue(g.load_slot(0))
        self.assertEqual(g.state,'play');self.assertFalse(g.pending_world_intro)
        self.assertFalse(g.world_journey.active)

    def test_pause_load_cancel_keeps_run_and_returns_to_pause(self):
        g=self.g;g.complete_level();g.save_slot(0);g.continue_or_restart()
        before=capture(g);g.enter_menu('pause');g.menu.selected['pause']=LABELS['pause'].index('Charger une partie')
        g.menu_key(pg.K_RETURN);self.assertEqual(g.state,'load')
        from jumpingjack.attract import startup_menu
        self.assertFalse(startup_menu(g))
        g.menu.selected['load']=0;g.menu_action('activate');self.assertEqual(g.state,'load_confirm')
        self.assertEqual(g.menu.selected['load_confirm'],1)
        g.menu_action('activate');self.assertEqual(g.state,'load');self.assertEqual(capture(g),before)
        g.menu_key(pg.K_ESCAPE);self.assertEqual(g.state,'pause');self.assertEqual(capture(g),before)
        g.menu_action('activate')  # Selected load item opens the list again.
        g.menu.selected['load']=LABELS['load'].index('Retour');g.menu_action('activate');self.assertEqual(g.state,'pause')

    def test_pause_load_confirmation_and_disappearing_slot(self):
        g=self.g;g.complete_level();g.save_slot(0);score=g.score;g.continue_or_restart()
        g.award_points(50);current=g.score;g.enter_menu('pause')
        g.menu.selected['pause']=LABELS['pause'].index('Charger une partie');g.menu_action('activate')
        g.menu.selected['load']=0;g.menu_action('activate');g.menu.selected['load_confirm']=0
        g.menu_action('activate');self.assertEqual((g.state,g.level_id,g.score),('play',2,score))
        g.award_points(50);self.assertEqual(g.score,current);g.enter_menu('pause');g.menu_action('activate')
        g.menu.selected['load']=0;g.menu_action('activate');g.saves.memory.clear()
        g.menu.selected['load_confirm']=0;g.menu_action('activate')
        self.assertEqual(g.state,'load');self.assertEqual(g.score,current);self.assertIsNone(g.quick_operation)
        g.menu_action('back');self.assertEqual(g.state,'pause')

    def test_invalid_boundary_and_counters_are_rejected(self):
        data=capture(self.g)
        for key,value in (('between_levels',True),('between_levels',1),('level_stats',{'kills':1}),
                          ('level_stats',dict(shards=-1,medallions=0,kills=0,props=0))):
            bad=copy.deepcopy(data);bad[key]=value
            with self.assertRaises(ValueError):validate(bad)
        restore(self.g,data)

    def test_boundary_validation_rejects_malformed_lives_cleanly(self):
        data=capture(self.g);data.update(between_levels=True,level_bonus_awarded=True)
        for lives in ('bad',None,True,0):
            bad=copy.deepcopy(data);bad['lives']=lives
            with self.assertRaises(ValueError):validate(bad)

    def test_results_catalogs_cover_every_language(self):
        self.assertEqual(set(ROWS),set(CODES))
        self.assertEqual(set(EXTRA),set(CODES))
        from jumpingjack.level_results_catalog import WORLD_ROWS,WORLD_SOURCES
        self.assertEqual(set(WORLD_ROWS),set(CODES))
        for code in CODES:
            for source,localized in zip(WORLD_SOURCES,WORLD_ROWS[code]):
                self.assertEqual(translate(source,code),localized)
        for code in CODES:
            self.assertEqual(len(ROWS[code]),len(SOURCES))
            self.assertEqual(len(EXTRA[code]),len(EXTRA_SOURCES))
            for source in (*SOURCES,*EXTRA_SOURCES):
                self.assertTrue(translate(source,code))
                if code!='fr':self.assertNotEqual(translate(source,code),source)
