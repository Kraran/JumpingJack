"""Render the original four-note achievement chime (standard library only)."""
from array import array
from math import exp,sin,tau
from pathlib import Path
import wave

RATE=44100
NOTES=((0,659.255),(.09,830.609),(.18,987.767),(.32,1318.51))


def render():
    samples=array('h')
    for frame in range(round(1.55*RATE)):
        value=0.
        for start,freq in NOTES:
            t=frame/RATE-start
            if t<0:continue
            phase=tau*t*freq
            env=min(1.,t/.006)*exp(-4.4*t)
            value+=env*(sin(phase)+.28*sin(2.003*phase)+.11*sin(3.96*phase)*exp(-9*t))
        samples.append(round(value*6600*min(1,(1.55-frame/RATE)/.13)))
    return samples


if __name__=='__main__':
    with wave.open(str(Path(__file__).resolve().parents[1]/'assets/audio/achievement.wav'),'wb') as sound:
        sound.setparams((1,2,RATE,0,'NONE',''))
        sound.writeframes(render().tobytes())
