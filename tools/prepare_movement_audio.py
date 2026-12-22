"""Render original mono Foley and a comparison reel. Only NumPy is needed."""
from pathlib import Path
import wave
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/audio/movement'
RATE=44100
TAU=2*np.pi
# Resonances (Hz, decay time in ms), sole scuff band, scuff decay.
SURFACES={
    'sand':([(94,29),(138,18)],(580,6200),58),
    'stone':([(154,36),(382,18),(967,11)],(260,3400),19),
    'marble':([(205,45),(773,32),(1734,27),(2937,13)],(900,6000),13),
    'wood':([(126,65),(219,57),(407,42),(738,27)],(290,1800),26),
    'concrete':([(111,32),(238,18),(493,14)],(200,4600),29),
    'metal':([(178,58),(483,85),(1127,107),(1853,65),(3149,39)],(720,5800),20),
}


class Clip:
    def __init__(self,length,seed):
        self.rng=np.random.default_rng(seed)
        self.t=np.arange(round(length*RATE))/RATE
        self.mix=np.zeros_like(self.t)

    def layer(self,start,attack,decay,gain,freq=None,band=None,bend=0):
        t=np.maximum(0,self.t-start)
        env=-np.expm1(-t/attack)*np.exp(-t/decay)
        if band:
            # Smooth band limits avoid ringing on short transients.
            f=np.fft.rfftfreq(len(t),1/RATE)
            spectrum=np.fft.rfft(self.rng.standard_normal(len(t)))
            signal=np.fft.irfft(spectrum*(1-np.exp(-(f/band[0])**4))*np.exp(-(f/band[1])**4),n=len(t))
            signal/=signal.std()
        else:
            signal=np.sin(TAU*(freq*t+bend*.024*(1-np.exp(-t/.024))))
        self.mix+=gain*env*signal

    def finish(self,level):
        x=self.mix
        x*=np.minimum(1,(self.t[-1]-self.t)/.024)
        rms=np.sqrt(np.sum(x*x)/(.1*RATE))
        return x*min(level/rms,.31/np.max(abs(x)))


def landing(surface,weight,variant):
    modes,band,decay=SURFACES[surface]
    clip=Clip(.48 if surface=='metal' else .34,104+weight*31+variant+list(SURFACES).index(surface)*283)
    pitch=(1.07-.08*weight)*(.975 if variant else 1.025)
    # Heel, then ball of the foot with a slight offset.
    for offset,gain in ((0,1),(.029+.012*variant,.41+.07*weight)):
        clip.layer(offset,.001,.027+.01*weight,gain*(.65+.26*weight),84*pitch,bend=94)
        clip.layer(offset,.0007,.001*decay,gain*(.57 if surface=='sand' else .31),band=band)
        for i,(freq,ms) in enumerate(modes):
            clip.layer(offset,.0006,ms*.001,gain*.52/(1+.53*i),freq*pitch,bend=12/(i+1))
    if surface in ('sand','concrete','stone'):
        for delay in clip.rng.uniform(.012,.14,60 if surface=='sand' else 12):
            clip.layer(delay,.0002,.002,.095*(1-delay*5),clip.rng.uniform(1400,4500),bend=700)
    if weight==2:clip.layer(.038,.009,.059,.37,61,bend=33)
    return clip.finish((.014,.028,.046)[weight])


def cues():
    fold=Clip(.46,301)
    for i,delay in enumerate((0,.052,.13,.212)):
        fold.layer(delay,.005,.033,1-.21*i,band=(175,2600-450*i))
        fold.layer(delay,.003,.026,.55,124-12*i,bend=170)
    yield 'glide_empty',fold.finish(.026)
    dry=Clip(.26,302)
    for delay,freq in ((0,263),(.08,165)):
        dry.layer(delay,.002,.031,.7,freq,bend=83)
        dry.layer(delay,.001,.019,.21,2*freq,bend=166)
        dry.layer(delay,.001,.026,.18,band=(600,3300))
    yield 'ray_empty',dry.finish(.029)
    ready=Clip(.52,303)
    for delay,freq in ((.077,1318.51),(.145,1760)):
        for ratio,gain in ((1,1),(2.01,.22),(3.04,.075)):
            ready.layer(delay,.003,.089/ratio,gain,freq*ratio)
    yield 'ray_ready',ready.finish(.018)


def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(path),'wb') as stream:
        stream.setparams((1,2,RATE,0,'NONE',''))
        stream.writeframes(np.rint(data*32767).astype('<i2').tobytes())


if __name__=='__main__':
    reel=[]
    for name,data in cues():
        save(OUT/(name+'.wav'),data)
        reel.append(np.pad(data,(0,RATE-len(data))))
    for material in SURFACES:
        for i,clip in enumerate(('land','land_medium','land_heavy')):
            for v in (0,1):
                data=landing(material,i,v)
                save(OUT/f'{clip}_{material}_{v}.wav',data)
                if v==0:reel.append(np.pad(data,(0,round(RATE*(1 if i==2 else .5))-len(data))))
    save(ROOT/'output/movement-demo.wav',np.concatenate(reel)*2.8)
