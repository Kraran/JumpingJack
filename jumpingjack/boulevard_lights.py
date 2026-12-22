"""Level 17. Native coordinates on the four facade panels, gate and ticket booth."""
from math import sin

import pygame as pg

from jumpingjack.royal_hall_lights import glow


# Wall lanterns and chandeliers behind the windows, from left to right.
FIXTURES=(
    (((537,500),(877,500),(1776,675),(2179,675)),
     ((624,467),(790,467),(707,697),(1848,345),(1977,334),(2108,345),(1977,646))),
    (((121,648),(686,648),(1828,698),(2028,698)),
     ((301,524),(403,518),(501,524),(403,779),(1753,402),(1930,410),(2112,407),
      (1644,760),(1927,659),(2177,741))),
    (((275,713),(639,713),(2091,702),(2309,702)),
     ((213,292),(213,418),(380,484),(522,485),(674,483),(457,694),
      (1729,512),(2210,514),(1876,734),(2200,721))),
    (((1615,761),(1800,761)),
     ((1719,257),(1804,257),(1995,257),(2080,257),(1738,501),(1902,501),
      (2066,501),(1913,734),(2105,734))),
    (((216,234),(684,234)),((143,279),(758,279))),
    (((110,123),(320,123)),((215,119),)),
)

# Search only inside the illuminated bands. The curved ends follow the artwork.
MARQUEES=(
    ((520,604,370,19),(1540,493,875,51),(1540,562,875,38)),
    ((90,718,590,22),),
    ((199,570,527,35),(199,624,527,23)),
    (),(),((0,62,430,14),),
)


class BoulevardLights:
    def __init__(self,panels,gate,booth):
        self.lamp=glow((115,137),(255,179,56))
        self.window=glow((158,150),(255,174,47))
        self.bulb=glow((46,34),(255,231,123))
        self.dim=glow((25,21),(142,60,8))
        self.images=[self.lamp,self.window,self.bulb,self.dim]
        self.sources={}
        for index,image in enumerate((*panels,gate,booth)):
            lamps,windows=FIXTURES[index]
            lights=[]
            for sprite,points in ((self.lamp,lamps),(self.window,windows)):
                for x,y in points:
                    lights.append((sprite,x,y,(x*.013+y*.021)%6.28))
            bulbs=[]
            for area in MARQUEES[index]:
                strip=image.subsurface(area)
                mask=pg.mask.from_threshold(strip,(255,255,255,255),(11,19,90,10))
                for r in mask.get_bounding_rects():
                    if 2<=r.w<=16 and 2<=r.h<=10 and (index==5 or r.w>=4 and r.h>=3):
                        x=area[0]+r.centerx;y=area[1]+r.centery
                        bulbs.append((x,y))
            self.sources[image]=lights,bulbs

    def draw(self,native,image,left,top,time):
        if image not in self.sources:return
        lights,bulbs=self.sources[image]
        for sprite,x,y,phase in lights:
            if not -80<left+x<2000:continue
            t=time*(1.4+.12*phase)+phase
            intensity=93+58*sin(t)+22*sin(t*2.35)
            rect=sprite.get_rect(center=(left+x,top+y))
            native.blit_faded(sprite,rect.topleft,sprite.get_rect(),intensity)
        for x,y in bulbs:
            if not -23<left+x<1943:continue
            # A continuous travelling wave, with the two rows slightly offset.
            wave=sin(time*4.2-x*.022+y*.014)
            sprite=self.bulb if wave>0 else self.dim
            rect=sprite.get_rect(center=(left+x,top+y))
            native.blit_faded(sprite,rect.topleft,sprite.get_rect(),abs(wave)*220)
