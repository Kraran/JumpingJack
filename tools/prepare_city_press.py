"""Bake metal/glass fragments and fluttering papers entirely outside game rendering."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from array import array
import math
from pathlib import Path
import random
import sys
import wave
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.royal_barrel import CELL,ANCHOR
from jumpingjack.vase import BREAK_FRAMES,BREAK_TIME


def prepare():
    root=Path(__file__).resolve().parents[1];pg.init();pg.display.set_mode((1,1))
    try:
        source=pg.image.load(str(root/'assets/new-york-press-box-v1.png')).convert_alpha()
        intact=pg.transform.smoothscale(source.subsurface(source.get_bounding_rect(min_alpha=32)),(57,96))
        pg.image.save(intact,root/'assets/new-york-press-box-intact-v1.png')
        rng=random.Random(131604);pieces=[]
        boxes=((0,0,57,19),(0,19,8,73),(49,19,8,73),(8,19,41,3),
               (8,65,41,4),(9,69,39,23),(0,92,57,4))
        for x,y,w,h in boxes:
            part=intact.subsurface((x,y,w,h)).copy()
            pieces.append((part,x+w/2-28.5,y+h/2-96,rng.uniform(-21,21),rng.uniform(-160,-110),
                           rng.choice((-1,1))*rng.uniform(75,105),'metal'))
        for n in range(5):
            paper=intact.subsurface((14+n%2*8,29+n%3*5,22,21)).copy()
            pieces.append((paper,(n-2)*6,-52+n*3,rng.uniform(-42,42),rng.uniform(-180,-125),
                           rng.uniform(-25,25),'paper'))
        for _n in range(10):
            glass=pg.Surface((9,10),pg.SRCALPHA)
            pg.draw.polygon(glass,(177,213,222,140),[(1,1),(8,3),(3,9)])
            pg.draw.lines(glass,(227,243,239,215),True,[(1,1),(8,3),(3,9)],1)
            pieces.append((glass,rng.uniform(-16,16),rng.uniform(-70,-35),rng.uniform(-68,68),
                           rng.uniform(-170,-90),rng.uniform(-180,180),'glass'))
        atlas=pg.Surface((CELL[0]*8,CELL[1]*5),pg.SRCALPHA)
        for index in range(BREAK_FRAMES):
            phase=index/(BREAK_FRAMES-1);t=phase*BREAK_TIME;frame=pg.Surface(CELL,pg.SRCALPHA)
            if index==0:frame.blit(intact,(ANCHOR[0]-57//2,ANCHOR[1]-96))
            else:
                for part,dx,dy,vx,vy,angle,material in pieces:
                    if material=='paper':
                        # Sheets sway and fold before flattening onto their support.
                        height=max(4,round(part.get_height()*(1-.78*phase)))
                        image=pg.transform.smoothscale(part,(part.get_width(),height))
                        rotation=angle*phase+65*math.sin(phase*math.tau*1.3+dx*.1)*(1-phase)
                        sway=8*math.sin(phase*math.tau*1.7+dx*.1)*(1-phase)
                    else:image=part;rotation=angle*min(1.,phase*1.9);sway=0
                    fragment=pg.transform.rotozoom(image,rotation,1)
                    bounds=fragment.get_bounding_rect(min_alpha=8)
                    if not bounds.w:continue
                    fragment=fragment.subsurface(bounds)
                    cx=ANCHOR[0]+dx+vx*t+sway
                    cy=min(ANCHOR[1]-fragment.get_height()/2,ANCHOR[1]+dy+vy*t+450*t*t)
                    rect=fragment.get_rect(center=(round(cx),round(cy)));rect.bottom=min(rect.bottom,ANCHOR[1])
                    frame.blit(fragment,rect)
            atlas.blit(frame,(index%8*CELL[0],index//8*CELL[1]))
        pg.image.save(atlas,root/'assets/new-york-press-box-break-v1.png')
        data=array('h');rate=44100;noise=random.Random(131605)
        for i in range(round(.48*rate)):
            t=i/rate
            hit=(.5*noise.uniform(-1,1)+.5*math.sin(math.tau*233*t))*math.exp(-t*45)
            glass=sum(.13*math.sin(math.tau*f*t)*math.exp(-max(0,t-.025)*(14+j*3))
                      for j,f in enumerate((2213,3091,4177))) if t>.025 else 0
            rustle=.11*noise.uniform(-1,1)*math.sin(math.pi*t/.48)**2
            value=(hit+glass+rustle)*min(1,t/.001)*min(1,(.48-t)/.02)
            sample=round(max(-1,min(1,value))*7500);data.extend((sample,sample))
        with wave.open(str(root/'assets/audio/city-press-break-v1.wav'),'wb') as audio:
            audio.setparams((2,2,rate,0,'NONE','not compressed'));audio.writeframes(data.tobytes())
        print('Prepared press box, 40 animation frames and stereo sound')
    finally:pg.quit()


if __name__=='__main__':prepare()
