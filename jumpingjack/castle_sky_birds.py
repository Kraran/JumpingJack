"""A few distant decorative birds, behind all near castle scenery."""
import math
import pygame as pg
from jumpingjack.rendering import pixel

CELL_W=24
CELL_H=16
POSES=16
SPAN=6200.
# A distinct distant plane between the panorama (.08) and the trees (.24).
PARALLAX_NUMERATOR=3
PARALLAX_DENOMINATOR=25
# The first pair flies against forward scrolling so it cannot look HUD-fixed.
BIRDS=((1650,245,-22,0,.2),(1725,263,-22,1,1.3),
       (3550,230,18,0,2.7),(3625,249,18,1,4.),(2700,205,-16,1,1.8))


class CastleSkyBirds:
    numerator=PARALLAX_NUMERATOR
    denominator=PARALLAX_DENOMINATOR
    ratio=PARALLAX_NUMERATOR/PARALLAX_DENOMINATOR

    def __init__(self,birds=BIRDS,*,atlas=None,magnification=1.):
        self.birds=tuple(birds)
        if atlas is not None:
            self.atlas=atlas;self.images=[atlas];return
        self.atlas=pg.Surface((CELL_W*POSES,CELL_H*4),pg.SRCALPHA).convert_alpha()
        for size in range(2):
            scale=magnification*(1. if size==0 else .72)
            for pose in range(POSES):
                flap=math.sin(pose/POSES*math.tau)
                image=pg.Surface((CELL_W*4,CELL_H*4),pg.SRCALPHA)
                contour=((-7,-3.5*flap),(-3.4,-1.2-1.6*flap),(0,0),
                         (3.4,-1.2-1.6*flap),(7,-3.5*flap))
                points=[(round((12+x*scale)*4),round((8+y*scale)*4)) for x,y in contour]
                pg.draw.lines(image,(75,90,108,210),False,points,max(3,round(4*scale)))
                pg.draw.ellipse(image,(69,84,103,215),
                                (round((11.3)*4),round((7.5)*4),max(3,round(7*scale)),max(4,round(9*scale))))
                image=pg.transform.smoothscale(image,(CELL_W,CELL_H))
                self.atlas.blit(image,(pose*CELL_W,size*CELL_H))
                self.atlas.blit(pg.transform.flip(image,True,False),(pose*CELL_W,(size+2)*CELL_H))
        self.images=[self.atlas]

    def offset(self,camera):return 400+pixel(camera*self.ratio)

    def sample(self,camera,time):
        offset=self.offset(camera);birds=[]
        for x,y,speed,size,delay in self.birds:
            # Wrapping occurs outside every possible panorama crop.
            position=(x+speed*time+900)%SPAN-900
            left=pixel(position)-offset
            top=pixel(y+7*math.sin(time*.13+delay))
            beat=(time*1.1+delay)%4
            pose=int(beat*POSES)%POSES if beat<2 else 0
            row=size+(2 if speed<0 else 0)
            birds.append((left,top,pose,row))
        return tuple(birds)

    def draw(self,native,camera,time):
        for x,y,pose,row in self.sample(camera,time):
            if x+CELL_W<0 or x>=1920:continue
            native.blit(self.atlas,(x,y),(pose*CELL_W,row*CELL_H,CELL_W,CELL_H))
