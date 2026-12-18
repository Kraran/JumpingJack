"""Synthesize the robot shark's jet sounds (no recording, fixed seed).

shark-spool-v1.wav : the jets spool up while the shark swoops towards Jack's
lane. It is the cue that warns of an attack from behind.
shark-rush-v1.wav : the boosted roar of the horizontal charge.

Run: python tools/prepare_shark_sound.py  (dev dependency: numpy)
"""
from pathlib import Path
import wave
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
RATE=44100


def lowpass(signal,cutoff):
    # One-pole filter, cutoff may vary per sample.
    alpha=1-np.exp(-2*np.pi*np.broadcast_to(cutoff,signal.shape)/RATE)
    out=np.empty_like(signal);value=0.
    for i,(x,a) in enumerate(zip(signal,alpha)):
        value+=a*(x-value);out[i]=value
    return out


def write(name,signal):
    signal=signal/np.max(np.abs(signal))*.85
    data=(signal*32767).astype('<i2')
    with wave.open(str(ROOT/'assets'/'audio'/name),'wb') as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(RATE);out.writeframes(data.tobytes())


def turbine(duration,start,end,seed):
    rng=np.random.default_rng(seed);t=np.arange(int(duration*RATE))/RATE
    progress=t/duration
    pitch=start+(end-start)*progress**.7
    phase=2*np.pi*np.cumsum(pitch)/RATE
    whine=np.sin(phase)+.35*np.sin(2*phase+.4)+.15*np.sin(3.01*phase)
    noise=lowpass(rng.standard_normal(t.size),400+2600*progress)
    rumble=lowpass(rng.standard_normal(t.size),120.)
    return t,progress,whine,noise,rumble


def prepare():
    t,p,whine,noise,rumble=turbine(1.0,260.,980.,1801)
    envelope=np.clip(t/.08,0,1)*np.clip((1.0-t)/.12,0,1)*(0.5+.5*p)
    write('shark-spool-v1.wav',(whine*.22+noise*2.2+rumble*3.)*envelope)
    t,p,whine,noise,rumble=turbine(.8,900.,700.,1802)
    envelope=np.clip(t/.02,0,1)*np.exp(-2.2*t)
    write('shark-rush-v1.wav',(whine*.15+noise*3.+rumble*4.)*envelope)


if __name__=='__main__':prepare()
