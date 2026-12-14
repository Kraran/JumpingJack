"""Prepared quiet light and sandstone rubble for the temple's secret opening."""
import math
import random
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel


class SecretEntryArt:
    FRAMES=48
    SIZE=(480,240)

    def __init__(self,stone):
        w,h=self.SIZE
        self.light=pg.Surface((w*8,h*6),pg.SRCALPHA).convert_alpha()
        for frame in range(self.FRAMES):
            phase=math.tau*frame/self.FRAMES
            intensity=.78+.12*math.sin(phase)+.07*math.sin(3*phase+.4)+.03*math.sin(7*phase)
            image=pg.Surface((w,h),pg.SRCALPHA).convert_alpha()
            # A soft glow rooted below the lip; the ground masks its sides.
            for radius in range(110,0,-1):
                t=radius/110
                pg.draw.ellipse(image,(255,227,161,round(44*intensity*(1-t*t))),
                                (240-210*t,174-150*t,420*t,300*t))
            self.light.blit(image,(frame%8*w,frame//8*h))
        self.rubble=pg.Surface((480,190),pg.SRCALPHA).convert_alpha()
        self.rubble.fill((99,77,49),pg.Rect(60,0,360,190))
        rng=random.Random(35003740)
        for row in range(4):
            x=-35 if row%2 else -12
            while x<480:
                width=rng.randint(65,110);height=rng.randint(46,66)
                sx=rng.randrange(stone.get_width()-128);sy=rng.randrange(24,stone.get_height()-72)
                rock=pg.transform.smoothscale(stone.subsurface((sx,sy,128,72)),(width,height))
                mask=pg.Surface((width,height),pg.SRCALPHA)
                # Flat upper contacts, chipped corners and broad heavy bases.
                points=[(0,rng.randint(9,17)),(rng.randint(8,21),0),
                        (width-rng.randint(12,26),0),(width-1,rng.randint(8,20)),
                        (width-rng.randint(3,14),height-rng.randint(6,15)),
                        (width-rng.randint(20,35),height-1),(rng.randint(9,26),height-3),
                        (2,height-rng.randint(14,24))]
                pg.draw.polygon(mask,(255,255,255),points)
                rock.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
                shade=rng.randint(205,245)
                rock.fill((shade,shade,shade,255),special_flags=pg.BLEND_RGBA_MULT)
                pg.draw.lines(rock,(181,149,102,255),False,points[:3],1)
                pg.draw.lines(rock,(83,62,38,255),False,points[3:]+points[:1],1)
                self.rubble.blit(rock,(x,row*44+(0 if row==0 else rng.randint(-4,4))))
                x+=width-rng.randint(4,10)
        # Feather only the outer overlap onto the existing floor, never the gap.
        fade=pg.Surface(self.rubble.get_size(),pg.SRCALPHA);fade.fill((255,255,255,255))
        for x in range(60):
            alpha=round(255*x/60)
            pg.draw.line(fade,(255,255,255,alpha),(x,0),(x,189))
            pg.draw.line(fade,(255,255,255,alpha),(479-x,0),(479-x,189))
        self.rubble.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        self.images=[self.light,self.rubble]

    def glow(self,native,camera,time):
        x=pixel((3620-camera)*SCALE)-240
        if x>=1920 or x+480<=0:return
        frame=int(time*12)%self.FRAMES;w,h=self.SIZE
        native.blit(self.light,(x,pixel(620*SCALE)-174),(frame%8*w,frame//8*h,w,h))

    def stones(self,native,camera):
        x=pixel((3500-camera)*SCALE)-60
        if x<1920 and x+480>0:native.blit(self.rubble,(x,pixel(620*SCALE)))
