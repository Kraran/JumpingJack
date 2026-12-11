"""A few loose leaves cross the fixed castle scenery, without deforming it."""
import math
import pygame as pg
from jumpingjack.rendering import pixel

PERIOD=12.
LIFETIME=5.6
CELL=20
POSES=12
# Positions in each authored parallax plane, not in screen coordinates.
SOURCES=((400,360,6,0,1.2),(3750,470,6,1,3.8),
         (420,535,12,0,2.2),(4200,510,12,1,4.4),(7250,375,12,2,1.3))


class DriftingLeaves:
    def __init__(self):
        self.atlas=pg.Surface((CELL*POSES,CELL*6),pg.SRCALPHA).convert_alpha()
        colors=((100,121,59),(136,133,66),(153,116,59))
        outline=((-5,0),(-2,-3),(2,-2.5),(5.5,0),(1.5,2.7),(-2,2))
        for depth in range(2):
            scale=.7 if depth==0 else 1.
            for variant,color in enumerate(colors):
                for pose in range(POSES):
                    angle=pose/POSES*math.tau
                    fold=.4+.6*abs(math.cos(angle))
                    image=pg.Surface((CELL*4,CELL*4),pg.SRCALPHA)
                    points=[]
                    for x,y in outline:
                        x*=fold
                        points.append((round((10+scale*(x*math.cos(angle)-y*math.sin(angle)))*4),
                                       round((10+scale*(x*math.sin(angle)+y*math.cos(angle)))*4)))
                    pg.draw.polygon(image,(*color,255),points)
                    vein=(round((10-4*scale*fold*math.cos(angle))*4),round((10-4*scale*fold*math.sin(angle))*4))
                    tip=(round((10+4*scale*fold*math.cos(angle))*4),round((10+4*scale*fold*math.sin(angle))*4))
                    pg.draw.line(image,(180,163,98,220),vein,tip,2)
                    image=pg.transform.smoothscale(image,(CELL,CELL))
                    self.atlas.blit(image,(pose*CELL,(depth*3+variant)*CELL))
        self.images=[self.atlas]

    def sample(self,camera,time,numerator):
        offset=pixel(camera*numerator/25);leaves=[]
        for x,y,plane,variant,delay in SOURCES:
            if plane!=numerator:continue
            for index in range(2):
                age=(time+delay+index*PERIOD/2)%PERIOD
                if age>=LIFETIME:continue
                phase=age*math.tau/2.5+delay
                px=pixel(x+34*age+7*math.sin(phase))-offset
                py=pixel(y+16*age+6*math.sin(phase*.8))
                opacity=pixel(225*min(1,age/.35,(LIFETIME-age)/.8))
                pose=int(age*6+delay*3)%POSES
                row=(0 if plane==6 else 3)+variant
                leaves.append((px,py,pose,row,opacity))
        return tuple(leaves)

    def draw(self,native,camera,time,numerator):
        for x,y,pose,row,opacity in self.sample(camera,time,numerator):
            if x+CELL<0 or x>=1920 or y+CELL<0 or y>=1080:continue
            native.blit_faded(self.atlas,(x,y),(pose*CELL,row*CELL,CELL,CELL),opacity)
