"""Lights on the three independent planes of the Manhattan tower."""
from math import sin,tau
from random import Random

import pygame as pg

from jumpingjack.art_deco_lights import illuminated_glass
from jumpingjack.royal_hall_lights import glow


class SkylineLights:
    def __init__(self,positions):
        self.positions=positions
        self.beacon=glow((29,29),(255,46,36))
        self.core=glow((7,7),(255,200,170))
        self.images=[self.beacon,self.core]

    def skyline(self,native,boundary,time):
        for x,y,phase in self.positions:
            pulse=max(0,sin(time*3.1+phase))**5
            for image in (self.beacon,self.core):
                rect=image.get_rect(center=(x,y))
                height=min(rect.h,boundary-rect.top)
                if height>0:native.blit_faded(image,rect.topleft,(0,0,rect.w,height),pulse*255)


class TowerLights(SkylineLights):
    def __init__(self,walls,terrace):
        super().__init__(((502,44,0),(1210,123,1.8),(1722,205,4.2)))
        self.registers=[[] for _ in walls]
        self.roof=[]
        for index,centers in ((0,((456,447),(1479,447))),
                              (1,((440,447),(1463,447))),
                              (3,((706,506),(1213,510)))):
            for side,(x,y) in enumerate(centers):
                self.fixture(self.registers[index],walls[index],x,y,
                             (38,81) if index==3 else (88,76),index*1.7+side*2.35)
        self.fixture(self.roof,terrace,118,140,(21,23),.63)
        pool=glow((166,53),(255,177,70))
        self.images.append(pool)
        self.roof.append((pool,76,315,.63,87,56))

    def fixture(self,group,source,x,y,size,phase):
        w,h=size
        glass=illuminated_glass(source,(x-w//2,y-h//2,w,h))
        halo=glow((188+w,186+h),(255,167,61))
        self.images.extend((halo,glass))
        for sprite,mean,depth in ((halo,79,51),(glass,104,86)):
            group.append((sprite,x-sprite.get_width()//2,y-sprite.get_height()//2,phase,mean,depth))

    @staticmethod
    def draw(native,group,left,top,time):
        for sprite,x,y,phase,mean,depth in group:
            t=time*(1.55+.08*phase)+phase
            pulse=.72*sin(t)+.2*sin(2.8*t)+.08*sin(7*t)
            native.blit_faded(sprite,(left+x,top+y),sprite.get_rect(),mean+depth*pulse)

class CityLights:
    """Pick lit windows once, then clip their glints to the moving panes."""
    def __init__(self,panorama,panes,rows=None):
        self.glint=glow((11,13),(255,202,100))
        if rows is None:rows=range(610,panorama.get_height()-40,40)
        rng=Random(1616)
        self.columns={}
        for register in panes:
            for pane in register:
                key=(pane.x,pane.width)
                if key in self.columns:continue
                lights=[]
                for top in rows:
                    for left in range(pane.left,pane.right-30,32):
                        if rng.random()<.54:continue
                        best=0
                        for y in range(top,top+40,4):
                            for x in range(left,left+32,4):
                                r,g,b,_=panorama.get_at((x,y))
                                if r>155 and g>108 and r-b>36 and r+g>best:
                                    best=r+g;center=(x,y)
                        if best:lights.append((*center,rng.uniform(0,tau)))
                self.columns[key]=lights

    def draw(self,native,pane,offset,time,scroll_x=0):
        for x,y,phase in self.columns[pane.x,pane.width]:
            if not -6<=x-scroll_x<1926:continue
            sy=y-offset
            if not pane.top-6<=sy<pane.bottom+6:continue
            intensity=max(0,sin(time*(.6+.1*phase)+phase))**3
            if intensity>0:
                rect=self.glint.get_rect(center=(x,sy))
                crop=rect.clip(pane)
                native.blit_faded(self.glint,(crop.left-scroll_x,crop.top),crop.move(-rect.x,-rect.y),185*intensity)


class ArenaLights(SkylineLights):
    """Fixed view from the M-16 terrace, in native arena coordinates."""
    def __init__(self,plate):
        super().__init__(((698,505,0),(1233,592,1.8),(1738,644,4.2)))
        self.view=pg.Rect(168,574,1664,240)
        self.city=CityLights(plate,[[self.view]],range(self.view.top,self.view.bottom,40))
        halo=glow((123,140),(255,163,48))
        pool=glow((134,39),(255,181,74))
        self.images.extend((self.city.glint,halo,pool))
        self.sources=[]
        for index,x in enumerate((176,455,712,970,1225,1483,1814)):
            phase=index*2.39%tau
            glass=illuminated_glass(plate,(x-11,852,22,50))
            self.images.append(glass)
            self.sources.extend(((halo,x-61,811,phase,83,60),
                                 (glass,x-11,852,phase,104,86),
                                 (pool,x-67,934,phase,89,68)))
        for x,y,w,h,phase in ((56,0,85,91,2.1),(84,320,34,547,4.5),(1849,462,37,396,.7)):
            glass=illuminated_glass(plate,(x,y,w,h))
            self.images.append(glass)
            self.sources.append((glass,x,y,phase,77,64))

    def draw(self,native,time):
        self.city.draw(native,self.view,0,time)
        self.skyline(native,1080,time)
        TowerLights.draw(native,self.sources,0,0,time)
