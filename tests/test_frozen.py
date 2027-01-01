"""Windows build (PyInstaller): paths follow JumpingJack.exe and the windowed
exe logs into data/logs, so the compiled game stays fully portable."""
import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import faulthandler
import importlib
import io
import sys
import tempfile
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
from jumpingjack import portable_data
from jumpingjack.portable_data import ASSETS_DIR,DATA_DIR,GAME_DIR,game_dir,open_frozen_log,write_crash_report

ROOT=Path(__file__).resolve().parents[1]
BUILD=ROOT/'tools'/'build'


class GameDirTests(unittest.TestCase):
    def test_from_sources_the_game_folder_holds_the_package(self):
        self.assertEqual(game_dir(frozen=False),ROOT)
        self.assertEqual(game_dir(frozen=False,module_file='/jeu/jumpingjack/portable_data.py'),Path('/jeu').resolve())

    def test_frozen_the_game_folder_is_the_exe_folder_not_internal(self):
        with tempfile.TemporaryDirectory() as folder:
            exe=Path(folder)/'JumpingJack'/'JumpingJack.exe'
            internal=Path(folder)/'JumpingJack'/'_internal'/'jumpingjack'/'portable_data.py'
            self.assertEqual(game_dir(frozen=True,executable=exe,module_file=internal),exe.resolve().parent)

    def test_reload_under_pyinstaller_moves_assets_and_data_next_to_the_exe(self):
        with tempfile.TemporaryDirectory() as folder:
            exe=Path(folder).resolve()/'JumpingJack.exe'
            try:
                with patch.object(sys,'frozen',True,create=True),patch.object(sys,'executable',str(exe)):
                    reloaded=importlib.reload(portable_data)
                    self.assertEqual(reloaded.GAME_DIR,exe.parent)
                    self.assertEqual(reloaded.ASSETS_DIR,exe.parent/'assets')
                    self.assertEqual(reloaded.DATA_DIR,exe.parent/'data')
                    self.assertEqual(reloaded.LOG_DIR,exe.parent/'data'/'logs')
            finally:
                importlib.reload(portable_data)
        self.assertEqual(portable_data.GAME_DIR,ROOT)

    def test_sources_keep_the_repository_layout(self):
        self.assertFalse(getattr(sys,'frozen',False))
        self.assertEqual(GAME_DIR,ROOT);self.assertEqual(ASSETS_DIR,ROOT/'assets');self.assertEqual(DATA_DIR,ROOT/'data')
        self.assertTrue(ASSETS_DIR.is_dir())

    def test_game_modules_load_assets_from_the_shared_folder(self):
        package=ROOT/'jumpingjack'
        offenders=[path.name for path in package.glob('*.py')
                   if path.name!='portable_data.py' and "parents[1]/'assets'" in path.read_text(encoding='utf-8')]
        self.assertEqual(offenders,[])
        from jumpingjack import ui_catalog
        self.assertEqual(ui_catalog.ROOT,ASSETS_DIR/'i18n')


class FrozenLogTests(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory();self.addCleanup(self.temporary.cleanup)
        self.logs=Path(self.temporary.name)/'data'/'logs'

    def test_console_present_means_no_log_file(self):
        self.assertIsNone(open_frozen_log(self.logs,stdout=io.StringIO(),stderr=io.StringIO()))
        self.assertFalse(self.logs.exists())

    def test_freeze_report_survives_restart(self):
        monitor=portable_data.FreezeMonitor(self.logs,timeout=.1)
        try:
            monitor.tick(0.,True)
            path=Path(monitor.stream.name)
            # Keep the sampled frame stable while the native timer dumps it.
            # Polling Path.stat() here can catch an incomplete interpreter frame.
            time.sleep(.3)
        finally:
            monitor.close()
        self.assertIn(b'test_freeze_report_survives_restart',path.read_bytes())
        monitor=portable_data.FreezeMonitor(self.logs)
        monitor.tick(0.,True)
        monitor.tick(1.,False)
        self.assertEqual(list(self.logs.iterdir()),[path])

    def test_freeze_monitor_handles_unwritable_location(self):
        self.logs.parent.mkdir()
        self.logs.touch()
        monitor=portable_data.FreezeMonitor(self.logs)
        monitor.tick(0.,True)
        self.assertTrue(monitor.disabled)
        monitor.close()

    def test_windowed_exe_sends_output_and_faults_to_data_logs(self):
        was_enabled=faulthandler.is_enabled()
        with patch.object(sys,'stdout',None),patch.object(sys,'stderr',None),\
             patch.object(sys,'__stdout__',None),patch.object(sys,'__stderr__',None):
            stream=open_frozen_log(self.logs)
            try:
                self.assertIsNotNone(stream)
                self.assertIs(sys.stdout,stream);self.assertIs(sys.stderr,stream)
                self.assertIs(sys.__stdout__,stream);self.assertIs(sys.__stderr__,stream)
                print('bonjour');sys.stderr.write('alerte\n')
                self.assertTrue(faulthandler.is_enabled())
            finally:
                faulthandler.disable()
                if stream is not None:stream.close()
        if was_enabled:faulthandler.enable()
        self.assertEqual((self.logs/'jumpingjack.log').read_text(encoding='utf-8'),'bonjour\nalerte\n')

    def test_log_is_rewritten_at_each_launch(self):
        self.logs.mkdir(parents=True);(self.logs/'jumpingjack.log').write_text('ancien\n',encoding='utf-8')
        with patch.object(sys,'stdout',None):
            stream=open_frozen_log(self.logs,stderr=io.StringIO())
            faulthandler.disable();stream.close()
        self.assertEqual((self.logs/'jumpingjack.log').read_text(encoding='utf-8'),'')

    def test_crash_report_lands_in_data_logs(self):
        try:raise RuntimeError('boum')
        except RuntimeError as error:
            path=write_crash_report(error,self.logs,now=datetime(2026,12,3,18,30,5))
        self.assertEqual(path,self.logs/'crash-2026-12-03_18-30-05.log')
        text=path.read_text(encoding='utf-8')
        self.assertIn('RuntimeError: boum',text);self.assertIn('Traceback',text)

    def test_unexpected_error_writes_a_crash_report_and_still_fails(self):
        from jumpingjack import main
        with patch.object(main,'_run_cli',side_effect=RuntimeError('boum')),\
             patch.object(main,'write_crash_report') as report,patch.object(main,'open_frozen_log'):
            with self.assertRaises(RuntimeError):main.run_cli([])
        report.assert_called_once()
        with patch.object(main,'_run_cli',side_effect=SystemExit(2)),\
             patch.object(main,'write_crash_report') as report,patch.object(main,'open_frozen_log'):
            with self.assertRaises(SystemExit):main.run_cli([])
        report.assert_not_called()


class BuildRecipeTests(unittest.TestCase):
    def test_build_files_are_in_tools_build(self):
        for name in ('JumpingJack.spec','JumpingJack.ico','requirements-build.txt','version_info.txt','jumpingjack_entry.py'):
            self.assertTrue((BUILD/name).is_file(),name)

    def test_build_requirements_are_pinned(self):
        lines=[line.strip() for line in (BUILD/'requirements-build.txt').read_text(encoding='utf-8').splitlines()
               if line.strip() and not line.startswith('#')]
        self.assertIn('pyinstaller',' '.join(lines))
        for line in lines:self.assertIn('==',line,line)

    def test_spec_builds_a_windowed_onedir_exe_with_assets_beside_it(self):
        spec=(BUILD/'JumpingJack.spec').read_text(encoding='utf-8')
        self.assertIn('COLLECT(',spec);self.assertIn('exclude_binaries=True',spec)
        self.assertIn("os.environ.get('JJ_BUILD_CONSOLE')",spec)
        self.assertIn("collect_submodules('jumpingjack')",spec)
        self.assertIn("collect_data_files('imageio_ffmpeg'",spec)
        self.assertIn("'assets'",spec);self.assertIn("'README.md'",spec);self.assertIn("'LICENSE'",spec)


    def test_spec_copies_bundled_fonts_and_keeps_their_license(self):
        from jumpingjack.portability import FONT_FILES
        fonts=ROOT/'assets'/'fonts'
        self.assertTrue((fonts/'LICENSE.txt').is_file())
        self.assertFalse((fonts/'LICENSE.md').exists())
        for name in FONT_FILES.values():self.assertTrue((fonts/name).is_file(),name)
        spec=(BUILD/'JumpingJack.spec').read_text(encoding='utf-8')
        self.assertIn("ignore_patterns('*.md')",spec)
        self.assertIn("shutil.copytree(ROOT / 'assets'",spec)
        workflow=(ROOT/'.github'/'workflows'/'build-windows.yml').read_text(encoding='utf-8')
        self.assertIn('assets/fonts/**',workflow)
        self.assertIn('assets\\fonts\\DejaVuSans.ttf',workflow)
        self.assertIn('assets/fonts/LICENSE.txt',workflow)

    def test_compiler_bat_drives_the_whole_build(self):
        raw=(ROOT/'Compiler.bat').read_bytes()
        self.assertNotIn(b'\n',raw.replace(b'\r\n',b''),'Compiler.bat must use CRLF line endings')
        text=raw.decode('ascii')
        for needle in ('cd /d "%~dp0"','.venv-build','requirements-build.txt','tools\\build\\JumpingJack.spec',
                       '--noconfirm --clean','Compress-Archive','-windows.zip','--skip-checks','exit /b 1','pause',
                       'Get-FileHash','.sha256','certutil',"'  '"):
            self.assertIn(needle,text)
        self.assertIn('if exist "%ZIP%.sha256" del /q "%ZIP%.sha256"',text)
