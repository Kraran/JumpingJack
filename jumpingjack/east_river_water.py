"""Preloaded East River reflections, masked away from the shore and bridge pier."""
import math
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel


class EastRiverWater:
    FRAMES=40
    PERIOD=4.
    LEFT=400
    TOP=804
    WIDTH=3328
    HEIGHT=100

    def __init__(self,panorama):
        base=panorama.subsurface((self.LEFT,self.TOP,self.WIDTH,self.HEIGHT)).convert_alpha()
        mask=pg.Surface(base.get_size(),pg.SRCALPHA).convert_alpha()
        mask.fill((255,255,255,0))
        # Coordinates refer to the unchanged full panorama, including its crop.
        # Leave a small still-water cushion around the masonry to avoid sampling
        # stone pixels into a moving reflection at the pier's silhouette.
        pier_left=pixel(panorama.get_width()*.738)-self.LEFT
        pier_right=pixel(panorama.get_width()*.895)-self.LEFT
        pier_bottom=pixel(panorama.get_height()*.792)-self.TOP
        for y in range(self.HEIGHT):
            opacity=round(255*min(1.,max(0.,(y-2)/9)))
            pg.draw.line(mask,(255,255,255,opacity),(0,y),(self.WIDTH-1,y))
            if y<pier_bottom+6:
                fade=max(0.,min(1.,(y-pier_bottom)/6))
                pg.draw.line(mask,(255,255,255,round(opacity*fade)),
                             (pier_left,y),(pier_right,y))
        self.atlas=pg.Surface((self.WIDTH,self.HEIGHT*self.FRAMES),pg.SRCALPHA).convert_alpha()
        for frame in range(self.FRAMES):
            phase=math.tau*frame/self.FRAMES
            image=pg.Surface(base.get_size(),pg.SRCALPHA).convert_alpha()
            for y in range(self.HEIGHT):
                depth=y/(self.HEIGHT-1)
                shift=round((.6+depth*1.8)*(math.sin(phase+y*.29)+.45*math.sin(phase*2-y*.15)))
                row=max(0,min(self.HEIGHT-1,y+round(depth*math.sin(phase+y*.17))))
                for x in (shift-self.WIDTH,shift,shift+self.WIDTH):
                    image.blit(base,(x,y),(0,row,self.WIDTH,1))
            crests=pg.Surface(base.get_size(),pg.SRCALPHA).convert_alpha()
            for y in (17,29,44,61,79,94):
                count=round(self.WIDTH/(173+y*.7));spacing=self.WIDTH/count
                for index in range(count):
                    x=round((index*spacing+phase/math.tau*spacing+y*23)%self.WIDTH)
                    length=round(12+y*.13+4*math.sin(phase+y))
                    # Wrap each stroke too, so the cycle has no disappearing end.
                    for left in (x,x-self.WIDTH):
                        pg.draw.line(crests,(233,224,191,25),(left,y),(left+length,y),1)
            image.blit(crests,(0,0))
            image.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
            self.atlas.blit(image,(0,frame*self.HEIGHT))
        self.images=[self.atlas]

    def sample(self,time):
        phase=(time/self.PERIOD%1)*self.FRAMES
        frame=int(phase)
        return frame,(frame+1)%self.FRAMES,phase-frame

    def draw(self,native,camera,time):
        # The panorama starts at -400; this strip starts at panorama x=400.
        left=-pixel(camera*SCALE*.08)
        frame,following,weight=self.sample(time)
        native.blit(self.atlas,(left,self.TOP),(0,frame*self.HEIGHT,self.WIDTH,self.HEIGHT))
        if weight:
            native.blit_faded(self.atlas,(left,self.TOP),
                              (0,following*self.HEIGHT,self.WIDTH,self.HEIGHT),round(weight*255))
