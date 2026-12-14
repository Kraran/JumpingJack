"""The two bronze leaves in the Tartarus painting and the walk beyond them."""
import math
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.temple_exit import TempleExit,APPROACH,TURN,CLIMB,DURATION,smooth
from jumpingjack.hades_levels import LEVELS


class TartarusExit(TempleExit):
    def begin(self,hero):
        super().begin(hero)
        hero.face=1 if hero.x<=LEVELS[4].SUMMIT[0] else -1

    def update(self,dt,hero):
        self.previous_elapsed=self.elapsed
        self.elapsed=min(DURATION,self.elapsed+dt)
        hero.px,hero.py=hero.x,hero.y
        x,y=LEVELS[4].SUMMIT
        hero.x=self.start_x+(x-self.start_x)*smooth(self.elapsed/APPROACH)
        depth=smooth((self.elapsed-APPROACH-TURN)/CLIMB)
        hero.y=y-49*depth
        hero.vx=(hero.x-hero.px)/dt if dt else 0.
        if self.elapsed>=APPROACH:hero.face=1
        return self.elapsed>=DURATION


class TartarusDoors:
    # Exact opening inside the stone jambs on background-4.png.
    area=pg.Rect(887,265,168,212)

    def __init__(self,directory,background):
        w,h=self.area.size
        arena=pg.transform.smoothscale(load_image(directory/'arena-vista.png').convert(),(w,h))
        # Recess the distant arena behind a dark lintel and two jambs.
        for y in range(h):
            for x in range(w):
                light=.36+.55*smooth(min(x,w-1-x,y,h-1-y)/28)
                arena.set_at((x,y),tuple(round(c*light) for c in arena.get_at((x,y))[:3]))
        closed=background.subsurface(self.area)
        self.atlas=pg.Surface((w*10,h*8)).convert()
        self.cells=[]
        for i in range(80):
            cell=pg.Rect(i%10*w,i//10*h,w,h)
            self.cells.append(cell)
            pose=self.atlas.subsurface(cell)
            pose.blit(arena,(0,0))
            angle=1.46*i/79
            # Perspective projection around each fixed outer hinge.
            span=w//2*math.cos(angle)/(1+.28*math.sin(angle))
            for col in range(round(span)):
                u=(col+.5)/(w//2*math.cos(angle)-.28*(col+.5)*math.sin(angle))
                sx=min(w//2-1,round(u*w/2-.5))
                inset=round(h*.5*(1-1/(1+.28*u*math.sin(angle))))
                for src,dst in ((sx,col),(w-1-sx,w-1-col)):
                    strip=pose.subsurface((dst,inset,1,h-2*inset))
                    pg.transform.scale(closed.subsurface((src,0,1,h)),strip.get_size(),strip)
                    shade=round(255-135*math.sin(angle)*(.5+.5*u))
                    strip.fill((shade,)*3,special_flags=pg.BLEND_RGB_MULT)

    def draw(self,native,ending,alpha,offset):
        t=ending.previous_elapsed+(ending.elapsed-ending.previous_elapsed)*alpha
        index=round(79*smooth((t-.08)/1.52))
        native.blit(self.atlas,(self.area.x,self.area.y-offset),self.cells[index])
