"""Bake the title wind loop from the native game portraits (pygame + NumPy)."""
import os
from pathlib import Path
import sys
import numpy as np
import pygame as pg

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from jumpingjack.menu_wind import CELL,COLUMNS,FRAMES,PATCHES

ASSETS=ROOT/'assets'


def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)


def motion(x,y,jenny,phase):
    # Anchor the fabric along the shoulder, forearm and leg outlines.
    seam=([155,151,121,94,83,59,48,20] if jenny else [142,137,111,85,62,54,49,26])
    edge=np.interp(y,[104,151,211,240,290,344,390,448],seam)
    # Free hem has more room to swing than the attached upper edge.
    # Both calves angle left below the knee. Keep the warp and lighting
    # inside the cape, leaving a margin before each silhouette.
    if jenny:
        limit=np.interp(y,[104,150,220,282,336,360,390,405,425,448],
                        [155,179,164,170,174,189,181,173,157,145])
    else:
        limit=np.interp(y,[104,150,220,282,336,360,395,405,425,448],
                        [142,147,137,145,156,176,171,165,150,135])
    weight=smooth((limit-x)/64)*smooth((y-112)/205)
    distance=(y-110)*.0024+(edge-x)*.0022
    wave=phase-6.1*distance
    fold=2*wave+.024*x+.013*y
    dx=weight*(8*np.sin(wave)+2.6*np.sin(fold))
    dy=weight*(13*np.cos(wave)+3.6*np.sin(fold+.45))
    light=1+weight*(.062*np.sin(fold+.7)+.035*np.cos(wave))
    # Short locks respond earlier and faster than the heavy cape.
    hair=smooth((237-x)/(72 if jenny else 43))*smooth((102-y)/24)*smooth((y+5)/26)
    curl=phase*2+.043*x+.046*y
    dx+=hair*((5 if jenny else 3.2)*np.sin(phase+.047*x)+1.2*np.sin(curl))
    dy+=hair*((6 if jenny else 4)*np.cos(phase+.035*x)+1.9*np.cos(curl))
    return x-dx,y-dy,light


def bake(name,portrait):
    atlas=pg.Surface((CELL[0]*COLUMNS,CELL[1]*(FRAMES//COLUMNS)),pg.SRCALPHA)
    w,h=portrait.get_size()
    source=np.frombuffer(pg.image.tobytes(portrait,'RGBA'),np.uint8).reshape(h,w,4).astype(np.float32)
    source[:,:,:3]*=source[:,:,3:]/255
    for (x,y,width,height),(u,v) in PATCHES:
        yy,xx=np.mgrid[y:y+height,x:x+width]
        for frame in range(FRAMES):
            sx,sy,light=motion(xx,yy,name=='jenny',frame*np.pi*2/FRAMES)
            ix=np.floor(sx).astype(int);iy=np.floor(sy).astype(int)
            fx=(sx-ix)[:,:,None];fy=(sy-iy)[:,:,None]
            def sample(a,b):
                return source[b.clip(0,h-1),a.clip(0,w-1)]*((a>=0)&(b>=0))[:,:,None]
            rgba=((1-fx)*sample(ix,iy)+fx*sample(ix+1,iy))*(1-fy)
            rgba+=((1-fx)*sample(ix,iy+1)+fx*sample(ix+1,iy+1))*fy
            rgba[:,:,:3]*=255*light[:,:,None]/np.maximum(.001,rgba[:,:,3:])
            pixels=np.rint(rgba).clip(0,255).astype(np.uint8)
            tile=pg.image.frombytes(pixels.tobytes(),(width,height),'RGBA')
            atlas.blit(tile,(u+frame%COLUMNS*CELL[0],v+frame//COLUMNS*CELL[1]))
    pg.image.save(atlas,ASSETS/f'{name}-wind-v1.png')


if __name__=='__main__':
    os.environ['SDL_VIDEODRIVER']='dummy'
    pg.display.init();pg.display.set_mode((1,1))
    from jumpingjack.menu import title_portraits
    for key,picture in title_portraits(ASSETS)[0].items():bake(key,picture)
