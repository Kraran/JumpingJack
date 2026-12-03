"""Rare, terrain-following sand lifts, baked once and driven by level time."""
import math
import random
from dataclasses import dataclass
import pygame as pg
from jumpingjack.desert_level import LENGTH,RIVER,ROCKS
from jumpingjack.terrain import sand_height
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel


@dataclass(frozen=True)
class GustSite:
    x:float
    start:float
    atlas:object


class SandGusts:
    PERIOD=28.
    DURATION=1.9
    FRAMES=48
    CELL=(128,160)
    PIVOT=(40,96)

    def __init__(self):
        self.sites=[]
        for index in range(math.ceil(LENGTH/800)):
            rng=random.Random(2042+index*917)
            x=240+index*800+rng.uniform(-100,100)
            if x>LENGTH-200 or RIVER[0]-90<x<RIVER[1]+90:continue
            if any(left-90<x<left+width+90 for left,_,width in ROCKS):continue
            start=4+(index%4)*6+rng.random()
            self.sites.append(GustSite(x,start,self.make_atlas(x,rng)))
        self.images=[site.atlas for site in self.sites]

    def make_atlas(self,x,rng):
        w,h=self.CELL;ox,oy=self.PIVOT
        atlas=pg.Surface((w*8,h*6),pg.SRCALPHA).convert_alpha()
        grains=[(rng.uniform(-18,8),rng.uniform(19,36),rng.uniform(6,23),rng.uniform(0,.3),rng.random())
                for _ in range(92)]
        for frame in range(1,self.FRAMES-1):
            u=frame/(self.FRAMES-1);envelope=math.sin(u*math.pi)**1.1
            image=pg.Surface(self.CELL,pg.SRCALPHA)
            for dx,speed,lift,delay,seed in grains:
                age=(u-delay)/(1-delay)
                if not 0<age<1:continue
                drift=dx+speed*age+7*age*age
                rise=math.sin(age*math.pi)*lift
                px=pixel(ox+drift*SCALE)
                py=pixel(oy+(sand_height(x+drift)-sand_height(x)-rise)*SCALE)
                alpha=round(195*envelope*math.sin(age*math.pi))
                if seed<.35:
                    pg.draw.ellipse(image,(247,217,166,round(alpha*.36)),(px-12,py-3,24,6))
                pg.draw.line(image,(253,229,181,alpha),(px-3,py+1),(px+1,py),2)
                if seed>.72:pg.draw.circle(image,(255,228,177,round(alpha*.8)),(px,py-1),1)
            atlas.blit(image,(frame%8*w,frame//8*h))
        return atlas

    def draw(self,canvas,camera,time):
        w,h=self.CELL;ox,oy=self.PIVOT
        for site in self.sites:
            if not -100<site.x-camera<1380:continue
            age=(time-site.start)%self.PERIOD
            if age>=self.DURATION:continue
            phase=age/self.DURATION*(self.FRAMES-1);frame=int(phase);weight=phase-frame
            point=(pixel((site.x-camera)*SCALE)-ox,pixel(sand_height(site.x)*SCALE)-oy)
            for index,opacity in ((frame,1-weight),(min(frame+1,self.FRAMES-1),weight)):
                if opacity:
                    canvas.native.blit_faded(site.atlas,point,(index%8*w,index//8*h,w,h),round(opacity*255))


class DuneDrifts(SandGusts):
    """Small moving grain fields within the visible body of the sand."""
    PERIOD=36.
    DURATION=2.6
    FRAMES=32
    CELL=(192,224)
    PIVOT=(64,32)

    def __init__(self):
        super().__init__()
        self.sites=[GustSite(site.x,site.start+7,site.atlas) for site in self.sites]

    def make_atlas(self,x,rng):
        w,h=self.CELL;ox,oy=self.PIVOT
        atlas=pg.Surface((w*8,h*4),pg.SRCALPHA).convert_alpha()
        grains=[(rng.uniform(-23,8),rng.uniform(18,96),rng.uniform(18,34),rng.random(),rng.uniform(0,.2))
                for _ in range(125)]
        for frame in range(1,self.FRAMES-1):
            u=frame/(self.FRAMES-1);envelope=math.sin(u*math.pi)**1.1
            image=pg.Surface(self.CELL,pg.SRCALPHA)
            for dx,depth,speed,seed,delay in grains:
                age=(u-delay)/(1-delay)
                if not 0<age<1:continue
                drift=dx+speed*age
                y=sand_height(x+drift)+depth+5*math.sin(age*math.pi)
                if y>=755:continue
                px=pixel(ox+drift*SCALE);py=pixel(oy+(y-sand_height(x))*SCALE)
                alpha=round(186*envelope*math.sin(age*math.pi))
                # A soft warm veil and paired glints suggest loose material
                # sliding across the underlying ripples rather than sparks.
                if seed<.3:pg.draw.ellipse(image,(248,218,164,round(alpha*.34)),(px-12,py-3,24,6))
                pg.draw.line(image,(156,101,47,round(alpha*.65)),(px-5,py+3),(px+1,py+1),2)
                pg.draw.line(image,(255,235,189,alpha),(px-4,py),(px+2,py-1),2)
            for col in range(w):
                crest=sand_height(x+(col-ox)/SCALE)
                cut=math.ceil(oy+(crest+14-sand_height(x))*SCALE)
                if cut>0:pg.draw.line(image,(0,0,0,0),(col,0),(col,min(h-1,cut-1)))
            atlas.blit(image,(frame%8*w,frame//8*h))
        return atlas
