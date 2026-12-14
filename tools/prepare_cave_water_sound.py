"""Prepare an original, seamless mono waterfall ambience for spatial playback."""
import json
from pathlib import Path
import subprocess
import numpy as np
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parents[1]
RATE=44100
DURATION=6.4


def prepare():
    count=round(RATE*DURATION);rng=np.random.default_rng(30303)
    frequencies=np.fft.rfftfreq(count,1/RATE);t=np.arange(count)/RATE
    def noise(cutoff,low):
        spectrum=np.fft.rfft(rng.standard_normal(count))
        shape=frequencies/(frequencies+low)/np.sqrt(1+(frequencies/cutoff)**4)
        result=np.fft.irfft(spectrum*shape,n=count)
        return result/np.sqrt(np.mean(result**2))
    # Periodic filtered noise gives a steady soft wash, without a click or
    # a silent fade at the loop join. Gentle bubbles supply the wet texture.
    flow=noise(3200,140)*(.72+.045*np.sin(2*np.pi*t/DURATION)+.025*np.sin(6*np.pi*t/DURATION))
    flow+=.22*noise(700,60)
    for _ in range(70):
        length=round(rng.uniform(.025,.10)*RATE);u=np.arange(length)/RATE
        pitch=rng.uniform(420,1700);decay=rng.uniform(18,34)
        phase=2*np.pi*pitch*(1-np.exp(-decay*u))/decay
        bubble=np.sin(phase)*(1-np.exp(-u*750))*np.exp(-u*65)
        indices=(rng.integers(count)+np.arange(length))%count
        flow[indices]+=rng.uniform(.06,.18)*bubble
    flow-=flow.mean();flow=np.tanh(flow*.45)
    flow*=10**(-20/20)/np.sqrt(np.mean(flow**2))
    pcm=np.rint(np.clip(flow,-1,1)*32767).astype('<i2').tobytes()
    destination=ROOT/'assets/audio/secret-cave-waterfall-v1.ogg'
    command=[imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','s16le','-ar',str(RATE),
             '-ac','1','-i','-','-c:a','libvorbis','-q:a','3',str(destination)]
    subprocess.run(command,input=pcm,check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    report=dict(file=str(destination.relative_to(ROOT)),rate=RATE,channels=1,duration=DURATION,
                rms_dbfs=float(20*np.log10(np.sqrt(np.mean(flow**2)))),
                peak_dbfs=float(20*np.log10(np.max(np.abs(flow)))),bytes=destination.stat().st_size,
                source='Original deterministic synthesis, seed 30303; no external recording.')
    output=ROOT/'output/secret-cave-03';output.mkdir(parents=True,exist_ok=True)
    (output/'waterfall-audio.json').write_text(json.dumps(report,indent=2));print(report)


if __name__=='__main__':prepare()
