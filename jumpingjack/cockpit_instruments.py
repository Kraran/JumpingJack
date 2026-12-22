"""Level 19 instrument overlays, baked at load time in native set coordinates."""
from math import cos,sin,tau

import pygame as pg


# Spindle, needle length, angular speed and phase on the fitted starship.
GAUGES=((494,365,8,1.3,.3),(519,364,8,1.9,3.8),(601,365,10,1.1,2.4),
        (636,364,10,1.6,4.7),(787,337,7,2.3,.9),(889,337,7,1.8,2.8),
        (1064,365,10,1.2,5.6),(1096,365,10,1.7,1.4),(1127,366,9,2.1,4.1))
SWEEP_FRAMES=192
NEEDLE_FRAMES=96


def radar_atlas():
    # Draw a circular scope at high resolution, then project it onto the oval glass.
    atlas=pg.Surface((16*62,12*48),pg.SRCALPHA)
    face=pg.Surface((192,192),pg.SRCALPHA)
    center=(96,96)
    def point(angle,radius):
        return (round(96+radius*cos(angle)),round(96+radius*sin(angle)))
    pg.draw.circle(face,(7,41,33,239),center,96)
    for radius in (24,48,72,94):
        pg.draw.circle(face,(38,113,73,239),center,radius,2)
    for i in range(8):
        pg.draw.line(face,(38,103,67,240),center,point(i*tau/8,94),2)
    for i in range(SWEEP_FRAMES):
        angle=i*tau/SWEEP_FRAMES
        screen=face.copy()
        sweep=pg.Surface(face.get_size(),pg.SRCALPHA)
        for j in range(60):
            a=angle-j*.025
            pg.draw.polygon(sweep,(57,255,124,round(173*(1-j/60)**2)),
                            (center,point(a,94),point(a-.028,94)))
        screen.blit(sweep,(0,0))
        pg.draw.line(screen,(155,255,164),center,point(angle,94),4)
        for bearing,radius in ((.72,62),(2.6,42),(4.1,75),(5.5,31)):
            strength=max(0,1-(angle-bearing)%tau/3.6)**2
            if strength:
                pos=point(bearing,radius)
                pg.draw.circle(screen,(42,round(106+149*strength),98),pos,6)
                pg.draw.circle(screen,(round(65+172*strength),255,152),pos,round(4*strength))
        pg.draw.circle(screen,(188,255,174),center,5)
        atlas.blit(pg.transform.smoothscale(screen,(62,48)),(i%16*62,i//16*48))
    return atlas.convert_alpha()


def needle_atlas(length):
    atlas=pg.Surface((16*24,6*24),pg.SRCALPHA)
    for i in range(NEEDLE_FRAMES):
        angle=(i/(NEEDLE_FRAMES-1)-.5)*4.3
        face=pg.Surface((96,96),pg.SRCALPHA)
        dx,dy=sin(angle),-cos(angle)
        center=(48,48)
        tip=(round(48+4*length*dx),round(48+4*length*dy))
        pg.draw.line(face,(72,28,8),(round(48-9*dx),round(48-9*dy)),tip,7)
        pg.draw.line(face,(189,39,7),center,tip,3)
        pg.draw.circle(face,(69,32,12),center,8)
        pg.draw.circle(face,(255,195,74),center,3)
        atlas.blit(pg.transform.smoothscale(face,(24,24)),(i%16*24,i//16*24))
    return atlas.convert_alpha()


class CockpitInstruments:
    def __init__(self,x,y):
        self.x=x;self.y=y
        self.radar=radar_atlas()
        self.needles={length:needle_atlas(length) for length in sorted({g[2] for g in GAUGES})}
        self.images=[self.radar,*self.needles.values()]

    def draw(self,native,offset,time):
        left=self.x-offset
        if left+1140<=0 or left+482>=1920:return
        i=int(time/3.2*SWEEP_FRAMES)%SWEEP_FRAMES
        native.blit(self.radar,(left+808,self.y+331),(i%16*62,i//16*48,62,48))
        for x,y,length,speed,phase in GAUGES:
            t=time*speed+phase
            value=.5+.31*sin(t)+.12*sin(2.4*t)+.035*sin(5.3*t)
            i=round(value*(NEEDLE_FRAMES-1))
            native.blit(self.needles[length],(left+x-12,self.y+y-12),(i%16*24,i//16*24,24,24))
