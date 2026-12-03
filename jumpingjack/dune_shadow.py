"""A soft contact shadow projected onto the exact native sand heightfield."""
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel


class DuneShadow:
    WIDTH=48
    HEIGHT=8

    def __init__(self):
        self.image=pg.Surface((self.WIDTH,self.HEIGHT),pg.SRCALPHA).convert_alpha()
        for col in range(self.WIDTH):
            across=(col+.5-self.WIDTH/2)/(self.WIDTH/2)
            for row in range(self.HEIGHT):
                depth=(row+.5)/self.HEIGHT
                alpha=round(145*max(0.,1-across*across-depth*depth)**1.4)
                self.image.set_at((col,row),(72,49,25,alpha))
        self.images=[self.image]

    def draw(self,canvas,ground,world_x,camera):
        left=pixel(world_x*SCALE)-self.WIDTH//2
        camera=pixel(camera*SCALE)
        for col in range(self.WIDTH):
            native_x=left+col;x=native_x/SCALE
            if not ground.x<=x<ground.x+ground.w:continue
            canvas.native.blit(self.image,(native_x-camera,pixel(ground.height_at(x)*SCALE)),
                               (col,0,1,self.HEIGHT))
