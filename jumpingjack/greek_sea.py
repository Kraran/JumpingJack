"""Prebaked coastal ripples, confined to water below the distant shoreline."""
import math
import pygame as pg
from jumpingjack.rendering import pixel

TOP=756
HEIGHT=132
FRAMES=32
PERIOD=6.4


class GreekSea:
    def __init__(self,panorama):
        width=panorama.get_width();padding=8;margin=3
        band=panorama.subsurface((0,TOP-margin,width,HEIGHT+margin*2))
        source=pg.Surface((width+padding*2,band.get_height())).convert()
        source.blit(band,(padding,0))
        # Overscan extends edge pixels; the panorama never wraps horizontally.
        for x,sample in ((0,0),(width+padding,width-1)):
            edge=band.subsurface((sample,0,1,band.get_height()))
            source.blit(pg.transform.scale(edge,(padding,band.get_height())),(x,0))
        # An alpha-format atlas is required for SDL's GPU crossfade blending,
        # even though each prepared water frame is fully opaque.
        self.atlas=pg.Surface((width,HEIGHT*FRAMES),pg.SRCALPHA).convert_alpha()
        for frame in range(FRAMES):
            phase=frame/FRAMES*math.tau
            for y in range(HEIGHT):
                depth=y/(HEIGHT-1);fade=min(1,y/18)
                shift=round((math.sin(phase-y*.11)*3+math.sin(phase*2+y*.047))*depth*fade)
                lift=round(math.sin(phase+y*.085)*depth*fade)
                self.atlas.blit(source,(0,frame*HEIGHT+y),(padding+shift,margin+y+lift,width,1))
        self.images=[self.atlas]

    def draw(self,native,offset,time):
        # The same rounded offset as the original .08 panorama anchors the sea.
        phase=(time%PERIOD)/PERIOD*FRAMES
        frame=int(phase);opacity=pixel((phase-frame)*255)
        width=min(1920,self.atlas.get_width()-offset)
        if width<=0:return
        native.blit(self.atlas,(0,TOP),(offset,frame*HEIGHT,width,HEIGHT))
        if opacity:
            native.blit_faded(self.atlas,(0,TOP),(offset,((frame+1)%FRAMES)*HEIGHT,width,HEIGHT),opacity)
