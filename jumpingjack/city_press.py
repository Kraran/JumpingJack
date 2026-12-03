"""Prepared Art Deco newspaper dispenser, using established breakable physics."""
from functools import lru_cache
import pygame as pg
from jumpingjack.vase import Vase
from jumpingjack.royal_barrel import RoyalBarrelSprites

LEVELS=range(13,17)


class CityPress(Vase):
    kind='city_press'


class CityPressSprites(RoyalBarrelSprites):
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        self.intact=pg.image.load(str(assets/'new-york-press-box-intact-v1.png')).convert_alpha()
        self.atlas=pg.image.load(str(assets/'new-york-press-box-break-v1.png')).convert_alpha()
        self.images=[self.intact,self.atlas]
