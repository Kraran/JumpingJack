"""Bake secret-area breakables, their ballistic fragments and stereo effects."""
import math
import os
from pathlib import Path
import random
import sys
import wave

os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import numpy as np
import pygame as pg

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from jumpingjack.royal_barrel import ANCHOR,CELL,SECRET_PROPS
from jumpingjack.vase import BREAK_FRAMES,BREAK_TIME

ASSETS=ROOT/'assets'
CX,FLOOR=ANCHOR


def fragments(sprite,kind,rng):
    """Fracture the body along irregular seams, reserving the detachable hardware."""
    y,x=np.mgrid[:96,:57]
    sites=[(i+rng.randrange(-5,6),j+rng.randrange(-5,6))
           for j in range(8,96,16) for i in range(7,57,14)]
    labels=np.argmin([(x-a)**2+(y-b)**2 for a,b in sites],axis=0)
    if kind=='amphora':
        labels[y<13]=100
        edge=np.minimum(x,56-x)
        handle=(y>=13)&(y<43)&(edge<np.interp(y,[13,25,32,43],[17,16,8,4]))
        labels[handle]=101+(x[handle]>28)
    elif kind=='reliquary':
        chain=(abs(x-28)<19)&(abs(y-(74-.042*(x-28)**2))<4)
        labels[chain]=100+(x[chain]-9)//6
    else:
        labels[np.hypot(x-28,y-45)<17]=100
        for i,(a,b) in enumerate(((5,7),(15,6),(41,6),(51,7),(5,89),(51,89))):
            labels[np.hypot(x-a,y-b)<3]=101+i
    for label in sorted(np.unique(labels)):
        piece=sprite.copy()
        alpha=pg.surfarray.pixels_alpha(piece)
        alpha[labels.T!=label]=0
        del alpha
        box=piece.get_bounding_rect(10)
        if not box.w:continue
        dx=box.centerx-28
        side=1 if dx>0 else -1
        vx=side*rng.uniform(29,93)
        vy=-rng.uniform(68,210)
        spin=rng.uniform(-490,490)
        wheel=kind=='tank' and label==100
        if wheel:vx,vy,spin=111,-170,-630
        elif kind=='amphora' and label==100:vx,vy,spin=-78,-287,390
        elif label>=100:vy=-rng.uniform(185,258)
        yield piece.subsurface(box).copy(),dx,box.centery-96,vx,vy,spin,wheel


def particles(frame,kind,t):
    rng=random.Random(437)
    layer=pg.Surface(CELL,pg.SRCALPHA)
    if kind=='amphora' and t<.34:
        for i in range(13):
            angle=i*math.tau/13
            radius=12+t*rng.uniform(140,268)
            path=[]
            for j in range(5):
                a=angle+.072*math.sin(j*4+31*t)
                r=radius+j*4
                path.append((round(CX+math.cos(a)*r),round(FLOOR-51+math.sin(a)*r*.45)))
            opacity=round(255*(1-t/.34))
            pg.draw.lines(layer,(41,153,255,opacity),False,path,4)
            pg.draw.lines(layer,(211,253,255,opacity),False,path,2)
    elif kind=='reliquary':
        # Two curling wisps with a diffuse halo and a fading, tapered tail.
        y,x=np.mgrid[:CELL[1],:CELL[0]]
        height=FLOOR-41-y
        glow=np.zeros(CELL[::-1])
        lag=(145*t-height)/62
        width=3+6*np.clip(1-lag,0,1)
        for side in (-1,1):
            dx=x-CX-side*(9*np.sin(height*.117-t*5)+4)-6*np.sin(height*.065)
            d=(dx/width)**2+(np.minimum(lag,0)*5)**2
            glow+=np.exp(-d)*.8+np.exp(-d*.17)*.25
        glow*=np.clip(1-lag,0,1)*np.clip((height+15)/15,0,1)*(1-t/BREAK_TIME)**.55
        glow*=np.clip(y/18,0,1)
        rgba=np.stack((144+83*glow,45+125*glow,np.full_like(glow,255),290*glow),axis=-1)
        layer=pg.image.frombytes(np.clip(rgba,0,255).astype('uint8').tobytes(),CELL,'RGBA')
    elif kind=='tank':
        for _ in range(110):
            age=t-rng.uniform(0,.17)
            vx=rng.uniform(-137,137)
            vy=rng.uniform(-405,-168)
            a=CX+round(vx*age)
            b=FLOOR-49+round(vy*age+540*age*age)
            if age<0 or b>=FLOOR-4:continue
            end=(a+round(vx*.021),min(FLOOR-3,b+round((vy+1080*age)*.021)))
            pg.draw.line(layer,(67,171,239,163),(a,b),end,4)
            pg.draw.line(layer,(214,251,255,225),(a,b),end,2)
    frame.blit(layer,(0,0))


def bake(kind):
    source=pg.image.load(ASSETS/f'{kind}-v1.png').convert_alpha()
    sprite=pg.transform.smoothscale(source.subsurface(source.get_bounding_rect(64)),(57,96))
    pg.image.save(sprite,ASSETS/f'{kind}-intact-v1.png')
    parts=list(fragments(sprite,kind,random.Random(882)))
    atlas=pg.Surface((8*CELL[0],5*CELL[1]),pg.SRCALPHA)
    for i in range(BREAK_FRAMES):
        frame=pg.Surface(CELL,pg.SRCALPHA)
        t=i*BREAK_TIME/(BREAK_FRAMES-1)
        if not i:frame.blit(sprite,(CX-28,FLOOR-96))
        else:
            for piece,x,y,vx,vy,spin,wheel in parts:
                # Settle fragments at impact. The wheel rebounds and rolls on.
                hit=(-vy+math.sqrt(vy*vy-2160*(y+piece.get_height()/2)))/1080
                age=min(t,hit)
                part=piece
                if kind=='tank' and not wheel and piece.get_width()>8:
                    width=round(piece.get_width()*(1-.38*min(1,t*7)))
                    part=pg.transform.smoothscale(piece,(width,piece.get_height()))
                part=pg.transform.rotozoom(part,spin*(t if wheel else age),1)
                part=part.subsurface(part.get_bounding_rect(8))
                px=CX+round(x+vx*(t if wheel else age))
                py=FLOOR+round(y+vy*age+540*age*age)
                rect=part.get_rect(center=(px,py))
                if t>=hit:
                    u=t-hit
                    rect.bottom=FLOOR-round(max(0,153*u-540*u*u)) if wheel else FLOOR
                rect.bottom=min(FLOOR,rect.bottom)
                frame.blit(part,rect)
            particles(frame,kind,t)
        atlas.blit(frame,(i%8*CELL[0],i//8*CELL[1]))
    pg.image.save(atlas,ASSETS/f'{kind}-break-v1.png')


def audio(kind):
    rate=44100
    rng=np.random.default_rng(952)
    t=np.arange(round(BREAK_TIME*rate))/rate
    mix=np.zeros((len(t),2))

    def strike(start,volume,freq,decay,noise,pan=0):
        u=np.maximum(0,t-start)
        wavelet=np.sin(math.tau*freq*u)+.42*np.sin(math.tau*freq*2.67*u)
        grit=rng.standard_normal(len(t))
        if freq<400:grit=np.convolve(grit,np.ones(12)/3.46,'same')
        signal=(wavelet+noise*grit*np.exp(-47*u))*np.exp(-decay*u)*np.minimum(1,1500*u)
        mix[:]+=volume*signal[:,None]*np.array([1-pan,1+pan])

    if kind=='amphora':
        strike(0,.8,612,32,1.3)
        for _ in range(25):
            strike(rng.uniform(.012,.43),rng.uniform(.06,.23),rng.uniform(1300,4200),34,.54,rng.uniform(-.45,.45))
        strike(.02,.22,1610,9,.1)
        strike(.727,.23,2080,32,.4,-.23)
    elif kind=='reliquary':
        for i in range(9):strike(i*.016,.78-i*.065,rng.uniform(68,165),28,1.9)
        for i in range(11):strike(.08+i*.039,.19,rng.uniform(820,2290),24,.55,rng.uniform(-.38,.38))
        breath=np.convolve(rng.standard_normal(len(t)),np.hanning(42)/4,'same')
        mix[:]+=(np.sin(math.pi*t/BREAK_TIME)**2*(.22*breath+.15*np.sin(math.tau*(305*t+157*t*t))))[:,None]
    else:
        hiss=rng.standard_normal(len(t))
        mix[:]+=(.34*(hiss-np.roll(hiss,1)*.52)*np.exp(-7*t))[:,None]
        for start,gain in ((.034,1),(.12,.45),(.45,.67),(.73,.32)):
            strike(start,gain,247,17,.75)
            strike(start,.42*gain,741,11,.24,.14)
    mix*=np.clip(np.minimum(t/.001,(BREAK_TIME-t)/.034),0,1)[:,None]
    pcm=np.rint(mix*(23500/np.max(abs(mix)))).astype('<i2')
    with wave.open(str(ASSETS/'audio'/f'{kind}-break-v1.wav'),'wb') as out:
        out.setparams((2,2,rate,0,'NONE','not compressed'))
        out.writeframes(pcm.tobytes())


if __name__=='__main__':
    pg.display.init()
    pg.display.set_mode((1,1))
    for kind in SECRET_PROPS:
        bake(kind)
        audio(kind)
    pg.quit()
