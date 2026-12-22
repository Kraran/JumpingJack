"""Clip the hero's prepared contact ellipse to actual supporting surfaces."""
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.terrain import DuneGround,rock_span


class ContactShadow:
    WIDTH=48
    HEIGHT=8

    def __init__(self):
        self.image=pg.Surface((self.WIDTH,self.HEIGHT),pg.SRCALPHA).convert_alpha()
        pg.draw.ellipse(self.image,(91,73,48),self.image.get_rect())
        self.images=[self.image]

    def draw(self,canvas,platforms,world_x,world_y,x,y):
        left=pixel(x*SCALE)-self.WIDTH//2
        intervals=[]
        for platform in platforms:
            if isinstance(platform,DuneGround) or abs(world_y-platform.y)>2:continue
            a,b=platform.x,platform.x+platform.w
            if getattr(platform,'kind',None)=='rock':a,b=rock_span(platform,platform.y)
            start=max(left,pixel((a-world_x+x)*SCALE))
            end=min(left+self.WIDTH,pixel((b-world_x+x)*SCALE))
            if end>start:intervals.append((start,end))
        # Adjacent pieces of one floor must not create seams or dark overlaps.
        merged=[]
        for start,end in sorted(intervals):
            if merged and start<=merged[-1][1]:merged[-1]=(merged[-1][0],max(merged[-1][1],end))
            else:merged.append((start,end))
        top=pixel((y-2)*SCALE)
        for start,end in merged:
            offset=start-left
            canvas.native.blit(self.image,(left+offset,top),(offset,0,end-start,self.HEIGHT))
