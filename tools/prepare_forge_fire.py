"""Bake amber fire with a soft transition into the painted coals."""
import numpy as np
import pygame as pg
from prepare_styx_fire import frame,OUT


def prepare():
    atlas=pg.Surface((12*144,10*120))
    for i in range(120):
        pixels=frame(i/120,forge=True)
        pixels[-11:]=(pixels[-11:]*np.linspace(1,0,11)[:,None,None]).astype('uint8')
        source=pg.surfarray.make_surface(pixels.swapaxes(0,1))
        atlas.blit(pg.transform.smoothscale(source,(144,120)),(i%12*144,i//12*120))
    pg.image.save(atlas,OUT.with_name('forge-fire.png'))


if __name__=='__main__':prepare()
