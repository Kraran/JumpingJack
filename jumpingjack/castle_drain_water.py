"""Prebaked falling water and small splashes, locked to the castle drains."""
import math
import pygame as pg
from jumpingjack import baked_art
from jumpingjack.rendering import pixel

FRAMES=48
PERIOD=1.6
# Original illustration coordinates: water only, below the fixed stone lips.
CHANNELS=(
    (((924,579),(954,579),(949,600),(942,617),(968,623),(965,634),
      (933,642),(901,650),(879,661),(840,670),(837,657),(875,648),
      (887,636),(915,624),(922,611)),(933,624)),
    (((1540,579),(1565,579),(1561,605),(1560,620),(1584,625),(1581,635),
      (1541,644),(1518,655),(1490,666),(1463,671),(1460,659),
      (1503,645),(1521,629),(1539,617)),(1550,624)))


BAKE='bavaria-drain-water'


class CastleDrainWater:
    def __init__(self,source,fitted,world_x,world_y):
        baked=baked_art.load(BAKE,inputs=list(fitted.get_size()))
        if baked is not None and len(baked[0])==len(CHANNELS):
            self.images=baked[0];self.outlets=[]
            for index,(atlas,(x,y)) in enumerate(zip(self.images,baked[1])):
                self.outlets.append((atlas,world_x+x,world_y+y,atlas.get_width(),atlas.get_height()//FRAMES,index*.37))
        else:self.compute(source,fitted,world_x,world_y)

    def compute(self,source,fitted,world_x,world_y):
        bounds=source.get_bounding_rect(min_alpha=32)
        scale_x=fitted.get_width()/bounds.w;scale_y=fitted.get_height()/bounds.h
        self.outlets=[];self.images=[]
        for index,(channel,impact) in enumerate(CHANNELS):
            points=[(round((x-bounds.x)*scale_x),round((y-bounds.y)*scale_y)) for x,y in channel]
            area=pg.Rect(min(x for x,y in points)-3,min(y for x,y in points),
                         max(x for x,y in points)-min(x for x,y in points)+7,
                         max(y for x,y in points)-min(y for x,y in points)+5)
            base=fitted.subsurface(area).copy()
            mask=pg.Surface(area.size,pg.SRCALPHA)
            pg.draw.polygon(mask,(255,255,255,255),[(x-area.x,y-area.y) for x,y in points])
            # Cool pale painted water is distinct from the warm limestone.
            # The polygon also excludes nearby pale stones and the grille.
            for y in range(area.h):
                for x in range(area.w):
                    r,g,b,_a=base.get_at((x,y))
                    cool=max(0,min(1,(b-r+2)/12))*max(0,min(1,(b-90)/55))
                    alpha=round(235*cool*min(1,y/3)) if mask.get_at((x,y)).a else 0
                    mask.set_at((x,y),(255,255,255,alpha))
            atlas=pg.Surface((area.w,area.h*FRAMES),pg.SRCALPHA).convert_alpha()
            ix=round((impact[0]-bounds.x)*scale_x)-area.x
            iy=round((impact[1]-bounds.y)*scale_y)-area.y
            for frame in range(FRAMES):
                phase=frame/FRAMES*math.tau
                image=pg.Surface(area.size,pg.SRCALPHA)
                for y in range(area.h):
                    for x in range(area.w):
                        alpha=mask.get_at((x,y)).a
                        if not alpha:continue
                        sx=max(0,min(area.w-1,x+round(math.sin(phase*2-y*.33)*min(1,y/5))))
                        sy=max(0,min(area.h-1,y+round(math.sin(phase*3-y*.32))))
                        if mask.get_at((sx,sy)).a<80:sx,sy=x,y
                        r,g,b,_a=base.get_at((sx,sy))
                        pulse=.5+.5*math.sin(phase*3-y*.48+x*.18)
                        gain=.73+.52*pulse+.035*math.sin(phase*5-y*.8+x*.3)
                        image.set_at((x,y),(min(255,round(r*gain)),min(255,round(g*gain)),
                                           min(255,round(b*gain)),alpha))
                # Falling droplets and low rings remain close to the impact.
                for mote in range(5):
                    t=(frame/FRAMES+mote/5)%1
                    direction=-1 if mote%2 else 1
                    x=round(ix+direction*(3+11*t));y=round(iy-17*t*(1-t))
                    opacity=round(145*math.sin(t*math.pi))
                    pg.draw.line(image,(209,229,229,opacity),(x,y),(x,y+1))
                radius=5+round(8*(frame/FRAMES))
                pg.draw.arc(image,(194,220,220,round(75*(1-frame/FRAMES))),
                            (ix-radius,iy+1,radius*2,4),0,math.pi,1)
                atlas.blit(image,(0,frame*area.h))
            self.outlets.append((atlas,world_x+area.x,world_y+area.y,area.w,area.h,index*.37))
            self.images.append(atlas)
        baked_art.record(BAKE,self.images,[[x-world_x,y-world_y] for _atlas,x,y,*_rest in self.outlets],
                         list(fitted.get_size()))

    def draw(self,native,camera,time):
        offset=pixel(camera*.48)
        for atlas,x,y,width,height,delay in self.outlets:
            left=x-offset
            if left>=1920 or left+width<=0:continue
            phase=((time+delay)%PERIOD)/PERIOD*FRAMES
            frame=int(phase);opacity=pixel((phase-frame)*255)
            native.blit(atlas,(left,y),(0,frame*height,width,height))
            if opacity:
                native.blit_faded(atlas,(left,y),(0,((frame+1)%FRAMES)*height,width,height),opacity)
