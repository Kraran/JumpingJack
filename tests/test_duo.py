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

    def fire(self,*indices):
        self.b.hero.face=-1
        for i in indices:self.d.pending[i].add('fire')
        for _ in range(40):self.d.step([set(),set()])

    def test_friendly_fire_simultaneous_burns(self):
        self.assertTrue(self.d.friendly_fire)
        self.fire(0,1)
        for p in self.d.players:
            self.assertTrue(p.hero_death.active)
            self.assertEqual((p.hero_death.kind,p.lives,p.deaths),('fire',2,1))
        self.d.draw(False)
        for _ in range(650):self.d.step([set(),set()])
        for p in self.d.players:
            self.assertEqual((p.lives,p.deaths),(2,1))
            self.assertFalse(p.hero_death.active or p.resurrection.active)

    def test_jack_burns_jenny_and_resume(self):
        from jumpingjack.duo_save import capture_duo,restore_duo,validate_duo
        self.fire(0)
        self.assertEqual((self.a.deaths,self.b.deaths),(0,1))
        data=validate_duo(capture_duo(self.d))
        restore_duo(self.d,data)
        self.assertTrue(self.d.friendly_fire)
        self.assertEqual(self.b.hero_death.kind,'fire')
        self.d.draw(False)
        data['duo']['friendly_fire']=1
        with self.assertRaises(ValueError):validate_duo(data)
        del data['duo']['friendly_fire']
        restore_duo(self.d,validate_duo(data))
        self.assertFalse(self.d.friendly_fire)

    def test_friendly_fire_protections(self):
        self.d.friendly_fire=False
        self.fire(0,1)
        self.assertEqual((self.a.deaths,self.b.deaths),(0,0))
        self.d.friendly_fire=True
        for p in self.d.players:p.solar.reset()
        self.b.invuln=2
        self.fire(0)
        self.assertEqual(self.b.deaths,0)
        self.b.start_level(2)
        # Isolate the beam from the crocodile patrolling the river bank.
        self.b.crocodiles.clear()
        self.b.hero.x=self.b.hero.px=500
        self.b.hero.y=self.b.hero.py=620
        self.a.solar.reset()
        self.a.energy.refill()
        self.d.pending[0].add('fire')
        for _ in range(22):self.d.step([set(),set()])
        self.assertTrue(self.a.solar.emitting)
        self.assertTrue(self.a.solar.bounds(self.a.hero,self.a.collision_platforms()).colliderect(self.b.hero.rect))
        self.assertEqual(self.b.deaths,0,self.b.hero_death.kind)

    def test_friendly_fire_menu_inputs(self):
        from jumpingjack.gamepad import PadSnapshot
        g=self.game
        g.enter_menu('players')
        g.menu.selected['players']=2
        g.handle_pad(PadSnapshot(fire_pressed=True))
        self.assertFalse(g.menu.friendly_fire)
        event=pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=g.menu.friendly_fire_box.center)
        with patch.object(g,'close'),patch.object(g.pacer,'wait'),patch.object(g,'menu_pointer',side_effect=lambda pos:pos),patch('pygame.event.get',return_value=[event]):
            g.run(frames=1)
        self.assertTrue(g.menu.friendly_fire)
        self.assertEqual(g.state,'players')
        g.menu_action('activate')
        self.d=g.duo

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
        b.hero.x = b.hero.px = a.hero.x+961
        self.assertFalse(together(a,b))
        self.d.draw(False)
        b.hero.x = b.hero.px = a.hero.x+960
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

    def climb_to_sobek(self,p):
        from jumpingjack.tower_level import SUMMIT
        p.hero.x,p.hero.y=SUMMIT
        p.hero.px,p.hero.py=SUMMIT
        p.hero.grounded=True
        self.d.step([set(),set()])
        self.assertEqual(p.state,'win')
        self.d.pending[self.d.players.index(p)].add('jump')
        self.d.frame(.01,self.keys,{})

    def test_jenny_first_then_jack_joins_live_arena(self):
        a,b=self.d.players
        for p in (a,b):p.start_level(4)
        self.climb_to_sobek(b)
        self.assertIsNone(a.sobek)
        boss=b.sobek
        boss.hp=9
        boss.state='idle'
        with patch.object(a,'boss_voice') as voice:
            self.climb_to_sobek(a)
            voice.assert_not_called()
        self.assertIs(a.sobek,boss)
        self.assertEqual(a.sobek.hp,9)
        self.assertNotEqual(a.hero.x,b.hero.x)
        a.invuln=b.invuln=0
        with patch.object(b,'draw_hero',wraps=b.draw_hero) as partner:
            self.d.draw(False)
            partner.assert_called_once()
        b.respawn_hero()
        self.assertIs(b.sobek,boss)
        self.assertEqual(b.sobek.hp,9)

    def test_late_arrival_after_saved_boss_victory(self):
        from jumpingjack.duo_save import capture_duo,restore_duo,validate_duo
        a,b=self.d.players
        for p in (a,b):p.start_level(4)
        self.climb_to_sobek(a)
        a.sobek.hp=0
        a.sobek.state='done'
        self.d.step([set(),set()])
        a.continue_or_restart()
        a.finish_world_journey()
        data=validate_duo(capture_duo(self.d))
        restore_duo(self.d,data)
        self.d.paused=False
        self.climb_to_sobek(b)
        self.assertEqual((a.level_id,b.state,b.level_stats['kills']),(5,'travel',0))
        b.finish_world_journey()
        self.d.step([set(),set()])
        self.assertTrue(together(a,b))

    def test_single_beam_does_not_repeat_when_partner_idle_or_after_load(self):
        from jumpingjack.duo_save import capture_duo,restore_duo,validate_duo
        a,b=self.d.players
        for p in (a,b):
            p.start_level(4)
            p.complete_level()
            p.continue_or_restart()
        boss=a.sobek
        boss.state='idle'
        boss.guard=boss.guard_next='high'
        a.hero.x=a.hero.px=330
        a.hero.y=a.hero.py=525
        self.d.pending[0].add('fire')
        for _ in range(22):self.d.step([set(),set()])
        self.assertEqual(boss.hp,11)
        restore_duo(self.d,validate_duo(capture_duo(self.d)))
        for _ in range(22):self.d.step([set(),set()])
        self.assertEqual(a.sobek.hp,11)

    def test_campaign_arenas_and_next_cycle(self):
        from jumpingjack.boss_encounters import LEVELS
        from jumpingjack.duo_save import capture_duo,restore_duo,validate_duo
        a,b=self.d.players
        for key,level in LEVELS.items():
            with self.subTest(boss=key):
                for p in (a,b):
                    p.start_level(level)
                    p.complete_level()
                    p.continue_or_restart()
                    self.d.step([set(),set()])
                self.assertIs(a.sobek,b.sobek)
                self.assertEqual(a.sobek.save_key,key)
                self.d.draw(False)
                a.sobek.hp=0
                a.sobek.state='done'
                self.d.step([set(),set()])
                self.assertEqual((a.state,b.state),('win','win'))
                self.assertEqual(a.level_stats['kills']+b.level_stats['kills'],1)
        a.continue_or_restart()
        a.continue_or_restart()
        self.assertEqual((a.cycle,a.level_id,a.state),(2,1,'travel'))
        restore_duo(self.d,validate_duo(capture_duo(self.d)))
        self.assertTrue(a.world_journey.introducing)
        a.finish_world_journey()
        self.assertEqual((a.level_id,b.level_id),(1,20))

    def test_boss_can_lose_attacker_during_death_and_save(self):
        from jumpingjack.duo_save import capture_duo,restore_duo,validate_duo
        a,b=self.d.players
        for p in (a,b):
            p.start_level(12)
            p.complete_level()
            p.continue_or_restart()
        boss=a.sobek
        boss.vulture=boss.create_vulture()
        a.kill_hero(vulture=boss.vulture)
        boss.vulture=None
        self.d.step([set(),set()])
        restore_duo(self.d,validate_duo(capture_duo(self.d)))
        self.assertTrue(a.hero_death.active)
        for _ in range(430):self.d.step([set(),set()])
        self.assertIs(a.sobek,b.sobek)
        self.assertFalse(a.hero_death.active or a.resurrection.active)

    def test_secret_bosses_share_one_arena_and_return_independently(self):
        from jumpingjack.duo_save import capture_duo,restore_duo,validate_duo
        a,b=self.d.players
        for p in (a,b):
            p.start_level(8)
            self.assertTrue(p.enter_secret_olympus())
        self.d.bind()
        for key in ('zeus','hades'):
            with self.subTest(boss=key):
                for p in (b,a):
                    if key=='zeus':
                        self.assertTrue(p.enter_secret_zeus())
                    else:
                        self.assertTrue(p.enter_hades(stage=4))
                        p.enter_sobek()
                    self.d.bind()
                self.assertIs(a.sobek,b.sobek)
                self.assertEqual(a.sobek.save_key,key)
                restore_duo(self.d,validate_duo(capture_duo(self.d)))
                a.sobek.hp=0
                a.sobek.state='done'
                self.d.step([set(),set()])
                self.assertEqual((a.secret_victory,b.secret_victory),(key,key))
                self.assertEqual(a.level_stats['kills']+b.level_stats['kills'],1)
                a.continue_or_restart()
                self.assertEqual((a.state,b.state),('play','win'))
                validate_duo(capture_duo(self.d))
                b.continue_or_restart()
                self.d.bind()
                self.assertTrue(together(a,b))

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
        b.hero.y = a.hero.y-540
        self.assertTrue(together(a,b))
        b.hero.y -= 1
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
                self.assertEqual(g.menu.friendly_fire,mode!='novice')
                g.menu_key(pg.K_f)
                self.assertEqual(g.menu.friendly_fire,mode=='novice')
                g.draw(present=False)
                g.menu_action('activate')
                self.d = g.duo
                self.assertEqual(self.d.friendly_fire,mode=='novice')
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
                self.assertEqual(self.d.friendly_fire,mode=='novice')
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

    def test_autosave_and_continue_across_worlds(self):
        import tempfile
        from jumpingjack.savegame import AUTO_SAVE, SLOT_COUNT, SaveSlots

        g = self.game
        with tempfile.TemporaryDirectory() as folder, patch.object(g, 'saves', SaveSlots(folder)):
            a, b = self.d.players
            b.start_level(5)
            self.d.bind()
            b.hero.x = 280
            b.energy.value = 42
            b.taken.add(0)
            quick_slot = g.settings.quick_slot

            # Jack finishes before Jenny runs her half of this simulation step.
            with patch.object(a, 'update', side_effect=lambda *args: a.complete_level()), patch.object(
                    g.saves, 'write', wraps=g.saves.write) as write:
                self.d.step([set(), {'right'}])
                write.assert_called_once()
                self.assertEqual(write.call_args.args[0], AUTO_SAVE)

            self.assertGreater(b.hero.x, 280)
            position = b.hero.x
            score = a.score
            self.assertTrue(all(slot.status == 'empty' for slot in g.saves.list()))
            self.d.leave = True
            self.d.frame(0, self.keys, {})
            g.saves = SaveSlots(folder)
            g.enter_menu('title')
            self.assertEqual(g.menu.actions['title'][0], 'continue')
            self.assertIn('Sauvegarde automatique', g.menu.slot_rows[SLOT_COUNT][0])
            self.assertIn('Jenny  N°05', g.menu.slot_rows[SLOT_COUNT][0])
            g.menu_action('activate')
            self.assertEqual(g.state, 'duo')
            self.d = g.duo
            self.assertTrue(self.d.paused)
            a, b = self.d.players
            self.assertEqual((a.level_id, b.level_id), (1, 5))
            self.assertEqual((a.state, b.state), ('win', 'play'))
            self.assertEqual((b.hero.x, b.energy.value), (position, 42))
            self.assertIn(0, b.taken)
            self.assertEqual(g.settings.quick_slot, quick_slot)
            self.d.key(pg.K_ESCAPE)
            self.d.key(pg.K_z)
            self.d.frame(.01, self.keys, {})
            self.assertEqual((a.level_id, b.level_id, a.score), (2, 5, score))

    def test_two_victories_share_one_autosave_and_write_failure_keeps_it(self):
        import tempfile
        from jumpingjack.savegame import AUTO_SAVE, SaveSlots

        g = self.game
        with tempfile.TemporaryDirectory() as folder, patch.object(g, 'saves', SaveSlots(folder)):
            a, b = self.d.players
            b.start_level(5)
            with patch.object(a, 'update', side_effect=lambda *args: a.complete_level()), patch.object(
                    b, 'update', side_effect=lambda *args: b.complete_level()), patch.object(
                    g.saves, 'write', wraps=g.saves.write) as write:
                self.d.step([set(), set()])
                write.assert_called_once()

            path = g.saves.path(AUTO_SAVE)
            previous = path.read_bytes()
            a.continue_or_restart()
            with patch('jumpingjack.atomic_io.os.replace', side_effect=OSError('full')):
                a.complete_level()
                self.d.step([set(), set()])
            self.assertIn('Échec', g.control_message)
            self.assertEqual(path.read_bytes(), previous)
