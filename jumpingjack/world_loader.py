"""Background preparation of one world's lot, only while the game allows it.

The thread builds a lot attribute by attribute (world_assets.steps). Between
two attributes it waits until the display thread opens the gate, which the game
does only on screens where a little extra work is invisible: menus without the
demo, level results after a world's boss, and the journey on the map. Before
gameplay, the display thread closes the gate and waits for the attribute in
progress, so nothing is ever prepared while the player plays.

The PNG files of the lot are decoded ahead by a small pool (pygame decodes
without holding the GIL). The pool obeys the same gate: closing it also waits
for the images being decoded.
"""
import threading
import pygame as pg
from jumpingjack import world_assets
from jumpingjack.image_loading import ImagePrefetch,use_image_prefetch
from jumpingjack.portable_data import ASSETS_DIR


class WorldLoader:
    def __init__(self,game,assets=ASSETS_DIR):
        self.game=game;self.assets=assets
        self.key=None;self.lot={};self.done=False;self.error=None
        self.thread=None;self.cancelled=False
        self.gate=threading.Event()
        # Held by the thread while it builds one attribute.
        self.step_lock=threading.Lock()
        # Images being decoded by the prefetch pool.
        self.decoding=0;self.decode_done=threading.Condition();self.stop_decoding=False
        self.stepping=False

    @property
    def running(self):return self.key is not None and not self.done

    @property
    def progress(self):
        if self.key is None:return 0.
        return len(self.lot)/len(world_assets.BY_KEY[self.key].attributes)

    def request(self,key):
        """Start preparing key, unless another lot is in progress."""
        if self.key is not None:return self.key==key
        self.key=key;self.lot={};self.done=False;self.error=None;self.cancelled=False;self.stop_decoding=False
        self.thread=threading.Thread(target=self.run,args=(key,),name=f'jj-world-{key}',daemon=True)
        self.thread.start()
        return True

    # Two decoders leave a core to the display and one to the lot itself.
    DECODERS=2

    def decode(self,path):
        """Pool worker: decode one PNG while the gate is open, or for the attribute in progress."""
        while True:
            self.gate.wait(.05)
            with self.decode_done:
                if self.cancelled or self.stop_decoding:raise RuntimeError('world preparation stopped')
                if self.gate.is_set() or self.stepping:self.decoding+=1;break
        try:return pg.image.load(path)
        finally:
            with self.decode_done:self.decoding-=1;self.decode_done.notify_all()

    def run(self,key):
        prefetch=None
        try:
            names=world_assets.image_plan(key,self.assets)
            if names:
                prefetch=ImagePrefetch(self.assets,workers=self.DECODERS,decoder=self.decode,names=names,
                                     skip_unread=True)
                use_image_prefetch(prefetch)  # this thread only
                self.gate.wait()
                if not self.cancelled:prefetch.start()
            steps=world_assets.steps(self.game,key,self.assets)
            while True:
                self.gate.wait()
                with self.step_lock:
                    if self.cancelled:return
                    if not self.gate.is_set():continue
                    # An attribute that started finishes, even if the gate closes meanwhile.
                    self.stepping=True
                    try:name,value=next(steps)
                    except StopIteration:break
                    finally:self.stepping=False
                    self.lot[name]=value
        except BaseException as error:  # reported to the display thread by take()
            if not self.cancelled:self.error=error
        finally:
            if prefetch is not None:
                # Images planned but never read: drop them, even with the gate closed.
                self.stop_decoding=True;prefetch.close()
            self.done=True

    def allow(self,allowed):
        if allowed:self.gate.set()
        else:self.gate.clear()

    def hold(self):
        """Close the gate and wait for the attribute in progress, if any."""
        self.gate.clear()
        with self.step_lock:pass
        with self.decode_done:
            while self.decoding:self.decode_done.wait()

    def cancel(self):
        """Drop the lot in progress; the thread ends at its next pause."""
        if self.key is None:return
        self.hold();self.cancelled=True;self.gate.set()
        if self.thread is not None:self.thread.join()
        self.reset()

    def finish(self,wait=None):
        """Let the thread run to the end; wait(progress) is called while it works."""
        if self.key is None:return
        self.gate.set()
        while not self.done:
            if wait is not None:wait(self.progress)
            self.thread.join(.05)
        self.thread.join()

    def take(self):
        """Return (key, lot) once complete, and forget it; None before that."""
        if self.key is None or not self.done:return None
        key,lot,error=self.key,self.lot,self.error
        self.thread.join();self.reset()
        if error is not None:raise error
        return key,lot

    def reset(self):
        self.key=None;self.lot={};self.done=False;self.error=None;self.thread=None;self.cancelled=False
        self.gate.clear()
