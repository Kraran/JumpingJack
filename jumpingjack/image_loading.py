"""Bounded PNG prefetch (startup, and a world prepared in the background).

Only decoding runs off the SDL display thread."""
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from contextvars import ContextVar
from functools import wraps
import json
import os
import struct
from pathlib import Path,PurePosixPath
import pygame as pg
from jumpingjack.portable_data import ASSETS_DIR

_current=ContextVar('startup_image_reads',default=None)


class ImagePrefetch:
    def __init__(self,assets=ASSETS_DIR,workers=None,lookahead=6,decoder=None,max_bytes=192*1024*1024,names=None,skip_unread=False):
        self.assets=Path(assets).resolve()
        self.workers=max(1,min(4,workers if workers is not None else (os.cpu_count() or 1)-1))
        self.lookahead=max(1,lookahead);self.decoder=decoder or pg.image.load
        self.pending={};self.seen=set();self.remaining=deque();self.pool=None;self.closed=False
        self.max_bytes=max(1,max_bytes);self.sizes={}
        # Plan to decode ahead; None reads the startup plan.
        self.names=names
        # A world plan may list images that a warm cache never reads again:
        # once a later image is read, drop the earlier unread ones.
        self.skip_unread=skip_unread;self.order={};self.read_index=-1

    def start(self):
        if self.pool is not None or self.closed or os.environ.get('JJ_IMAGE_PREFETCH')=='0':return
        try:
            names=self.names if self.names is not None else json.loads((self.assets/'startup-images.json').read_text(encoding='utf-8'))
            if not isinstance(names,list):return
            for name in names:
                if not isinstance(name,str):continue
                relative=PurePosixPath(name)
                if relative.is_absolute() or '..' in relative.parts:continue
                path=(self.assets/name).resolve()
                if path.is_relative_to(self.assets) and path not in self.order:
                    self.order[path]=len(self.order);self.remaining.append(path)
        except (OSError,ValueError):return
        try:self.pool=ThreadPoolExecutor(max_workers=self.workers,thread_name_prefix='jj-png')
        except (RuntimeError,OSError):return
        self._fill()

    def _fill(self):
        while self.pool is not None and not self.closed and len(self.pending)<self.lookahead and self.remaining:
            path=self.remaining[0]
            if path in self.seen or not path.is_file() or self.order.get(path,0)<self.read_index:
                self.remaining.popleft();continue
            try:
                with path.open('rb') as source:header=source.read(24)
                width,height=struct.unpack('>II',header[16:24]) if header[:8]==b'\x89PNG\r\n\x1a\n' else (2048,2048)
                size=width*height*4
            except (OSError,ValueError,struct.error):self.remaining.popleft();continue
            # Permit one oversized atlas, but never queue several of them.
            if self.pending and sum(self.sizes.values())+size>self.max_bytes:break
            self.remaining.popleft()
            try:self.pending[path]=self.pool.submit(self.decoder,str(path))
            except (RuntimeError,OSError):self.close();break
            self.sizes[path]=size

    def load(self,source,*args,**kwargs):
        # File-like objects and name hints retain pygame's exact original API.
        if args or kwargs or not isinstance(source,(str,os.PathLike)):return self.decoder(source,*args,**kwargs)
        path=Path(source).resolve();self.seen.add(path)
        future=self.pending.pop(path,None)
        self.sizes.pop(path,None)
        if self.skip_unread and path in self.order:
            index=self.order[path];self.read_index=max(self.read_index,index)
            for earlier in [p for p in self.pending if self.order[p]<index]:
                self.pending.pop(earlier).cancel();self.sizes.pop(earlier,None)
        try:return future.result() if future is not None else self.decoder(source)
        finally:self._fill()

    def close(self):
        if self.closed:return
        self.closed=True
        if self.pool is not None:self.pool.shutdown(wait=True,cancel_futures=True)
        self.pending.clear();self.remaining.clear();self.sizes.clear()


def load_image(source,*args,**kwargs):
    prefetch=_current.get()
    return prefetch.load(source,*args,**kwargs) if prefetch is not None and not prefetch.closed else pg.image.load(source,*args,**kwargs)


def use_image_prefetch(prefetch):
    """Route load_image of the calling thread (and its context) through prefetch."""
    return _current.set(prefetch)


def start_image_prefetch():
    prefetch=_current.get()
    if prefetch is not None:prefetch.start()


def close_image_prefetch():
    prefetch=_current.get()
    if prefetch is not None:prefetch.close()


def startup_images(function):
    @wraps(function)
    def prepared(*args,**kwargs):
        prefetch=ImagePrefetch();token=_current.set(prefetch)
        try:return function(*args,**kwargs)
        finally:prefetch.close();_current.reset(token)
    return prepared
