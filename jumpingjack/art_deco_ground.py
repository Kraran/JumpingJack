"""One prepared marble coping and travertine face for the Manhattan hall."""
from functools import lru_cache
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.royal_hall_stone import seamless


@lru_cache(maxsize=1)
def load_ground(assets):
    source=load_image(assets/'new-york-hall-15/west-v1.png').convert()
    source=pg.transform.smoothscale(source,(1920,1080))
    band=pg.Surface((1536,240)).convert()
    band.blit(pg.transform.smoothscale(source.subsurface((0,948,1920,16)),(1536,16)),(0,0))
    face=pg.transform.smoothscale(source.subsurface((0,970,1920,110)),(1536,88))
    for y in range(16,240,88):band.blit(face,(0,y))
    return seamless(band,(1440,240))
