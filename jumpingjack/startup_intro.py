"""Bounded background video decoding, a reusable GPU texture and startup-only input."""
from pathlib import Path
from queue import Queue, Empty, Full
from threading import Event, Thread
import subprocess
import time

import pygame as pg
from jumpingjack.portability import sys_font
from jumpingjack.localization import translate
from jumpingjack.menu_music import VOLUME

SIZE=(1280,720)
FPS=24
DURATION=21.
HINT='Cliquez ou appuyez sur une touche pour passer'


def skips_intro(event):
    if event.type==pg.KEYDOWN:
        return not getattr(event,'repeat',False) and event.key not in (pg.K_F12,pg.K_F11)
    return (event.type==pg.MOUSEBUTTONDOWN and event.button in (1,2,3) or
            event.type in (pg.JOYBUTTONDOWN,pg.CONTROLLERBUTTONDOWN))


class VideoFrames:
    """Only three decoded RGB frames may wait in RAM; FFmpeg never owns a window."""
    def __init__(self,path):
        import imageio_ffmpeg
        self.frames=Queue(maxsize=3);self.stop=Event();self.done=Event();self.error=None;self.target_frame=0
        options={'creationflags':subprocess.CREATE_NO_WINDOW} if hasattr(subprocess,'CREATE_NO_WINDOW') else {}
        self.process=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-nostdin',
            '-threads','2','-i',str(path),'-map','0:v:0','-an','-sn','-dn',
            '-f','rawvideo','-pix_fmt','rgb24','-threads','2','-'],
            stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,**options)
        self.worker=Thread(target=self._decode,name='JumpingJack-intro',daemon=True)
        self.worker.start()

    def _decode(self):
        try:
            index=0
            while not self.stop.is_set():
                pixels=self.process.stdout.read(SIZE[0]*SIZE[1]*3)
                if not pixels:break
                if len(pixels)!=SIZE[0]*SIZE[1]*3:raise OSError('Incomplete introduction frame')
                while not self.stop.is_set():
                    # Catch up after a slow present/capture without stretching the music.
                    if index<self.target_frame:break
                    try:self.frames.put((index,pixels),timeout=.05);break
                    except Full:pass
                index+=1
            if not self.stop.is_set() and self.process.wait()!=0:raise OSError('Introduction decoding failed')
        except (OSError,ValueError) as error:
            if not self.stop.is_set():self.error=str(error)
        finally:self.done.set()

    def close(self):
        self.stop.set()
        if self.process.poll() is None:self.process.terminate()
        try:self.process.wait(timeout=1)
        except subprocess.TimeoutExpired:self.process.kill();self.process.wait(timeout=1)
        self.worker.join(timeout=1)
        self.process.stdout.close()
        while not self.frames.empty():
            try:self.frames.get_nowait()
            except Empty:break


class StartupIntro:
    def __init__(self,directory,canvas,language='fr',enabled=True):
        self.available=False;self.decoder=None;self.texture=None;self.channel=None
        self.sound=None;self.hint=None;self.pixels=None;self.surface=None;self.scaled=None
        self.reason='disabled';self.displayed=0;self.texture_creations=0
        path=Path(directory)/'opening-v1.mp4'
        if not enabled or not path.is_file():return
        try:
            self.decoder=VideoFrames(path)
            self.pending=self.decoder.frames.get(timeout=5)
            self.pixels=bytearray(self.pending[1])
            self.surface=pg.image.frombuffer(self.pixels,SIZE,'RGB')
            if canvas.gpu:
                from pygame._sdl2.video import Texture
                self.texture=Texture.from_surface(canvas.renderer,self.surface)
                self.texture_creations=1
            else:
                self.scaled=pg.Surface((1920,1080),depth=self.surface.get_bitsize(),masks=self.surface.get_masks())
            self.hint=sys_font(22).render(translate(HINT,language),True,(236,225,201))
            canvas.preload([self.hint])
            if pg.mixer.get_init():
                try:self.sound=pg.mixer.Sound(str(Path(directory)/'opening-v1.ogg'))
                except (OSError,pg.error):pass
            self.available=True;self.reason='ready'
        except (ImportError,OSError,pg.error,Empty) as error:
            self.reason=str(error);self.close(canvas)

    def advance(self,elapsed):
        changed=False;target=int(elapsed*FPS)
        self.decoder.target_frame=target
        deadline=time.perf_counter()+.03
        while True:
            if self.pending is None:
                # SDL's vsynced present can retain the GIL on Windows. Give the
                # decoder an explicit, bounded opportunity to supply the current frame.
                wait=max(0.,deadline-time.perf_counter()) if self.displayed<=target else 0.
                try:self.pending=self.decoder.frames.get(timeout=wait)
                except Empty:break
            if self.pending[0]>target:break
            self.pixels[:]=self.pending[1];self.displayed=self.pending[0]+1;changed=True
            self.pending=None
        if changed and self.texture is not None:self.texture.update(self.surface)

    def draw(self,game):
        canvas=game.native_canvas;canvas.begin()
        if self.texture is not None:self.texture.draw(dstrect=(0,0,1920,1080))
        else:
            pg.transform.scale(self.surface,(1920,1080),self.scaled)
            canvas.surface.blit(self.scaled,(0,0))
        canvas.rect((7,17,24),(0,1026,1920,54))
        canvas.blit(self.hint,(960-self.hint.get_width()//2,1040))
        # Preserve the established F12 full-output capture path.
        game.present_frame(time.perf_counter())

    def play(self,game,observer=None):
        if not self.available:return self.reason
        music=game.menu_music;canvas=game.native_canvas;previous_theme=canvas.bezel_theme
        focused=True;elapsed=0.;previous=time.perf_counter();clock=pg.time.Clock()
        try:
            if music.available:
                music.music.pause();music.music.set_volume(0.)
                music.paused=True;music.active=False;music.volume=music.target=music.fade_from=0.
            if self.sound is not None and game.settings.music:
                self.channel=pg.mixer.find_channel()
                if self.channel is not None:
                    self.channel.set_volume(VOLUME*game.settings.music_volume/100)
                    self.channel.play(self.sound,fade_ms=100)
            self.reason='finished'
            while elapsed<DURATION:
                now=time.perf_counter();delta=now-previous;previous=now
                for event in pg.event.get():
                    if event.type==pg.QUIT:
                        game.quit_requested=True;self.reason='quit';return self.reason
                    if event.type==pg.KEYDOWN and game.bindings.key('capture',event.key):
                        if not getattr(event,'repeat',False):game.screenshots.request()
                    elif skips_intro(event):self.reason='skipped';return self.reason
                    elif event.type in (pg.JOYDEVICEADDED,pg.JOYDEVICEREMOVED,
                                        pg.CONTROLLERDEVICEADDED,pg.CONTROLLERDEVICEREMOVED):game.gamepads.refresh()
                    elif event.type in (pg.WINDOWMOVED,pg.WINDOWSIZECHANGED):game.refresh_display_status()
                    elif event.type==pg.WINDOWFOCUSLOST:
                        focused=False
                        if self.channel is not None:self.channel.pause()
                    elif event.type==pg.WINDOWFOCUSGAINED:
                        focused=True;delta=0.
                        if self.channel is not None:self.channel.unpause()
                pad=game.gamepads.poll();game.pad=pad
                if any((pad.confirm_pressed,pad.jump_pressed,pad.start_pressed,
                        pad.cancel_pressed,pad.back_pressed,pad.fire_pressed,pad.sound_pressed)):
                    self.reason='skipped';return self.reason
                if focused:elapsed+=delta
                self.advance(elapsed)
                if self.decoder.error:self.reason='decode-error';return self.reason
                # The cinema uses the whole 16:9 viewport; bezels stay in its margins.
                canvas.bezel_theme=previous_theme
                self.draw(game)
                if observer is not None:observer(self,elapsed)
                clock.tick(60)
            return self.reason
        finally:
            # Consume the edge even when a raw controller event skipped before polling.
            game.pad=game.gamepads.poll()
            self.close(canvas)
            canvas.bezel_theme=previous_theme
            game.attract.wake()
            game.last_present=None
            game.frame_intervals.clear();game.submission_times.clear()
            game.sync_menu_music()

    def close(self,canvas=None):
        if self.channel is not None:self.channel.stop();self.channel=None
        if self.decoder is not None:self.decoder.close();self.decoder=None
        self.texture=None;self.available=False;self.sound=None
        if canvas is not None and self.hint is not None:canvas.textures.pop(id(self.hint),None)
        self.hint=None;self.surface=None;self.pixels=None;self.scaled=None
