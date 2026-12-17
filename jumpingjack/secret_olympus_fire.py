"""Resident temple flame poses, fitted to the two painted garden braziers."""
import pygame as pg
from jumpingjack.rendering import pixel
from jumpingjack.gpu_render import SCALE
from jumpingjack.temple_art import brazier_flames,FLAME_SIZE,FLAME_FRAMES,FLAME_PERIOD

BRAZIERS=((617,425),(1194,425))
CLEAN_AREAS=tuple(pg.Rect(x-35,396,70,30) for x,_y in BRAZIERS)


def clean_flame_background(painting,cleanplate):
    """Consume only the generated flame-removal patches, preserving the rest."""
    if cleanplate.get_size()!=painting.get_size():
        cleanplate=pg.transform.smoothscale(cleanplate,painting.get_size())
    result=painting.copy()
    for area in CLEAN_AREAS:
        piece=cleanplate.subsurface(area).copy()
        mask=pg.Surface(area.size,pg.SRCALPHA)
        for y in range(area.h):
            for x in range(area.w):
                alpha=round(255*min(1.,x/4,(area.w-1-x)/4,y/3,(area.h-1-y)/3))
                mask.set_at((x,y),(255,255,255,alpha))
        piece.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        result.blit(piece,area.topleft)
    return result


class OlympusBraziers:
    def __init__(self,assets,painting,bounds,origin):
        source=brazier_flames(assets)[0]
        self.size=(68,64);width,height=self.size
        self.atlas=pg.Surface((width*8,height*6),pg.SRCALPHA).convert_alpha()
        for frame in range(FLAME_FRAMES):
            pose=source.subsurface((frame%8*FLAME_SIZE[0],frame//8*FLAME_SIZE[1],*FLAME_SIZE))
            self.atlas.blit(pg.transform.smoothscale(pose,self.size),(frame%8*width,frame//8*height))
        sx=painting.get_width()/bounds.w;sy=painting.get_height()/bounds.h
        self.positions=tuple((origin[0]+round((x-bounds.x)*sx)-width//2,
                              origin[1]+round((y-bounds.y)*sy)-58) for x,y in BRAZIERS)
        self.images=[self.atlas]

    def draw(self,native,camera,time):
        offset=pixel(camera*SCALE*.48);width,height=self.size
        for index,(x,y) in enumerate(self.positions):
            x-=offset
            if x>=1920 or x+width<=0:continue
            phase=((time+index*.47)%FLAME_PERIOD)/FLAME_PERIOD*FLAME_FRAMES
            frame=int(phase)
            native.blit(self.atlas,(x,y),(frame%8*width,frame//8*height,width,height))
            opacity=pixel((phase-frame)*255)
            if opacity:
                frame=(frame+1)%FLAME_FRAMES
                native.blit_faded(self.atlas,(x,y),(frame%8*width,frame//8*height,width,height),opacity)
