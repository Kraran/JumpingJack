"""Bake soft cave reflections from the real game SFX, preserving stereo."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pygame as pg
import imageio_ffmpeg
from jumpingjack.main import Game,ROOT
from jumpingjack.cave_audio import SOUNDS

RATE=44100
TAIL=.72


def impulse():
    count=round(RATE*TAIL);response=np.zeros(count)
    for time,gain in ((.037,.12),(.071,.085),(.113,.06),(.173,.035)):
        response[round(time*RATE)]+=gain
    rng=np.random.default_rng(30304)
    for _ in range(240):
        t=rng.uniform(.09,TAIL-.025)
        response[round(t*RATE)]+=rng.choice((-1,1))*.012*np.exp(-(t-.09)/.16)
    # Diffuse, darker reflections keep the dry attack and high detail readable.
    response=np.convolve(response,np.array((.06,.12,.20,.24,.20,.12,.06)),mode='same')
    return response


def reverberate(source,response,loop=False):
    count=len(source);size=count if loop else 1<<(count+len(response)-2).bit_length()
    wet=np.fft.irfft(np.fft.rfft(source,n=size,axis=0)*
                     np.fft.rfft(response,n=size)[:,None],n=size,axis=0)
    length=count if loop else count+len(response)-1
    result=wet[:length].copy();result[:count]+=source
    if not loop:
        fade=round(.025*RATE);result[-fade:]*=np.linspace(1,0,fade)[:,None]
    peak=np.max(np.abs(result))
    if peak>.89:result*=.89/peak
    return result


def prepare():
    pg.mixer.init(RATE,-16,2)
    try:
        bank=SimpleNamespace(sounds={});Game.make_sounds(bank)
        response=impulse();directory=ROOT/'assets/audio/cave';directory.mkdir(parents=True,exist_ok=True)
        records=[]
        for name in SOUNDS:
            sound=bank.sounds[name];raw=sound.get_raw()
            source=np.frombuffer(raw,dtype='<i2').reshape(-1,2).astype('float64')/32768
            loop=name=='cave_waterfall';result=reverberate(source,response,loop)
            pcm=np.rint(np.clip(result,-1,1)*32767).astype('<i2').tobytes()
            destination=directory/f'{name}-v1.ogg'
            command=[imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','s16le','-ar',str(RATE),
                     '-ac','2','-i','-','-c:a','libvorbis','-q:a','4',str(destination)]
            subprocess.run(command,input=pcm,check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            records.append(dict(name=name,source_pcm_sha256=hashlib.sha256(raw).hexdigest(),
                                source_seconds=len(source)/RATE,seconds=len(result)/RATE,loop=loop,
                                peak_dbfs=float(20*np.log10(np.max(np.abs(result)))),bytes=destination.stat().st_size))
        report=dict(rate=RATE,channels=2,tail_seconds=TAIL,stereo_crossfeed=False,sounds=records)
        (directory/'manifest.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
    finally:pg.mixer.quit()


if __name__=='__main__':prepare()
