"""Bake the approved barrel into game-size art and an immutable destruction atlas."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from pathlib import Path
import random
import math
import wave
from array import array
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.royal_barrel import CELL,ANCHOR
from jumpingjack.vase import BREAK_TIME,BREAK_FRAMES


def add_sawdust(frame,phase):
    """Composite translucent dust without replacing the debris alpha channel."""
    dust=pg.Surface(CELL,pg.SRCALPHA)
    for puff in range(8):
        pg.draw.circle(dust,(194,151,91,round(65*(1-phase)**2)),
            (round(ANCHOR[0]+(puff-3.5)*9*(1+phase)),round(ANCHOR[1]-9-26*phase)),
            round(5+phase*9))
    frame.blit(dust,(0,0))


def prepare():
    root=Path(__file__).resolve().parents[1];pg.init();pg.display.set_mode((1,1))
    try:
        source=pg.image.load(str(root/'assets/bavaria-royal-barrel-v1.png')).convert_alpha()
        bounds=source.get_bounding_rect(min_alpha=32)
        intact=pg.transform.smoothscale(source.subsurface(bounds),(57,96))
        pg.image.save(intact,root/'assets/bavaria-royal-barrel-intact-v1.png')
        rng=random.Random(912064);pieces=[]
        # Long wooden staves, plus separate broken sections of the two blue hoops.
        bands=((25,32),(81,89))
        for col in range(7):
            left=round(col*57/7);right=round((col+1)*57/7)
            for top,bottom in ((0,25),(32,81),(89,96)):
                part=intact.subsurface((left,top,right-left,bottom-top)).copy()
                pieces.append((part,(left+right)/2-28.5,(top+bottom)/2-96,rng.uniform(-105,105)*.18,
                               rng.uniform(-170,-110),rng.choice((-1,1))*rng.uniform(73,108)))
        for top,bottom in bands:
            for left,right in ((0,19),(19,38),(38,57)):
                part=intact.subsurface((left,top,right-left,bottom-top)).copy()
                pieces.append((part,(left+right)/2-28.5,(top+bottom)/2-96,
                               rng.uniform(-130,130)*.5,rng.uniform(-170,-110),rng.uniform(-180,180)))
        atlas=pg.Surface((CELL[0]*8,CELL[1]*5),pg.SRCALPHA)
        for index in range(BREAK_FRAMES):
            phase=index/(BREAK_FRAMES-1);t=phase*BREAK_TIME
            frame=pg.Surface(CELL,pg.SRCALPHA)
            if index==0:frame.blit(intact,(ANCHOR[0]-57//2,ANCHOR[1]-96))
            else:
                for part,dx,dy,vx,vy,angle in pieces:
                    fragment=pg.transform.rotozoom(part,angle*min(1.,phase*1.9),1)
                    box=fragment.get_bounding_rect(min_alpha=8)
                    if not box.w:continue
                    fragment=fragment.subsurface(box)
                    cx=ANCHOR[0]+dx+vx*t
                    cy=min(ANCHOR[1]-fragment.get_height()/2,ANCHOR[1]+dy+vy*t+450*t*t)
                    rect=fragment.get_rect(center=(round(cx),round(cy)));rect.bottom=min(rect.bottom,ANCHOR[1])
                    frame.blit(fragment,rect)
                add_sawdust(frame,phase)
            atlas.blit(frame,(index%8*CELL[0],index//8*CELL[1]))
        pg.image.save(atlas,root/'assets/bavaria-royal-barrel-break-v1.png')
        samples=array('h');audio_rng=random.Random(912065);rate=44100
        for i in range(round(rate*.38)):
            t=i/rate;value=0.
            for delay,gain in ((0,1),(.045,.65),(.12,.35)):
                age=t-delay
                if age>=0:
                    value+=gain*(.65*audio_rng.uniform(-1,1)*math.exp(-age*64)+
                                 .35*math.sin(math.tau*(160*age-35*age*age))*math.exp(-age*32))
            value*=min(1.,t/.0015)*min(1.,(.38-t)/.015)
            sample=max(-12000,min(12000,round(value*8500)));samples.extend((sample,sample))
        with wave.open(str(root/'assets/audio/royal-barrel-break-v1.wav'),'wb') as audio:
            audio.setparams((2,2,rate,0,'NONE','not compressed'));audio.writeframes(samples.tobytes())
        print('Prepared 57x96 intact barrel and 40 destruction frames',flush=True)
    finally:pg.quit()


if __name__=='__main__':prepare()
