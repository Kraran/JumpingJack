"""Player data stays in the game folder (data/) and old root files are moved once."""
import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from jumpingjack import main
from jumpingjack.portable_data import DATA_DIR,GAME_DIR,LEGACY_ENTRIES,migrate_legacy_data

ROOT=Path(__file__).resolve().parents[1]


class PortableDataTests(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory();self.addCleanup(self.temporary.cleanup)
        self.game=Path(self.temporary.name);self.data=self.game/'data'

    def legacy(self):
        (self.game/'settings.json').write_text('{"sound": false}',encoding='utf-8')
        (self.game/'highscores.json').write_text('{"version": 1, "entries": []}',encoding='utf-8')
        (self.game/'saves').mkdir();(self.game/'saves'/'slot-1.json').write_text('{}',encoding='utf-8')
        (self.game/'captures').mkdir();(self.game/'captures'/'shot.png').write_bytes(b'png')

    def test_game_folder_is_the_repository_root_and_data_lives_inside(self):
        self.assertEqual(GAME_DIR,ROOT)
        self.assertEqual(DATA_DIR,ROOT/'data')
        self.assertEqual(main.ROOT,ROOT);self.assertEqual(main.DATA_DIR,DATA_DIR)
        self.assertTrue((main.ROOT/'assets').is_dir())

    def test_first_launch_moves_every_legacy_entry_into_data(self):
        self.legacy()
        self.assertEqual(sorted(migrate_legacy_data(self.game,self.data)),sorted(LEGACY_ENTRIES))
        for name in LEGACY_ENTRIES:self.assertFalse((self.game/name).exists(),name)
        self.assertEqual((self.data/'settings.json').read_text(encoding='utf-8'),'{"sound": false}')
        self.assertEqual((self.data/'saves'/'slot-1.json').read_text(encoding='utf-8'),'{}')
        self.assertEqual((self.data/'captures'/'shot.png').read_bytes(),b'png')
        self.assertEqual(migrate_legacy_data(self.game,self.data),[])

    def test_existing_data_is_never_overwritten(self):
        self.legacy();self.data.mkdir()
        (self.data/'settings.json').write_text('{"sound": true}',encoding='utf-8')
        moved=migrate_legacy_data(self.game,self.data)
        self.assertNotIn('settings.json',moved)
        self.assertEqual((self.data/'settings.json').read_text(encoding='utf-8'),'{"sound": true}')
        self.assertEqual((self.game/'settings.json').read_text(encoding='utf-8'),'{"sound": false}')
        self.assertIn('saves',moved)

    def test_nothing_to_migrate_creates_nothing(self):
        self.assertEqual(migrate_legacy_data(self.game,self.data),[])
        self.assertFalse(self.data.exists())

    def test_failed_move_keeps_the_original(self):
        self.legacy()
        with patch('jumpingjack.portable_data.os.replace',side_effect=OSError('locked')):
            self.assertEqual(migrate_legacy_data(self.game,self.data),[])
        for name in LEGACY_ENTRIES:self.assertTrue((self.game/name).exists(),name)

    def test_headless_game_neither_migrates_nor_writes_player_data(self):
        with patch('jumpingjack.main.migrate_legacy_data') as migrate:
            game=main.Game(True)
            try:
                self.assertIsNone(game.settings_path);self.assertIsNone(game.saves.directory)
                self.assertIsNone(game.high_scores.path)
                self.assertEqual(game.screenshots.directory,DATA_DIR/'captures')
            finally:game.close()
        migrate.assert_not_called()


if __name__=='__main__':unittest.main()
