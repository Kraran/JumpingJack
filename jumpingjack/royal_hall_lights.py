"""Candlelight and sunbeams on the moving wall of the royal galleries."""
from math import cos, pi, sin, tau
from random import Random

import pygame as pg
from jumpingjack.rendering import pixel

# Native wall coordinates. The last two sconces have taller glass shades.
SCONCES=((132,584),(630,584),(805,584),(1184,584),(3285,525),(3605,525))
WINDOWS=((716,385,68),(992,270,209),(2044,292,166),(2900,292,166))
FRAMES=96


def flame_atlas():
    """Keep the wick still while the outer flame leans and changes height."""
    atlas=pg.Surface((12*24,8*32),pg.SRCALPHA).convert_alpha()
    for frame in range(FRAMES):
        phase=frame*tau/FRAMES
        lean=9*sin(phase*2)+4*sin(phase*5+.3)
        height=59+11*sin(phase*3+.4)+7*cos(phase*7)
        cell=pg.Surface((96,128),pg.SRCALPHA)
        # Preserve a warm edge when filtering partially covered pixels.
        cell.fill((255,178,65,0))
        for size,color in ((1.,(255,152,29,185)),(.77,(255,225,96,235)),(.48,(255,255,219,255))):
            for row in range(round(height*size)):
                t=row/(height*size)
                center=48+lean*t*t*size
                radius=17*size*sin(t**.68*pi)*(1-.4*t)
                pg.draw.line(cell,color,(round(center-radius),112-row),(round(center+radius),112-row))
        atlas.blit(pg.transform.smoothscale(cell,(24,32)),(frame%12*24,frame//12*32))
    return atlas


def glow(size,color):
    image=pg.Surface((128,128),pg.SRCALPHA)
    for r in range(64,0,-1):
        pg.draw.circle(image,(*color,round(255*(1-r/64)**2)),(64,64),r)
    return pg.transform.smoothscale(image,size).convert_alpha()


def sunbeam(width,height):
    # Soft shafts separated by the shadows of mullions. Generate only once.
    drift=round(height*.32)
    small=pg.Surface(((width+drift+60)//4,height//4),pg.SRCALPHA)
    for y in range(small.get_height()):
        t=y/(small.get_height()-1)
        center=30+width/2+drift*(1-t)
        envelope=min(1,t*5,(1-t)*14)
        for x in range(small.get_width()):
            u=(x*4-center)/(width*(1+.18*t))
            edge=max(0,min(1,(.5-abs(u))*9))
            bars=.68+.32*cos(u*tau*3+.6)
            if edge:small.set_at((x,y),(255,237,182,round(255*edge*envelope*bars)))
    return pg.transform.smoothscale(small,(width+drift+60,height)).convert_alpha()


class Daylight:
    """Preloaded shafts and airborne dust shared by sunlit interiors."""
    def __init__(self,windows,bottom):
        self.windows=windows
        self.dust=glow((7,7),(255,250,198))
        self.beams=[sunbeam(width,bottom-top) for _,top,width in windows]
        self.images=[self.dust,*self.beams]
        rng=Random(111)
        self.motes=tuple((rng.uniform(-.38,.38),rng.random(),rng.uniform(.027,.051),rng.random()*tau)
                         for _ in range(18))

    def draw(self,native,dx,dy,time,reflection=None,*,left=0,right=1920):
        for i,(center,top,width) in enumerate(self.windows):
            x=center+dx
            top+=dy
            beam=self.beams[i]
            if x<-180 or x>2300 or top>=1080 or top+beam.get_height()<-16:continue
            reach=round(beam.get_height()*.32)
            phase=.63*time+i*.9
            light=33+14*sin(phase)+6*sin(phase*1.7)
            origin=x-reach-width//2-30
            start=max(0,left-origin)
            end=min(beam.get_width(),right-origin)
            if end>start:
                native.blit_faded(beam,(origin+start,top),(start,0,end-start,beam.get_height()),light)
            if reflection is not None:
                native.blit_faded(reflection,(x-reach-138,864+dy),reflection.get_rect(),light*2)
            for across,start,speed,angle in self.motes:
                t=(start+i*.31-time*speed)%1
                dx_mote=across*width+10*sin(time*.8+angle)
                opacity=light*4*sin(t*pi)*(.7+.3*sin(time*2+angle))
                u=pixel(x+dx_mote-t*reach-3)
                start=max(0,left-u)
                end=min(self.dust.get_width(),right-u)
                if end>start:
                    native.blit_faded(self.dust,(u+start,top+t*beam.get_height()-3),
                                      (start,0,end-start,self.dust.get_height()),opacity)


class HallLights:
    def __init__(self):
        self.flames=flame_atlas()
        self.halo=glow((170,206),(255,168,53))
        self.reflection=glow((276,54),(255,213,122))
        self.daylight=Daylight(WINDOWS,907)
        self.images=[self.flames,self.halo,self.reflection,*self.daylight.images]

    def draw(self,native,offset,time):
        self.daylight.draw(native,-offset,0,time,self.reflection)
        for i,(center,y) in enumerate(SCONCES):
            x=center-offset
            if x<-85 or x>2005:continue
            phase=time*(4.4+.17*i)+i*2.3
            power=85+24*sin(phase)+16*cos(phase*2.31)+10*sin(phase*3.73)
            native.blit_faded(self.halo,(x-85,y-115),self.halo.get_rect(),power)
            spacing=17 if i>=4 else 15
            for j in (-1,0,1):
                frame=(int(time*(49+i+j))+i*23+j*31)%FRAMES
                wick=y if j else y-(17 if i>=4 else 10)
                native.blit_faded(self.flames,(x+j*spacing-12,wick-28),
                                  (frame%12*24,frame//12*32,24,32),245)
