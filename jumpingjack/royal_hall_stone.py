"""Prebaked sculpted limestone for the royal hall's lower planes."""
from jumpingjack.image_loading import load_image
from functools import lru_cache
import pygame as pg


def seamless(source,size):
    source=pg.transform.smoothscale(source,(size[0]+96,size[1]))
    tile=source.subsurface((0,0,*size)).copy()
    for x in range(96):
        column=source.subsurface((size[0]+x,0,1,size[1])).copy()
        column.set_alpha(round(255*(1-x/95)));tile.blit(column,(x,0))
    return tile


@lru_cache(maxsize=1)
def load_ground(assets):
    source=load_image(str(assets/'bavaria-halls-11/west-v2.png')).convert()
    source=pg.transform.smoothscale(source,(1920,1080))
    # One stone family for the background foundation, playable face and pit
    # rims. The coping is separate from the calm, unornamented stone material.
    band=pg.Surface((1536,240)).convert()
    band.blit(pg.transform.smoothscale(source.subsurface((0,941,1920,16)),(1536,16)),(0,0))
    face=pg.transform.smoothscale(source.subsurface((0,966,1920,110)),(1536,88))
    for y in range(16,240,88):band.blit(face,(0,y))
    return seamless(band,(1440,240))


class RoyalHallStone:
    def __init__(self,assets):
        self.ground=load_ground(assets)
        self.lip=self.ground.subsurface((0,0,self.ground.get_width(),16)).copy()
        self.plinth=seamless(load_image(str(assets/'bavaria-hall-stone-plinth-v1.png')).convert(),(1440,240))
        self.images=[self.ground,self.lip]

    def make_plane(self,source,numerator,fit):
        far=numerator==6;base=950;height=480 if far else 700
        plane=pg.Surface((2880,1080),pg.SRCALPHA).convert_alpha()
        # Leave the gaps transparent: a continuous wall here used to hide the
        # lower mural, windows and furniture regardless of the props' position.
        prop=fit(source,(900,height));prop_y=base-prop.get_height()+8
        keep=round(prop.get_height()*.86)
        plane.blit(prop,(1950,prop_y),(0,0,prop.get_width(),keep))
        support_y=prop_y+keep-2
        support=pg.transform.smoothscale(self.plinth,(prop.get_width(),240))
        # The new plinth overlaps the cut foot and continues to the bottom;
        # all columns share a solid support, including both outside corners.
        for y in range(support_y,1080,240):plane.blit(support,(1950,y))
        plane.fill((214,218,222) if far else (239,237,231),special_flags=pg.BLEND_RGB_MULT)
        return plane
