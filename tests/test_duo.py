import os
import unittest
from collections import defaultdict
from unittest.mock import patch

os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import pygame as pg
from jumpingjack.duo import together
from jumpingjack.main import Game


class DuoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.game = Game(True)

    @classmethod
    def tearDownClass(cls):
        cls.game.close()

    def setUp(self):
        g = self.game
        g.menu.duo_difficulty = 'normal'
        g.enter_menu('players')
        g.menu.selected['players'] = 2
        g.menu_action('activate')
        self.assertEqual(g.state, 'duo')
        self.d = g.duo
        self.a, self.b = self.d.players
        self.keys = defaultdict(bool)

    def tearDown(self):
        self.d.leave = True
        self.d.frame(0, self.keys, {})
        self.assertEqual(self.game.state, 'title')

    def test_controls_and_pause(self):
        a,b = self.a,self.b
        self.assertEqual((a.character,b.character),('jack','jenny'))
        self.keys[pg.K_d] = True
        self.d.frame(.05,self.keys,{9:{'left'}})
        self.assertGreater(a.hero.vx,0)
        self.assertLess(b.hero.vx,0)
        self.keys.clear()
        self.d.frame(.1,self.keys,{2:{'left'},9:{'right'}})
        self.assertLess(a.hero.vx,0)
        self.assertGreater(b.hero.vx,0)
        self.d.key(pg.K_ESCAPE)
        before = (a.elapsed,b.elapsed)
        self.d.frame(.1,self.keys,{})
        self.assertEqual(before,(a.elapsed,b.elapsed))

    def test_unique_pickups_and_enemies(self):
        a,b = self.a,self.b
        self.assertIsNot(a.energy,b.energy)
        self.assertIsNot(a.solar,b.solar)
        self.assertIs(a.beetle_motions,b.beetle_motions)
        enemy = a.beetle_motions[0]
        for p in (a,b):
            p.hero.x,p.hero.y = a.gems[0][0],a.gems[0][1]+28
        with patch.object(enemy,'update',wraps=enemy.update) as move:
            self.d.step([set(),set()])
            self.assertEqual(move.call_count,1)
        self.assertEqual((a.score,b.score),(10,0))
        self.assertGreater(a.energy.value,b.energy.value)
        self.assertIn(0,b.taken)
        b.hero.x,b.hero.y = b.medallion_anchor
        self.d.step([set(),set()])
        a.hero.x,a.hero.y = a.medallion_anchor
        self.d.step([set(),set()])
        self.assertEqual((a.medallions.count,b.medallions.count),(0,1))
        a.dead_beetles.add(0)
        a.respawn_hero()
        self.d.bind()
        self.assertIs(a.beetle_motions[0],enemy)
        self.assertIn(0,b.dead_beetles)

    def test_camera_and_late_arrival(self):
        a,b = self.a,self.b
        self.assertTrue(together(a,b))
        b.hero.x = b.hero.px = a.hero.x+1280
        self.assertFalse(together(a,b))
        self.d.draw(False)
        b.hero.x -= 1
        self.assertTrue(together(a,b))
        b.complete_level()
        self.d.frame(.01,self.keys,{})
        self.assertEqual(a.state,'play')
        self.d.key(pg.K_UP)
        self.d.frame(.01,self.keys,{})
        self.assertEqual((a.level_id,b.level_id),(1,2))
        self.assertFalse(together(a,b))
        b.taken.add(0)
        b.dead_beetles.add(0)
        b.start_level(3)
        self.d.step([set(),set()])
        a.start_level(2)
        self.d.step([set(),set()])
        self.assertIn(0,a.taken)
        self.assertIn(0,a.dead_beetles)
        b.start_level(2)
        self.d.step([set(),set()])
        self.assertTrue(together(a,b))
        self.d.draw(False)

    def test_shared_boss_and_separate_worlds(self):
        a,b = self.a,self.b
        for p in (a,b):
            p.start_level(4)
            p.complete_level()
            p.continue_or_restart()
        self.d.step([set(),set()])
        self.assertIs(a.sobek,b.sobek)
        self.d.draw(False)
        a.sobek.hp = 0
        a.sobek.state = 'done'
        self.d.step([set(),set()])
        self.assertEqual((a.state,b.state),('win','win'))
        self.assertEqual(a.level_stats['kills']+b.level_stats['kills'],1)
        a.continue_or_restart()
        a.finish_world_journey()
        self.d.step([set(),set()])
        self.assertEqual((a.level_id,b.level_id),(5,4))
        self.assertFalse(together(a,b))
        self.d.draw(False)

    def test_tower_and_elimination(self):
        a,b = self.a,self.b
        for p in (a,b):
            p.start_level(4)
        self.d.step([set(),set()])
        self.assertTrue(together(a,b))
        b.hero.y -= 720
        self.assertFalse(together(a,b))
        a.lives = 0
        a.finish_death()
        before = b.elapsed
        self.d.frame(.02,self.keys,{})
        self.assertEqual(a.state,'game_over')
        self.assertGreater(b.elapsed,before)

    def test_secret_return_preserves_partner_pickups(self):
        a,b = self.a,self.b
        for p in (a,b):
            p.start_level(3)
        self.d.bind()
        self.assertTrue(b.enter_secret_cave())
        self.d.bind()
        self.assertFalse(together(a,b))
        a.taken.add(0)
        b.secret_state['collected'].append(0)
        b.medallions.count = 1
        b.leave_secret_excursion()
        self.d.bind()
        self.assertIn(0,b.taken)
        self.assertEqual((a.medallions.count,b.medallions.count),(0,1))
        self.assertTrue(a.enter_secret_cave())
        self.d.bind()
        self.assertIn(0,a.secret_state['collected'])

    def test_input_loop_pause_and_exit(self):
        events = [[pg.event.Event(pg.KEYDOWN,key=key)] for key in (pg.K_ESCAPE,pg.K_RETURN)]
        with patch.object(self.game,'close'),patch.object(self.game.pacer,'wait'),patch('pygame.event.get',side_effect=events):
            self.game.run(frames=2)
        self.assertEqual(self.game.state,'title')

    def test_choose_difficulty_and_resume_different_worlds(self):
        import tempfile
        from jumpingjack.savegame import SaveSlots
        g = self.game
        with tempfile.TemporaryDirectory() as folder, patch.object(g,'saves',SaveSlots(folder)):
            for mode,action,lives,cycle in [('novice','left',5,1),('veteran','right',1,2)]:
                g.enter_menu('players')
                g.menu.selected['players'] = 2
                g.menu.duo_difficulty = 'normal'
                g.menu_action(action)
                g.draw(present=False)
                g.menu_action('activate')
                self.d = g.duo
                a,b = self.d.players
                for p in (a,b):
                    self.assertEqual((p.difficulty,p.lives,p.cycle),(mode,lives,cycle))
                b.start_level(2)
                self.d.bind()
                b.dead_beetles.add(0)
                b.taken.add(0)
                b.start_level(5)
                for _ in range(25):
                    self.d.step([{'right'},set()])
                a.score,b.score = 123,456
                a.energy.value,b.energy.value = 42,75
                a.medallions.count,b.medallions.count = 1,2
                a.medallions.claimed_levels.add(1)
                positions = [p.hero.x for p in (a,b)]
                self.d.key(pg.K_F5)
                self.d.draw(False)
                g.menu.selected['save'] = cycle-1
                self.d.key(pg.K_RETURN)
                self.assertIsNone(self.d.page,g.menu.message)
                self.assertIn('DUO',g.menu.slot_rows[cycle-1][0])
                self.d.key(pg.K_RETURN)
                self.d.frame(.01,self.keys,{})
                self.assertTrue(g.load_slot(cycle-1),g.menu.message)
                self.d = g.duo
                self.assertTrue(self.d.paused)
                a,b = self.d.players
                self.assertEqual((a.level_id,b.level_id),(1,5))
                self.assertEqual([p.hero.x for p in (a,b)],positions)
                self.assertEqual((a.score,b.score),(123,456))
                self.assertEqual((a.energy.value,b.energy.value),(42,75))
                self.assertEqual((a.medallions.count,b.medallions.count),(1,2))
                self.assertEqual((a.difficulty,b.difficulty),(mode,mode))
                self.d.draw(False)
                self.d.key(pg.K_ESCAPE)
                a.start_level(2)
                self.d.step([set(),set()])
                self.assertIn(0,a.dead_beetles)
                self.assertIn(0,a.taken)
                self.assertFalse(b.medallions.available(1))

    def test_save_shared_room_and_cancel_overwrite(self):
        from jumpingjack.savegame import SaveSlots
        g = self.game
        with patch.object(g,'saves',SaveSlots()):
            self.d.step([set(),{'right'}])
            self.a.taken.add(0)
            self.a.dead_beetles.add(0)
            self.assertTrue(g.can_save())
            self.assertTrue(g.save_slot(0))
            self.a.score = 9999
            self.d.key(pg.K_F5)
            self.d.key(pg.K_RETURN)
            self.assertEqual(self.d.page,'overwrite')
            self.d.draw(False)
            self.d.key(pg.K_RETURN)
            self.assertEqual(self.d.page,'save')
            self.assertTrue(g.load_slot(0))
            self.d = g.duo
            a,b = self.d.players
            self.assertNotEqual(a.score,9999)
            self.assertIs(a.taken,b.taken)
            self.assertIs(a.beetle_motions,b.beetle_motions)
            self.assertIn(0,b.dead_beetles)
            self.assertIn(0,b.taken)
            g.saves.memory[0]['game']['duo']['jenny']['energy']['value'] = -5
            self.assertEqual(g.saves.read(0).status,'corrupt')

    def test_saving_during_a_secret_and_after_elimination(self):
        from jumpingjack.savegame import SaveSlots
        g = self.game
        with patch.object(g,'saves',SaveSlots()):
            for p in self.d.players:
                p.start_level(3)
            self.d.bind()
            self.b.enter_secret_cave()
            self.d.step([set(),set()])
            self.a.taken.add(0)
            self.b.secret_state['collected'].append(0)
            self.assertTrue(g.save_slot(0))
            self.assertTrue(g.load_slot(0))
            self.d = g.duo
            a,b = self.d.players
            self.assertTrue(b.in_secret_cave)
            self.assertFalse(a.in_secret_cave)
            self.assertEqual(b.secret_state['collected'],[0])
            b.leave_secret_excursion()
            self.d.bind()
            self.assertIs(a.taken,b.taken)
            self.assertIn(0,b.taken)
            a.lives = 0
            a.deaths = 3
            a.finish_death()
            self.assertTrue(g.save_slot(1))
            self.assertTrue(g.load_slot(1))
            self.d = g.duo
            a,b = self.d.players
            self.assertEqual(a.state,'game_over')
            self.assertEqual(b.state,'play')
            self.d.draw(False)

    def test_boss_and_travel_resume(self):
        from jumpingjack.savegame import SaveSlots
        g = self.game
        with patch.object(g,'saves',SaveSlots()):
            for p in self.d.players:
                p.start_level(4)
                p.complete_level()
                p.continue_or_restart()
            self.d.step([set(),set()])
            self.a.sobek.hp = 7
            self.assertTrue(g.save_slot(0))
            self.assertTrue(g.load_slot(0))
            self.d = g.duo
            a,b = self.d.players
            self.assertIs(a.sobek,b.sobek)
            self.assertEqual(a.sobek.hp,7)
            a.sobek.hp = 0
            a.sobek.state = 'done'
            self.d.step([set(),set()])
            a.continue_or_restart()
            a.world_journey.update(.25)
            self.assertTrue(g.save_slot(1))
            self.assertTrue(g.load_slot(1))
            self.d = g.duo
            a,b = self.d.players
            self.assertEqual((a.state,b.state),('travel','win'))
            self.assertEqual(a.world_journey.elapsed,.25)
            self.d.draw(False)
