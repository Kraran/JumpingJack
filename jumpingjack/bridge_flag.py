"""Preloaded cloth deformation of the painted American flag; its pole stays fixed."""
import math
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel


class BridgeFlag:
    LEFT=3380
    TOP=45
    WIDTH=130
    HEIGHT=105
    ROOT=34
    END=92
    FRAMES=36
    PERIOD=2.4

    def __init__(self,panorama):
        original=panorama.subsurface((self.LEFT,self.TOP,self.WIDTH,self.HEIGHT)).copy()
        clean=original.copy()
        cloth=pg.Surface(original.get_size(),pg.SRCALPHA).convert_alpha()
        # The small flag is painted against open blue sky. Extract only the
        # contrasting fabric to the right of the pole, retaining its original
        # stripes, canton, lighting and antialiasing. Repair its old footprint
        # from adjacent sky so displaced cloth cannot leave a second flag behind.
        for y in range(18,76):
            sky=original.get_at((112,y))
            for x in range(self.ROOT,self.END):
                color=original.get_at((x,y))
                difference=sum(abs(color[i]-sky[i]) for i in range(3))
                opacity=round(255*max(0.,min(1.,(difference-15)/45)))
                if opacity:
                    cloth.set_at((x,y),(*color[:3],opacity))
                    clean.set_at((x,y),sky)
        self.atlas=pg.Surface((self.WIDTH,self.HEIGHT*self.FRAMES),pg.SRCALPHA).convert_alpha()
        span=self.END-self.ROOT
        for frame in range(self.FRAMES):
            phase=frame/self.FRAMES*math.tau
            image=clean.copy()
            # Slight compression and travelling folds increase towards the fly;
            # the attachment column remains exactly fixed against the pole.
            compression=.94+.06*math.cos(phase)
            for x in range(self.ROOT,self.END):
                u=(x-self.ROOT)/span
                shift=round(5*u**1.2*math.sin(phase-u*math.tau*1.2)+u*math.sin(phase*2-u*3))
                column=cloth.subsurface((x,0,1,self.HEIGHT)).copy()
                shade=round(255*(1-.17*u*(.5+.5*math.cos(phase-u*math.tau*1.2))))
                column.fill((shade,shade,shade),special_flags=pg.BLEND_RGB_MULT)
                dest=self.ROOT+round((x-self.ROOT)*compression)
                image.blit(column,(dest,shift))
            self.atlas.blit(image,(0,frame*self.HEIGHT))
        self.images=[self.atlas]

    def sample(self,time):
        phase=(time/self.PERIOD%1)*self.FRAMES
        frame=int(phase)
        return frame,(frame+1)%self.FRAMES,phase-frame

    def draw(self,native,camera,time):
        left=self.LEFT-400-pixel(camera*SCALE*.08)
        if left>=1920 or left+self.WIDTH<=0:return
        frame,following,weight=self.sample(time)
        native.blit(self.atlas,(left,self.TOP),(0,frame*self.HEIGHT,self.WIDTH,self.HEIGHT))
        if weight:
            native.blit_faded(self.atlas,(left,self.TOP),
                              (0,following*self.HEIGHT,self.WIDTH,self.HEIGHT),round(weight*255))
