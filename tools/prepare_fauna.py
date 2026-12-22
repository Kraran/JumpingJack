"""Build the small resident wildlife atlas and quiet one-shot Foley."""
import os
from pathlib import Path
import sys
import wave

os.environ.setdefault('SDL_VIDEODRIVER','dummy')
import pygame as pg
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from jumpingjack.fauna import CELL,SPECIES

OUT=ROOT/'assets'/'fauna'


def atlas():
    pg.display.init()
    pg.display.set_mode((1,1))
    sheet=pg.image.load(OUT/'animals-source.png').convert_alpha()
    poses=sorted((r for r in pg.mask.from_surface(sheet,110).get_bounding_rects() if r.w>50),
                 key=lambda r:r.centery)
    assert len(poses)==20
    bird=pg.image.load(OUT/'flight-source.png').convert_alpha()
    rat=pg.image.load(OUT/'rat-source.png').convert_alpha()
    table=pg.Surface((10*CELL,2*len(SPECIES)*CELL),pg.SRCALPHA)
    for i,ratio in enumerate((.16,.25,.24,.17,.14,.12)):
        bank=[]
        for r in sorted(poses[i*4:i*4+4],key=lambda r:r.x):
            part=sheet.subsurface(r.inflate(2,2))
            bank.append((part,ratio,0))
        if SPECIES[i]=='pigeon':
            half=bird.get_width()//2
            for j,feet in enumerate((0,0,2,27)):
                part=bird.subsurface((j%2*half,j//2*half,half,half))
                part=part.subsurface(part.get_bounding_rect(96))
                bank.append((part,44/part.get_width(),feet))
        if SPECIES[i]=='rat':
            w,h=rat.get_width()//3,rat.get_height()//2
            for j in range(6):
                part=rat.subsurface((j%3*w,j//3*h,w,h))
                bank.append((part.subsurface(part.get_bounding_rect(96)),ratio,0))
        offsets=((0,0,0,0),(0,1,-1,-5),(0,1,2,2),(0,2,-2,0),(0,0,0,0),
                 (-8,-6,-8,-7,-7,-8))[i]
        for j,(part,scale,feet) in enumerate(bank):
            dims=tuple(round(n*scale) for n in part.get_size())
            # Use a contiguous buffer for SDL's premultiplication of the crop.
            pose=pg.transform.smoothscale(part.copy().premul_alpha(),dims)
            # Unpremultiply after filtering to avoid dark edges against the sky.
            a=pg.surfarray.array_alpha(pose)
            rgb=pg.surfarray.pixels3d(pose)
            rgb[:]=np.minimum(255,rgb.astype(float)*255/np.maximum(a[:,:,None],1))
            del rgb
            cell=pg.Surface((CELL,CELL),pg.SRCALPHA)
            pos=(CELL//2+(offsets[j] if j<len(offsets) else 0),52+feet)
            cell.blit(pose,pose.get_rect(midbottom=pos))
            table.blit(cell,(j*CELL,i*2*CELL))
            table.blit(pg.transform.flip(cell,True,False),(j*CELL,(i*2+1)*CELL))
        for j in (0,1):
            cell=pg.Surface((CELL,CELL),pg.SRCALPHA)
            w=(23,40,41,22,28,30)[i]-j*6
            for n in range(3):
                pg.draw.ellipse(cell,(30,19,10,(35+38*n)//(1+j)),(40-w//2+n,49+n,w-2*n,6-2*n))
            for side in range(2):table.blit(cell,((8+j)*CELL,(2*i+side)*CELL))
    pg.image.save(table,OUT/'wildlife.png')
    pg.quit()


def sounds():
    rate=44100
    rng=np.random.default_rng(413)
    t=np.arange(rate*12//10)/rate
    noise=rng.normal(size=len(t))

    def band(width):
        window=np.hanning(width)
        return np.convolve(noise,window/np.linalg.norm(window),'same')

    def envelope(start,length):
        return np.sin(np.pi*np.clip((t-start)/length,0,1))**2

    def call(pitch,roughness):
        phase=np.cumsum(pitch)*(2*np.pi/rate)
        return (np.sin(phase)+.36*np.sin(2*phase)+.19*np.sin(3*phase)+roughness*band(15))

    # Tree frog: two short, pulsing croaks. Fennec: a soft nasal chirrup.
    frog=call(634+37*np.sin(49*t)+19*band(320),.31)
    frog*=.25+.75*(.5+.5*np.sin(2*np.pi*45*t+1.6*np.sin(23*t)))**2
    frog*=envelope(.01,.17)+.76*envelope(.20,.15)
    fox=call(958+248*np.sin(19*t)+67*np.sin(106*t)+24*band(280),.29)*envelope(0,.2)
    fox+=.13*band(13)*envelope(.12,.17)
    # A quiet, falling feline trill with a breathy tail.
    pitch=np.interp(t,[0,.07,.15,.23,.37,.45,.56],[340,462,654,601,551,437,325])
    phase=np.cumsum(pitch+9*band(480)+12*np.sin(48*t))*(2*np.pi/rate)
    cat=(.52*np.sin(phase)+.74*np.sin(2*phase)+.46*np.sin(3*phase)+
         .22*np.sin(4*phase)+.14*np.sin(5*phase)+.09*band(20))
    cat*=envelope(.01,.55)**.55*(.91+.09*band(260))
    cat+=.11*band(30)*envelope(.32,.23)
    # Filtered feather strokes follow the wing cycle and soften as the bird rises.
    feathers=band(20)-.4*band(120)+.15*noise
    pigeon=sum((.8-.08*n)*envelope(.06+n*6/32,.135) for n in range(6))*feathers
    pigeon+=sum(.24*envelope(.14+n*6/32,.135) for n in range(6))*band(41)
    pigeon+=.28*call(346-120*t,0)*envelope(0,.27)
    # Uneven dry clicks and a sweep of sand as the crab scuttles away.
    crab=.16*band(12)*envelope(.08,.61)
    for n in range(9):
        age=t-.1-n*.066-rng.uniform(-.01,.01)
        crab+=np.exp(-152*np.maximum(age,0))*(age>0)*(.8*np.sin(11600*age)+.27*noise)
    # Two short squeaks followed by light footfalls on damp steel.
    pitch=np.interp(t,[0,.045,.095,.13,.159,.21],[2490,3620,2080,2450,3150,2200])
    rat=call(pitch+55*band(120),.12)*(envelope(0,.098)+.48*envelope(.124,.08))
    for n in range(8):
        rat+=.14*band(14)*envelope(.075+n*.065,.032)
    for name,effect in zip(SPECIES,(frog,fox,cat,pigeon,crab,rat),strict=True):
        end=np.flatnonzero(abs(effect)>1e-5)[-1]+100
        samples=effect[:end]
        gain=min(9200/np.max(abs(samples)),1770/np.sqrt(np.mean(samples**2)))
        if name=='rat':gain*=.52
        with wave.open(str(OUT/f'{name}.wav'),'wb') as audio:
            audio.setparams((2,2,rate,0,'NONE','not compressed'))
            audio.writeframes(np.repeat(np.rint(samples*gain).astype('<i2'),2).tobytes())


if __name__=='__main__':
    atlas()
    sounds()
