import os
os.environ['SDL_VIDEODRIVER']=os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch
from jumpingjack.achievements import Achievements,COUNTERS,TIERS
from jumpingjack.main import Game
from jumpingjack.savegame import SaveSlots,capture,restore,validate


class AchievementTests(unittest.TestCase):
    def test_all_awards_once(self):
        p=Achievements()
        for k in range(12):p.unlock(k)
        for level in range(1,21):
            p.finish(level)
            if level%4==0:p.boss('main',level)
        for boss in ('zeus','hades','zeus'):p.boss(boss,8)
        for key,goals in zip(COUNTERS,TIERS):
            while p.counts[key]<=goals[-1]:p.increment(key)
        p.unlock(0)
        self.assertCountEqual(p.pending,range(36))
        self.assertEqual(p.earned,set(range(36)))

    def test_death_only_invalidates_current_world_and_cycle(self):
        p=Achievements()
        p.died(8)
        for level in range(1,21):
            p.finish(level)
            if level%4==0:p.boss('main',level)
        self.assertEqual(p.earned,{13,15,16,17,24})

    def test_missing_boss_prevents_cycle(self):
        p=Achievements()
        for level in range(1,21):p.finish(level)
        p.boss('main',20)
        self.assertEqual(p.earned,{17})


class AchievementGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)

    @classmethod
    def tearDownClass(cls):cls.g.close()

    def setUp(self):
        g=self.g
        g.new_game(names=['JEN'],characters=['jenny'])
        g.state='play';g.saves=SaveSlots()

    def test_secret_discovery_then_reward_then_restore(self):
        g=self.g;g.start_level(3);g.state='play'
        p=g.achievements
        self.assertFalse(p.visible(0))
        self.assertTrue(g.enter_secret_cave())
        self.assertTrue(p.visible(0))
        self.assertFalse(p.pending)
        self.assertTrue(g.leave_secret_cave())
        self.assertIs(g.achievements,p)
        self.assertEqual(p.pending,[0])
        with patch.object(g,'sound') as sound:
            p.tick(.03,g);p.tick(.2,g)
            sound.assert_called_once_with('achievement')
        data=capture(g);validate(data);restore(g,data)
        self.assertEqual(g.achievements.earned,{0})
        self.assertFalse(g.achievements.pending)

    def test_boss_identity_is_independent_from_victory(self):
        g=self.g;g.start_level(8);g.enter_secret_olympus()
        p=g.achievements
        self.assertFalse(p.visible(18))
        self.assertTrue(g.enter_secret_zeus())
        self.assertTrue(p.visible(18))
        self.assertEqual(p.gods,0)
        self.assertEqual(g.menu.achievements.label(p,18)[0],'Zeus')
        g.sobek.hp=0;g.finish_secret_zeus()
        self.assertEqual(p.gods,1)
        self.assertNotIn(18,p.earned)
        self.assertEqual(p.counts['bosses'],1)
        self.assertEqual(g.menu.achievements.label(p,18)[0],'Zeus')

    def test_underworld_first_hides_lightning_and_name(self):
        g=self.g;view=g.menu.achievements
        g.start_level(8);g.enter_secret_olympus();g.enter_hades(stage=4)
        p=g.achievements
        self.assertTrue(p.visible(5))
        self.assertFalse(p.visible(18))
        self.assertNotIn('Had',view.label(p,5)[1])
        g.enter_sobek()
        self.assertTrue(p.visible(18))
        self.assertNotIn('Zeus',str(view.label(p,18)))
        self.assertEqual(view.icon(p,18),2)
        g.sobek.hp=0;g.complete_hades_stage();g.continue_hades()
        self.assertEqual(p.gods,2)
        self.assertEqual(p.earned,{1,5})
        g.start_level(8);g.enter_secret_olympus();g.enter_secret_zeus()
        self.assertIn('Zeus',view.label(p,18)[1])
        self.assertNotIn(18,p.earned)
        g.sobek.hp=0;g.finish_secret_zeus()
        self.assertIn(18,p.earned)

    def test_pause_and_slot_preview_do_not_reveal_or_load(self):
        g=self.g;view=g.menu.achievements
        g.enter_menu('pause');g.menu_action('right')
        with patch.object(view,'label',wraps=view.label) as labels:
            g.menu_action('activate');g.menu_action('activate')
            self.assertEqual(g.state,'achievements')
            self.assertEqual({call.args[1] for call in labels.call_args_list},{13,14,15,16,17,19})
        g.menu_action('back');g.menu_action('back')
        self.assertEqual(g.state,'pause')
        g.state='play';g.achievements.discover(0)
        g.saves.write(1,capture(g))
        g.new_game();g.enter_menu('load');g.menu.selected['load']=1
        g.menu_action('right')
        self.assertTrue(view.entries[0][0].visible(0))
        self.assertFalse(g.achievements.visible(0))
        g.menu_action('back')
        self.assertEqual(g.state,'load')

    def test_two_independent_players(self):
        g=self.g;g.new_game(2,['AAA','BBB'],['jack','jenny'])
        g.achievements.unlock(0)
        g.hotseat.next_turn(g)
        self.assertFalse(g.achievements.visible(0))
        g.achievements.unlock(1)
        g.hotseat.next_turn(g)
        self.assertEqual(g.achievements.earned,{0})

    def test_old_saves_and_bad_metadata(self):
        data=capture(self.g);del data['achievements']
        validate(data);restore(self.g,data)
        self.assertFalse(self.g.achievements.pending)
        data=capture(self.g);data['achievements']['earned']=[36]
        with self.assertRaises(ValueError):validate(data)

    def test_cycle_and_new_cycle(self):
        g=self.g
        for level in range(1,21):
            g.complete_level()
            if level%4==0:
                g.continue_or_restart()
                g.sobek.hp=0;g.sobek.state='done';g.complete_level()
            if level<20:g.continue_or_restart();g.finish_world_journey()
        self.assertEqual(g.achievements.earned,{13,14,15,16,17,19,24})
        g.continue_or_restart();g.results_action('activate');g.results_action('activate')
        self.assertEqual(g.achievements.levels,0)
        self.assertEqual(g.achievements.counts['bosses'],5)
