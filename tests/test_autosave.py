import os
os.environ['SDL_VIDEODRIVER']=os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.menu import resume_world
from jumpingjack.savegame import AUTO_SAVE,SLOT_COUNT,SaveSlots,capture


class AutomaticSaveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)

    @classmethod
    def tearDownClass(cls):cls.g.close()

    def setUp(self):
        directory=tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory=Path(directory.name)
        g=self.g;g.saves=SaveSlots(self.directory)
        g.new_game(names=['JEN'],characters=['jenny']);g.state='play'
        g.settings.quick_slot=3

    def test_disk_resume_without_manual_slot_or_repeated_bonus(self):
        g=self.g;g.achievements.unlock(0);g.complete_level()
        points=g.score
        self.assertEqual(list(self.directory.iterdir()),[self.directory/'autosave.json'])
        g.new_game();g.saves=SaveSlots(self.directory);g.enter_menu('title')
        g.menu.selected['title']=g.menu.actions['title'].index('load');g.menu_action('activate')
        self.assertEqual((g.state,g.menu.selected['load']),('load',SLOT_COUNT))
        self.assertIn('Niveau 02',g.menu.slot_rows[SLOT_COUNT][0])
        g.menu_action('down');self.assertEqual(g.menu.selected['load'],0)
        g.menu_action('up');g.menu_action('right')
        self.assertEqual(g.menu.achievements.entries[0][0].earned,{0})
        g.menu_action('back');g.menu_action('activate')
        self.assertEqual((g.level_id,g.state,g.score,g.player,g.character),(2,'play',points,'JEN','jenny'))
        self.assertEqual(g.settings.quick_slot,3)
        self.assertEqual(g.achievements.earned,{0})

    def test_continue_is_first_and_loads_only_the_automatic_save(self):
        g=self.g;g.complete_level();points=g.score
        g.new_game(names=['AAA'],characters=['jack']);g.saves.write(0,capture(g))
        g.enter_menu('title')
        self.assertEqual(g.menu.labels['title'][:2],('Continuer','Nouvelle partie'))
        self.assertEqual(g.menu.selected['title'],0)
        g.menu_action('up');self.assertTrue(g.menu.needs_hold('title'))
        g.menu_action('down');g.menu_action('activate')
        self.assertEqual((g.state,g.level_id,g.player,g.character,g.score),('play',2,'JEN','jenny',points))
        self.assertEqual(g.settings.quick_slot,3)

    def test_continue_hidden_without_valid_automatic_save(self):
        g=self.g;g.saves.write(0,capture(g));g.enter_menu('title')
        self.assertEqual(g.menu.actions['title'][0],'play')
        g.state='play';g.complete_level();g.enter_menu('title')
        self.assertEqual(g.menu.actions['title'][0],'continue')
        g.saves.path(AUTO_SAVE).write_text('broken',encoding='utf-8')
        g.menu_action('activate')
        self.assertEqual(g.state,'title')
        self.assertEqual(g.menu.actions['title'][0],'play')
        self.assertNotIn('Continuer',g.menu.labels['title'])
        g.menu_action('activate');self.assertEqual(g.state,'players')

    def test_only_automatic_file_changes_and_failure_keeps_previous(self):
        g=self.g
        for i in range(SLOT_COUNT):g.saves.write(i,capture(g))
        manual={path:path.read_bytes() for path in self.directory.iterdir()}
        g.complete_level();g.continue_or_restart()
        previous=g.saves.path(AUTO_SAVE).read_bytes()
        with patch('jumpingjack.atomic_io.os.replace',side_effect=OSError('full')):
            g.complete_level()
        self.assertEqual(g.state,'win')
        self.assertIn('Échec',g.menu.message)
        self.assertEqual(g.saves.path(AUTO_SAVE).read_bytes(),previous)
        g.continue_or_restart();g.complete_level()
        self.assertEqual(g.saves.read(AUTO_SAVE).data['level'],3)
        for path,contents in manual.items():self.assertEqual(path.read_bytes(),contents)
        self.assertEqual(g.settings.quick_slot,3)

    def test_boss_and_following_world(self):
        g=self.g;g.start_level(4);g.complete_level()
        self.assertTrue(g.load_slot(AUTO_SAVE));self.assertIsNotNone(g.sobek)
        g.sobek.hp=0;g.sobek.state='done';g.complete_level()
        score=g.score
        self.assertTrue(g.load_slot(AUTO_SAVE))
        self.assertEqual(g.state,'travel')
        g.finish_world_journey()
        self.assertEqual((g.level_id,g.score,g.achievements.counts['bosses']),(5,score,1))

    def test_two_players_and_confirmation(self):
        g=self.g;g.new_game(2,['AAA','BBB'],['jack','jenny']);g.state='play'
        g.complete_level();g.continue_or_restart()
        g.enter_menu('pause');g.enter_menu('load');g.menu_action('activate')
        self.assertEqual(g.state,'load_confirm')
        g.menu_action('back');self.assertEqual(g.state,'load')
        g.menu_action('activate');g.menu.selected['load_confirm']=0;g.menu_action('activate')
        self.assertEqual((g.level_id,g.player,g.settings.quick_slot),(2,'AAA',3))
        g.hotseat.next_turn(g);self.assertEqual((g.level_id,g.player),(1,'BBB'))

    def test_secret_transitions(self):
        g=self.g;g.start_level(3);g.enter_secret_cave();g.leave_secret_cave()
        self.assertTrue(g.load_slot(AUTO_SAVE));self.assertTrue(g.secret_entry_sealed)
        g.start_level(8);g.enter_secret_olympus();g.enter_secret_zeus()
        g.sobek.hp=0;g.finish_secret_zeus()
        self.assertTrue(g.load_slot(AUTO_SAVE));self.assertTrue(g.in_secret_olympus)
        g.enter_hades();g.complete_hades_stage()
        self.assertTrue(g.load_slot(AUTO_SAVE));self.assertEqual(g.secret_hades['stage'],2)
        from jumpingjack.sewer_levels import ENTRY_LEFT,ENTRY_RIGHT,DESCENT_EXIT_X
        g.start_level(13);g.hero=Hero((ENTRY_LEFT+ENTRY_RIGHT)/2,621);g.hero.vy=220
        g.update(STEP,0,False,False)
        g.hero=Hero(DESCENT_EXIT_X,g.sewer_config.BASE_Y);g.hero.grounded=True
        g.update(STEP,0,False,False)
        self.assertEqual(g.state,'win')
        self.assertEqual(g.saves.read(AUTO_SAVE).data['sewers']['stage'],1)
        self.assertTrue(g.load_slot(AUTO_SAVE));self.assertEqual(g.sewer_stage,2)

    def test_demo_cannot_save(self):
        g=self.g
        with patch.object(g,'is_attract',True,create=True):g.complete_level()
        self.assertEqual(g.saves.read(AUTO_SAVE).status,'empty')

    def test_title_uses_latest_valid_save_without_changing_continue(self):
        g=self.g;g.saves=SaveSlots()
        g.start_level(5);g.complete_level()
        g.saves.memory[AUTO_SAVE]['saved_at']='2026-01-02T10:00:00+02:00'
        g.start_level(14);g.saves.write(2,capture(g))
        g.saves.memory[2]['saved_at']='2026-01-02T09:30:00+00:00'
        g.enter_menu('title')
        self.assertEqual(g.menu.title_world,3)
        image=g.menu.title_image
        self.assertEqual(image.get_size(),(1920,1080))
        g.menu.refresh_slots(g)
        self.assertIs(g.menu.title_image,image)
        g.menu.selected['title']=g.menu.actions['title'].index('continue')
        g.menu_action('activate')
        self.assertEqual(g.level_id,6)
        g.saves.memory[2]['version']=-1
        g.enter_menu('title')
        self.assertEqual(g.menu.title_world,1)
        g.saves.memory.clear();g.enter_menu('title')
        self.assertEqual(g.menu.title_world,0)
        self.assertIsNone(g.menu.title_image)


class TitleWorldTests(unittest.TestCase):
    def test_boss_boundaries_and_new_cycle(self):
        for world,boss in enumerate(('sobek','ares','lohengrin','m16','pyroclaste')):
            data=dict(level=4*(world+1),between_levels=True)
            self.assertEqual(resume_world(data),world)
            data[boss]={}
            self.assertEqual(resume_world(data),(world+1)%5)
        self.assertEqual(resume_world(dict(level=8,between_levels=True,secret_hades={})),1)
