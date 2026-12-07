"""Bake tapered rock-to-masonry shoulders into the fixed Bavarian bridge."""
from jumpingjack.image_loading import load_image
import math
import pygame as pg

WIDTH=224
HEIGHT=150


def load_abutments(assets,ground):
    source=load_image(str(assets/'bavaria-bridge-abutments-v1.png')).convert_alpha()
    result=[]
    for index in range(2):
        cell=source.subsurface((index*source.get_width()//2,0,source.get_width()//2,source.get_height()))
        components=pg.mask.from_surface(cell,128).get_bounding_rects()
        bounds=max(components,key=lambda r:r.w*r.h)
        texture=pg.transform.smoothscale(cell.subsurface(bounds),(WIDTH,HEIGHT))
        image=ground.subsurface((0,0,WIDTH,HEIGHT)).copy().convert_alpha()
        for x in range(WIDTH):
            u=max(0.,min(1.,(x-12)/64));fade=u*u*(3-2*u)
            column=texture.subsurface((x,0,1,HEIGHT)).copy();column.set_alpha(round(255*fade))
            image.blit(column,(x,0))
        mask=pg.Surface((WIDTH,HEIGHT),pg.SRCALPHA)
        for y in range(HEIGHT):
            # The footing widens below the deck, with interlocking rough edges.
            edge=124+.43*y+10*math.sin(y*.061+index*.9)+5*math.sin(y*.17+index)
            for x in range(min(WIDTH,math.ceil(edge))):
                alpha=round(255*max(0.,min(1.,(edge-x)/20)))
                mask.set_at((x,y),(255,255,255,alpha))
        image.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        result.append(pg.transform.flip(image,True,False) if index else image)
    return tuple(result)
