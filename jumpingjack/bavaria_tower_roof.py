"""Castle tower crown, aligned to the final stone coping at loading."""
from jumpingjack.image_loading import load_image
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.bavaria_tower import SUMMIT,ROOF_LEFT,ROOF_RIGHT


class BavariaTowerRoof:
    FRONT_Y=620

    def __init__(self,assets):
        source=load_image(str(assets/'bavaria-tower-roof-v1.png')).convert_alpha()
        bounds=source.get_bounding_rect(min_alpha=220)
        ratio=(ROOF_RIGHT-ROOF_LEFT)*SCALE/bounds.w
        self.image=pg.transform.smoothscale(source.subsurface(bounds),
            (pixel(bounds.w*ratio),pixel(bounds.h*ratio)))
        self.anchor=pixel((self.FRONT_Y-bounds.y)*ratio)
        self.position=(pixel(ROOF_LEFT*SCALE),pixel(SUMMIT[1]*SCALE)-self.anchor)
        # Finish the exposed rear wall, including the open access at right.
        # Reuse the roof's real merlons and coping so materials and scale agree.
        self.crown=pg.Surface((1920,160),pg.SRCALPHA).convert_alpha()
        tile=pg.transform.smoothscale(source.subsurface((364,407,176,135)),(144,110))
        for x in range(0,1920,144):self.crown.blit(tile,(x,0))
        coping=pg.transform.smoothscale(source.subsurface((20,620,240,32)),(240,20))
        stone=pg.transform.smoothscale(source.subsurface((20,660,240,160)),(240,56))
        for x in range(0,1920,240):
            self.crown.blit(stone,(x,104));self.crown.blit(coping,(x,104))
        fade=pg.Surface(self.crown.get_size(),pg.SRCALPHA);fade.fill((255,255,255,255))
        for y in range(136,160):
            pg.draw.line(fade,(255,255,255,round(255*(159-y)/23)),(0,y),(1919,y))
        self.crown.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        self.images=[self.image,self.crown]

    def draw(self,canvas):canvas.native.blit(self.image,self.position)

    def background(self,native,camera):
        line=pixel((SUMMIT[1]+32-camera)*SCALE)
        y=line-104
        if y<1080 and y+self.crown.get_height()>0:native.blit(self.crown,(0,y))
