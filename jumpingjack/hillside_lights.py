"""Sunset lights on the three scrolling planes of Hollywood Hills."""
from math import sin

import pygame as pg

from jumpingjack.backlot_lights import projector_beam
from jumpingjack.royal_hall_lights import glow
from jumpingjack.tower_lights import CityLights
from jumpingjack.art_deco_lights import illuminated_glass


def sign_letters(face,min_area):
    """Keep the pale faces of the sign, excluding the steelwork."""
    mask=pg.mask.from_threshold(face,(255,255,255,255),(55,95,139,12))
    letters=pg.mask.Mask(face.get_size())
    for component in mask.connected_components(min_area):
        letters.draw(component,(0,0))
    return letters.to_surface(setcolor=(255,249,204,205),unsetcolor=(0,0,0,0)).convert_alpha()


def sign_reflection(native,letters,left,top,time):
    width,height=letters.get_size()
    if left>=1920 or left+width<=0:return
    scale=width/1440
    center=((time%9)*270-420)*scale
    step=round(16*scale)
    for x in range(0,width,step):
        distance=(x+step*.5-center)/(340*scale)
        if abs(distance)<1 and -step<left+x<1920:
            native.blit_faded(letters,(left+x,top),(x,0,step,height),160*(1-distance**2)**3)


class HillsideLights:
    def __init__(self,panorama,sign):
        self.view=pg.Rect(0,800,panorama.get_width(),280)
        self.city=CityLights(panorama,[[self.view]],range(800,1080,40))
        self.sun=glow((860,510),(255,182,65))
        self.halo=glow((206,188),(255,166,52))
        self.lens=glow((66,72),(255,245,177))
        self.left=pg.transform.flip(projector_beam(),False,True)
        self.right=pg.transform.flip(self.left,True,False)
        self.letters=sign_letters(sign.subsurface((560,0,1440,440)),1500)
        self.images=[self.city.glint,self.sun,self.halo,self.lens,self.left,self.right,self.letters]

    def skyline(self,native,offset,time):
        self.city.draw(native,self.view,0,time,offset)
        native.blit_faded(self.sun,(3118-offset,409),self.sun.get_rect(),64+34*sin(.67*time))

    def sign(self,native,left,top,time):
        sign_reflection(native,self.letters,left+560,top,time)

    def fixture(self,native,left,top,kind,phase,time):
        if kind=='tower':
            if left+975<=0 or left-729>=1920:return
            for i,(x,y) in enumerate(((39,45),(122,35),(207,45))):
                t=1.36*time+phase+i*1.9
                power=.78*sin(t)+.22*sin(3.2*t)
                if i!=1:
                    beam=self.left if i==0 else self.right
                    origin=left+x-(beam.get_width() if i==0 else 0)
                    native.blit_faded(beam,(origin,top+y-348),beam.get_rect(),131+72*power)
                self._lamp(native,left+x,top+y,power)
        elif -206<left<1920:
            t=1.8*time+phase
            self._lamp(native,left+103,top+140,.72*sin(t)+.19*sin(t*2.7)+.09*sin(t*6.4))

    def _lamp(self,native,x,y,power):
        native.blit_faded(self.halo,(x-103,y-94),self.halo.get_rect(),105+77*power)
        native.blit_faded(self.lens,(x-33,y-36),self.lens.get_rect(),130+94*power)


class PyroclasteLights:
    """Fixed view from the Hollywood terrace, behind the dais and combatants."""
    def __init__(self,plate):
        self.view=pg.Rect(960,668,960,120)
        self.city=CityLights(plate,[[self.view]],range(668,788,40))
        self.sun=glow((700,362),(255,188,70))
        self.letters=sign_letters(plate.subsurface((164,190,240,94)),100)
        self.halo=glow((174,178),(255,159,44))
        self.pool=glow((196,42),(255,180,69))
        self.images=[self.city.glint,self.sun,self.letters,self.halo,self.pool]
        self.lamps=[]
        for x,y,phase,w,h in ((350,822,.3,28,34),(884,822,2.7,28,34),(1410,822,4.2,28,34),
                              (17,187,1.5,10,52),(6,729,5.6,8,44)):
            area=(x-w//2,y-h//2,w,h)
            glass=illuminated_glass(plate,area)
            self.images.append(glass)
            self.lamps.append((x,y,phase,glass,area[:2]))

    def draw(self,native,time):
        self.city.draw(native,self.view,0,time)
        native.blit_faded(self.sun,(1192,412),self.sun.get_rect(),64+34*sin(.67*time))
        sign_reflection(native,self.letters,164,190,time)
        for x,y,phase,glass,position in self.lamps:
            t=1.8*time+phase
            pulse=.72*sin(t)+.19*sin(t*2.7)+.09*sin(t*6.4)
            native.blit_faded(self.halo,(x-87,y-89),self.halo.get_rect(),96+68*pulse)
            native.blit_faded(glass,position,glass.get_rect(),112+91*pulse)
            if y==822:
                native.blit_faded(self.pool,(x-98,934),self.pool.get_rect(),92+67*pulse)
