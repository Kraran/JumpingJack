"""Light looping factory smoke, preloaded and anchored in the facade plane."""
import math
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel


class ChimneySmoke:
    SIZE=(160,224)
    ORIGIN=(56,212)
    PERIOD=4.
    FRAMES=96
    COLUMNS=16
    CYCLE=2880*3
    RATIO=.48

    def __init__(self,emitters):
        self.emitters=tuple(emitters)
        puff=pg.Surface((64,64),pg.SRCALPHA)
        for y in range(64):
            for x in range(64):
                u=(x-31.5)/32;v=(y-31.5)/32;r=u*u+v*v
                if r<1:
                    texture=1+.15*math.sin(u*9+v*5)+.09*math.cos(v*13-u*4)
                    opacity=round(88*math.exp(-2.6*r)*(1-r)**.7*texture)
                    puff.set_at((x,y),(148,148,150,min(255,opacity)))
        w,h=self.SIZE
        self.atlas=pg.Surface((w*self.COLUMNS,h*(self.FRAMES//self.COLUMNS)),pg.SRCALPHA)
        for frame in range(self.FRAMES):
            phase=frame/self.FRAMES;image=pg.Surface(self.SIZE,pg.SRCALPHA)
            for index in range(8):
                age=(phase+index/8)%1
                fade=min(1.,age/.12)*(1-age)**1.3
                width=round(14+54*age);height=round(23+39*age)
                cloud=pg.transform.smoothscale(puff,(width,height))
                cloud.set_alpha(round(220*fade))
                x=self.ORIGIN[0]+34*age**1.2+7*age*math.sin(phase*math.tau-age*7)
                y=self.ORIGIN[1]-174*age
                image.blit(cloud,(round(x-width/2),round(y-height/2)))
            self.atlas.blit(image,(frame%self.COLUMNS*w,frame//self.COLUMNS*h))
        self.images=[self.atlas]

    def placements(self,camera,left=0,right=1920):
        offset=pixel(camera*SCALE*self.RATIO);w,h=self.SIZE
        first=math.floor((offset+left-w)/self.CYCLE)
        last=math.floor((offset+right+w)/self.CYCLE)
        for cycle in range(first,last+1):
            for index,(x,y) in enumerate(self.emitters):
                dest=pg.Rect(x+cycle*self.CYCLE-offset-self.ORIGIN[0],y-self.ORIGIN[1],w,h)
                visible=dest.clip(pg.Rect(left,0,right-left,1080))
                if visible.w and visible.h:yield index,dest,visible

    def draw(self,native,camera,time,left=0,right=1920):
        w,h=self.SIZE
        for index,dest,visible in self.placements(camera,left,right):
            phase=((time/self.PERIOD+index*.271)%1)*self.FRAMES
            frame=int(phase);blend=round((phase-frame)*255)
            for sample,opacity in ((frame,255-blend),((frame+1)%self.FRAMES,blend)):
                if not opacity:continue
                area=pg.Rect(sample%self.COLUMNS*w+visible.x-dest.x,
                             sample//self.COLUMNS*h+visible.y-dest.y,visible.w,visible.h)
                native.blit_faded(self.atlas,visible.topleft,area,opacity)
