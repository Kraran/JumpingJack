"""Portable player data: everything lives in the game folder, under data/."""
import os
import sys
from pathlib import Path


def game_dir(frozen=None,executable=None,module_file=__file__):
    """The game folder. From sources: the folder holding jumpingjack/. In a
    PyInstaller build: the folder of JumpingJack.exe (assets/ and data/ sit
    next to it, never inside _internal/)."""
    if frozen is None:frozen=getattr(sys,'frozen',False)
    if frozen:return Path(executable or sys.executable).resolve().parent
    return Path(module_file).resolve().parents[1]


GAME_DIR=game_dir()
ASSETS_DIR=GAME_DIR/'assets'
DATA_DIR=GAME_DIR/'data'
LOG_DIR=DATA_DIR/'logs'


class FreezeMonitor:
    """Use CPython's native timer so a stalled main thread can still be sampled."""
    def __init__(self,log_dir=None,timeout=15):
        self.log_dir=Path(log_dir or LOG_DIR)
        self.timeout=timeout
        self.stream=None
        self.next_check=0.
        self.disabled=False

    def tick(self,now,playing):
        if self.disabled:return
        if not playing:
            if self.stream is not None:self.close()
            return
        if now<self.next_check:return
        try:
            import faulthandler
            if self.stream is None:
                from datetime import datetime
                self.log_dir.mkdir(parents=True,exist_ok=True)
                stamp=datetime.now().strftime('%Y-%m-%d_%H-%M-%S-%f')
                self.stream=(self.log_dir/f'freeze-{stamp}.log').open('xb')
            # One dump per stall, directly to disk even if the user kills the game.
            faulthandler.dump_traceback_later(self.timeout,file=self.stream)
            self.next_check=now+self.timeout/5
        except (ImportError,AttributeError,OSError,RuntimeError,ValueError):
            self.disabled=True
            self.close()

    def close(self):
        if self.stream is None:return
        import faulthandler
        faulthandler.cancel_dump_traceback_later()
        stream,self.stream=self.stream,None
        self.next_check=0.
        try:
            stream.close()
            path=Path(stream.name)
            if not path.stat().st_size:path.unlink()
        except OSError:pass


# Files and folders that versions up to 0.9.0 wrote at the root of the game folder.
LEGACY_ENTRIES=('settings.json','highscores.json','saves','captures')


def migrate_legacy_data(game_dir=GAME_DIR,data_dir=DATA_DIR):
    """Move root-level player data into data/ once. Never overwrites: if the
    destination already exists, the old copy stays where it is. Returns the
    names that were moved; a failure leaves the original in place."""
    game_dir=Path(game_dir);data_dir=Path(data_dir);moved=[]
    for name in LEGACY_ENTRIES:
        source=game_dir/name;target=data_dir/name
        if not source.exists() or target.exists():continue
        try:
            data_dir.mkdir(parents=True,exist_ok=True)
            os.replace(source,target)
            moved.append(name)
        except OSError:continue
    return moved


def open_frozen_log(log_dir=None,stdout=None,stderr=None):
    """A windowed build has no console: sys.stdout/sys.stderr are None. Send
    them to data/logs/jumpingjack.log (rewritten at each launch) so messages and
    tracebacks stay inside the game folder. Returns the open stream, or None
    when a console exists."""
    stdout=sys.stdout if stdout is None else stdout;stderr=sys.stderr if stderr is None else stderr
    if stdout is not None and stderr is not None:return None
    log_dir=Path(log_dir or LOG_DIR)
    try:
        log_dir.mkdir(parents=True,exist_ok=True)
        stream=open(log_dir/'jumpingjack.log','w',encoding='utf-8',errors='replace',buffering=1)
    except OSError:return None
    if sys.stdout is None:sys.stdout=stream
    if sys.stderr is None:sys.stderr=stream
    # The PyInstaller bootloader flushes sys.__stdout__/__stderr__ at exit.
    if sys.__stdout__ is None:sys.__stdout__=stream
    if sys.__stderr__ is None:sys.__stderr__=stream
    try:
        import faulthandler
        faulthandler.enable(stream)
    except (ImportError,RuntimeError,ValueError,OSError):pass
    return stream


def write_crash_report(error,log_dir=None,now=None):
    """Write the traceback of an unexpected error to data/logs/crash-<date>.log."""
    import traceback
    from datetime import datetime
    log_dir=Path(log_dir or LOG_DIR);stamp=(now or datetime.now()).strftime('%Y-%m-%d_%H-%M-%S')
    try:
        log_dir.mkdir(parents=True,exist_ok=True)
        path=log_dir/f'crash-{stamp}.log'
        path.write_text(''.join(traceback.format_exception(type(error),error,error.__traceback__)),encoding='utf-8')
        return path
    except OSError:return None
