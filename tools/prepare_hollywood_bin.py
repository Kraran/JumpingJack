"""Bake the lid, torn galvanized panels and paper scraps before game startup."""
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
        image=pg.image.load(str(root/'assets/hollywood-metal-bin-v1.png')).convert_alpha()
        intact=pg.transform.smoothscale(image.subsurface(image.get_bounding_rect(min_alpha=32)),(57,96))
        pg.image.save(intact,root/'assets/hollywood-metal-bin-intact-v1.png')
        rng=random.Random(172004);parts=[]
        # The lid is a single recognizable piece and leaves the body first.
        lid=intact.subsurface((0,0,57,25)).copy()
        parts.append((lid,0.,-83.5,48.,-220.,0.,'lid'))
        for col in range(5):
            left=round(col*57/5);right=round((col+1)*57/5)
            for top,bottom in ((25,59),(59,89),(89,96)):
                fragment=intact.subsurface((left,top,right-left,bottom-top)).copy()
                parts.append((fragment,(left+right)/2-28.5,(top+bottom)/2-96,
                    rng.uniform(-34,34),rng.uniform(-165,-110),rng.choice((-1,1))*rng.uniform(74,106),'metal'))
        for n in range(3):
            paper=pg.Surface((11,8),pg.SRCALPHA)
            pg.draw.polygon(paper,(223,210,179,255),[(1,0),(10,2),(9,7),(0,6)])
            pg.draw.line(paper,(137,128,108,200),(2,3),(8,4))
            parts.append((paper,(n-1)*10,-55+n*8,rng.uniform(-42,42),-155.,rng.uniform(-20,20),'paper'))
        atlas=pg.Surface((CELL[0]*8,CELL[1]*5),pg.SRCALPHA)
        for index in range(BREAK_FRAMES):
            phase=index/(BREAK_FRAMES-1);t=phase*BREAK_TIME;frame=pg.Surface(CELL,pg.SRCALPHA)
            if not index:frame.blit(intact,(ANCHOR[0]-57//2,ANCHOR[1]-96))
            else:
                for part,dx,dy,vx,vy,angle,material in parts:
                    if material=='lid':rotation=-240*phase*(1-phase)-12*phase
                    elif material=='paper':rotation=angle*phase+70*math.sin(phase*math.tau+dx*.1)*(1-phase)
                    else:rotation=angle*min(1.,phase*1.9)
                    fragment=pg.transform.rotozoom(part,rotation,1)
                    bounds=fragment.get_bounding_rect(min_alpha=8)
                    if not bounds.w:continue
                    fragment=fragment.subsurface(bounds)
                    cx=ANCHOR[0]+dx+vx*t
                    cy=min(ANCHOR[1]-fragment.get_height()/2,ANCHOR[1]+dy+vy*t+450*t*t)
                    rect=fragment.get_rect(center=(round(cx),round(cy)));rect.bottom=min(rect.bottom,ANCHOR[1])
                    frame.blit(fragment,rect)
            atlas.blit(frame,(index%8*CELL[0],index//8*CELL[1]))
        pg.image.save(atlas,root/'assets/hollywood-metal-bin-break-v1.png')
        samples=array('h');rate=44100;noise=random.Random(172005)
        for i in range(round(.55*rate)):
            t=i/rate;value=0.
            for delay,gain,pitch in ((0,1,280),(.115,.65,480),(.29,.35,620)):
                age=t-delay
                if age>=0:
                    value+=gain*(.45*noise.uniform(-1,1)*math.exp(-age*65)+
                        .34*math.sin(math.tau*pitch*age)*math.exp(-age*22)+
                        .13*math.sin(math.tau*pitch*2.71*age)*math.exp(-age*30))
            value*=min(1.,t/.001)*min(1.,(.55-t)/.02)
            sample=round(max(-1,min(1,value))*7600);samples.extend((sample,sample))
        with wave.open(str(root/'assets/audio/hollywood-bin-break-v1.wav'),'wb') as audio:
            audio.setparams((2,2,rate,0,'NONE','not compressed'));audio.writeframes(samples.tobytes())
        print('Prepared galvanized bin, 40 destruction frames and stereo clang')
    finally:pg.quit()


if __name__=='__main__':prepare()
