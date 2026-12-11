"""Shared, preloaded granite coping, retaining face and feathered dock apron."""
from functools import lru_cache
import pygame as pg
from jumpingjack.image_loading import load_image


def joined(source,width=1440):
    result=source.subsurface((0,0,width,source.get_height())).copy()
    for x in range(96):
        edge=source.subsurface((width+x,0,1,source.get_height())).copy()
        edge.set_alpha(round(255*(1-x/95)));result.blit(edge,(x,0))
    return result


@lru_cache(maxsize=1)
def load_ground(assets):
    source=load_image(assets/'new-york-quays-13/granite-facing-v1.png').convert()
    w,h=source.get_size();top=round(h*.014);split=round(h*.115)
    band=pg.Surface((1536,240)).convert()
    coping=source.subsurface((0,top,w,round(h*.105)-top))
    coping=pg.transform.smoothscale(coping,(768,16))
    body=source.subsurface((0,split,w,h-split))
    body=pg.transform.smoothscale(body,(768,round(body.get_height()*768/w)))
    for x in (0,768):
        cap=coping if x==0 else pg.transform.flip(coping,True,False)
        face=body if x==0 else pg.transform.flip(body,True,False)
        band.blit(cap,(x,0))
        for y in range(16,240,body.get_height()):band.blit(face,(x,y))
    return joined(band)


def apron(source,ground,ratio):
    top=855 if ratio==.24 else 870;height=930-top
    # Closer stones occupy more pixels; both depths use the same material.
    if ratio==.48:
        w,h=source.get_size();source=source.subsurface((0,h//2,round(w*.8),h-h//2))
    paving=joined(pg.transform.smoothscale(source,(1536,height)))
    image=pg.Surface((1440,1080-top),pg.SRCALPHA).convert_alpha()
    image.blit(paving,(0,0))
    face=ground.subsurface((0,16,1440,150)).copy()
    face.fill((92,100,108),special_flags=pg.BLEND_RGB_MULT)
    image.blit(face,(0,height))
    if ratio==.24:image.fill((236,239,241),special_flags=pg.BLEND_RGB_MULT)
    fade=pg.Surface(image.get_size(),pg.SRCALPHA);fade.fill((255,255,255,255))
    depth=20
    for y in range(depth):pg.draw.line(fade,(255,255,255,round(255*y/depth)),(0,y),(1439,y))
    image.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    return image,top
