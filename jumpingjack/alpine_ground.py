"""Shared alpine footing material, prepared once before gameplay."""
from jumpingjack.image_loading import load_image
from functools import lru_cache
import pygame as pg


@lru_cache(maxsize=1)
def load_ground(assets):
    source=load_image(str(assets/'bavaria-alpine-ground-v1.png')).convert()
    source=pg.transform.smoothscale(source,(1536,240))
    # Blend the wrap while retaining a wide, continuous geological face.
    band=96;period=source.get_width()-band
    tile=source.subsurface((0,0,period,source.get_height())).copy()
    for x in range(band):
        column=source.subsurface((period+x,0,1,source.get_height())).copy()
        column.set_alpha(round(255*(1-x/(band-1))))
        tile.blit(column,(x,0))
    return tile
