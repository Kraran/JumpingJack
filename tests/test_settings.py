"""Atomic settings writes stay inside the game folder and leave a valid file."""
import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from jumpingjack.atomic_io import write_text
from jumpingjack.settings import Settings


class AtomicSettingsTests(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory();self.addCleanup(self.temporary.cleanup)
        self.root=Path(self.temporary.name);self.path=self.root/'settings.json'

    def test_failed_replace_keeps_the_original_and_cleans_the_temporary_file(self):
        self.assertTrue(Settings(sound=True,language='en').save(self.path))
        previous=self.path.read_bytes()
        with patch('jumpingjack.atomic_io.os.replace',side_effect=OSError('disk full')):
            self.assertFalse(Settings(sound=False,language='en').save(self.path))
        self.assertEqual(self.path.read_bytes(),previous)
        self.assertTrue(Settings.load(self.path).sound)
        self.assertEqual(list(self.root.glob('*.tmp')),[])

    def test_failed_write_cleans_the_temporary_file_and_keeps_the_original(self):
        self.assertTrue(Settings(sound=True,language='en').save(self.path))
        previous=self.path.read_bytes()
        with patch('jumpingjack.atomic_io.os.fsync',side_effect=OSError('flush failed')):
            self.assertFalse(Settings(sound=False,language='en').save(self.path))
        self.assertEqual(self.path.read_bytes(),previous)
        self.assertEqual(list(self.root.glob('*.tmp')),[])

    def test_unique_temporary_file_does_not_use_the_legacy_fixed_name(self):
        leftover=self.root/'settings.json.tmp';leftover.write_text('stale',encoding='utf-8')
        seen=[]
        real=tempfile.NamedTemporaryFile
        def wrapped(*args,**kwargs):
            seen.append(kwargs);return real(*args,**kwargs)
        with patch('jumpingjack.atomic_io.tempfile.NamedTemporaryFile',side_effect=wrapped,autospec=False):
            self.assertTrue(Settings(language='en').save(self.path))
        self.assertEqual(leftover.read_text(encoding='utf-8'),'stale')
        self.assertTrue(Settings.load(self.path).sound)
        self.assertEqual(len(seen),1)
        self.assertEqual(Path(seen[0]['dir']),self.root)
        self.assertEqual(seen[0]['prefix'],'settings.json.')
        self.assertEqual(seen[0]['suffix'],'.tmp')
        self.assertFalse(seen[0]['delete'])
        self.assertEqual(list(self.root.glob('settings.json.*.tmp')),[])

    def test_save_does_not_write_outside_the_game_folder(self):
        system_temp=Path(tempfile.gettempdir())
        before={path.name for path in system_temp.glob('settings.json*')}
        self.assertTrue(Settings(language='en').save(self.path))
        after={path.name for path in system_temp.glob('settings.json*')}
        self.assertEqual(after,before)
        self.assertTrue(self.path.is_file())
        self.assertEqual(list(self.root.glob('*.tmp')),[])
        self.assertEqual({path.relative_to(self.root).as_posix() for path in self.root.rglob('*') if path.is_file()},
                         {'settings.json'})

    def test_concurrent_saves_leave_a_valid_file_and_no_temporary_files(self):
        # On Windows, overlapping os.replace on the same destination can fail
        # with PermissionError. A failed save must still leave a valid file.
        self.assertTrue(Settings(sound=True,language='en').save(self.path))
        def write(sound):
            Settings(sound=sound,language='en').save(self.path)
        threads=[threading.Thread(target=write,args=(flag,)) for flag in (True,False)*8]
        for thread in threads:thread.start()
        for thread in threads:thread.join()
        loaded=Settings.load(self.path)
        self.assertIn(loaded.sound,(True,False))
        json.loads(self.path.read_text(encoding='utf-8'))
        self.assertEqual(list(self.root.glob('*.tmp')),[])

    def test_helper_writes_next_to_the_target_and_fsyncs(self):
        with patch('jumpingjack.atomic_io.os.fsync',wraps=os.fsync) as sync:
            write_text(self.path,'{"ok": true}\n')
        self.assertGreaterEqual(sync.call_count,1)
        self.assertEqual(self.path.read_text(encoding='utf-8'),'{"ok": true}\n')
        self.assertEqual(list(self.root.glob('*.tmp')),[])


if __name__=='__main__':unittest.main()
