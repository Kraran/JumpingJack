"""Roof terrace anchored to the final landing, prepared entirely at loading."""
from jumpingjack.image_loading import load_image
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.new_york_tower import SUMMIT,TERRACE_LEFT,TERRACE_RIGHT


class TowerTerrace:
    def __init__(self,assets):
        source=load_image(str(assets/'new-york-terrace-v1.png')).convert_alpha()
        # The front coping, not the rear perspective edge, is the walk line.
        bounds=source.get_bounding_rect(min_alpha=220)
        ratio=(TERRACE_RIGHT-TERRACE_LEFT)*SCALE/bounds.w
        self.image=pg.transform.smoothscale(source.subsurface(bounds),
                     (pixel(bounds.w*ratio),pixel(bounds.h*ratio)))
        self.anchor=pixel((630-bounds.y)*ratio)
        self.position=(pixel(TERRACE_LEFT*SCALE),pixel(SUMMIT[1]*SCALE)-self.anchor)
        # A lower perimeter parapet finishes the exposed shaft wall beside
        # the raised terrace, instead of leaving a naked crop against the sky.
        self.crown=pg.Surface((1920,176),pg.SRCALPHA).convert_alpha()
        rail=pg.transform.smoothscale(source.subsurface((610,450,220,110)),(180,90))
        for x in range(0,1920,180):self.crown.blit(rail,(x,0))
        fascia=pg.transform.smoothscale(source.subsurface((160,650,480,110)),(480,86))
        coping=pg.transform.smoothscale(source.subsurface((120,630,480,30)),(480,24))
        for x in range(0,1920,480):
            self.crown.blit(fascia,(x,90));self.crown.blit(coping,(x,104))
        # Small masonry returns close both ends over the steel shaft piers.
        for x in (0,1824):
            self.crown.blit(fascia,(x,48),(0,0,96,72))
            self.crown.blit(coping,(x,40),(0,0,96,16))
        fade=pg.Surface(self.crown.get_size(),pg.SRCALPHA);fade.fill((255,255,255,255))
        for y in range(152,176):
            pg.draw.line(fade,(255,255,255,round(255*(175-y)/23)),(0,y),(1919,y))
        self.crown.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        self.images=[self.image,self.crown]

    def draw(self,canvas):
        canvas.native.blit(self.image,self.position)

    def background(self,native,camera):
        y=pixel((SUMMIT[1]+32-camera)*SCALE)-104
        if y<1080 and y+self.crown.get_height()>0:native.blit(self.crown,(0,y))
