"""Warm electric lighting registered to the three East River scenery planes."""
from math import sin

import pygame as pg

from jumpingjack.royal_hall_lights import glow

# Local coordinates in the fitted quay illustrations, before camera offset.
LAMPS={
    'bridge':((851,584),(2215,498),(2816,489),(3097,476),(3700,453)),
    'original-warehouse':((561,326),),
    'sawtooth-warehouse':((756,304),(722,339)),
    'metal-transit-shed':((48,287),(1210,287)),
    'cargo-gantry':((581,141),),
    'water-tower':((196,423),),
}
PANES={
    'original-warehouse':((91,126,64,92),(80,310,76,166),(337,310,70,166)),
    'sawtooth-warehouse':((951,264,80,138),(1063,264,80,138),(1174,264,80,138)),
    'metal-transit-shed':((76,235,77,136),(585,258,61,113),(1108,235,72,136)),
    'cargo-gantry':((537,102,105,109),(655,106,47,83)),
}


def glass(image,area):
    """Keep the original dark mullions, machinery and shadows between panes."""
    rect=pg.Rect(area)
    light=pg.Surface(rect.size,pg.SRCALPHA).convert_alpha()
    for y in range(rect.h):
        for x in range(rect.w):
            r,g,b,_=image.get_at((rect.x+x,rect.y+y))
            intensity=max(0,min(1,(r-112)/100,(g-68)/75,(r-b-42)/76))
            if intensity:light.set_at((x,y),(255,211,113,round(235*intensity)))
    return light


def downlight(height):
    """Soft light below a metal shade, widening toward the paving."""
    beam=pg.Surface((144,height),pg.SRCALPHA).convert_alpha()
    for y in range(height):
        t=y/height
        radius=14+54*t
        for x in range(72-round(radius),73+round(radius)):
            edge=max(0,1-((x-72)/radius)**2)
            beam.set_at((x,y),(255,196,85,round(150*edge**2*(1-t))))
    return beam


class QuayLights:
    def __init__(self):
        self.images=[]
        self.groups={}
        self.halo=glow((148,134),(255,172,54))
        self.distant=glow((58,54),(255,184,68))
        self.bulb=glow((30,24),(255,246,179))
        self.pool=glow((150,24),(255,208,110))
        self.beam=downlight(165)
        self.images.extend((self.halo,self.distant,self.bulb,self.pool,self.beam))
        self.add('bridge',None,0,0,'bridge')

    def add(self,name,image,x,y,plane):
        group=self.groups.setdefault(plane,[])
        for area in PANES.get(name,()):
            pane=glass(image,area)
            self.images.append(pane)
            group.append((pane,x+area[0],y+area[1],.86,55,43))
        halo=self.distant if name=='bridge' else self.halo
        for cx,cy in LAMPS.get(name,()):
            if name in ('original-warehouse','sawtooth-warehouse','metal-transit-shed'):
                group.append((self.beam,x+cx-72,y+cy+3,1.58,58,37))
                if name!='sawtooth-warehouse':
                    group.append((self.pool,x+cx-75,865,1.58,75,47))
            for sprite,mean,depth in ((halo,94,58),(self.bulb,130,86)):
                group.append((sprite,x+cx-sprite.get_width()//2,y+cy-sprite.get_height()//2,1.58,mean,depth))

    def draw(self,native,plane,offset,left,right,time):
        for image,x,y,rate,mean,depth in self.groups[plane]:
            screen=x-offset
            start=max(0,left-screen)
            end=min(image.get_width(),right-screen)
            if end<=start:continue
            # The glass and its surrounding halo share one electrical pulse.
            phase=(x+image.get_width()//2)*.037
            t=time*rate+phase
            power=mean+depth*(.72*sin(t)+.2*sin(2.7*t)+.08*sin(7.1*t))
            native.blit_faded(image,(screen+start,y),(start,0,end-start,image.get_height()),power)
