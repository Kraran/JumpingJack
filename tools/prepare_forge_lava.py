"""Bake moving incandescent veins along the terraces of the Forges."""
from pathlib import Path
import sys
import numpy as np
import pygame as pg

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from jumpingjack.forge_lava import CELL,COUNT,PATCHES

DIR=ROOT/'assets/hades'
# Height, left and right banks, downstream travel time. The flow slows on
# shelves before accelerating over each lip.
BANKS=((273,2190,2212,0),(292,2181,2211,.22),(299,2167,2192,.40),
       (314,2163,2188,.58),(320,2138,2162,.76),(347,2135,2154,.98),
       (356,2097,2135,1.22),(378,2095,2131,1.38),(442,2096,2130,1.72),
       (486,2095,2128,1.90),(495,2077,2117,2.01),(501,2067,2115,2.14),
       (520,2065,2096,2.30),(534,2064,2093,2.43),(541,2054,2093,2.55),
       (575,2052,2087,2.79),(651,2053,2084,3.16),(711,2053,2083,3.39),
       (735,2047,2086,3.48))


def ramp(v):
    a=np.clip(v,0,1)
    return a*a*(3-2*a)


def prepare():
    painting=pg.image.load(DIR/'background-2.png')
    atlas=pg.Surface((10*CELL[0],8*CELL[1]),pg.SRCALPHA)
    for x,y,w,h,u,v in PATCHES:
        yy,xx=np.mgrid[y:y+h,x:x+w]
        r,g,b=pg.surfarray.array3d(painting.subsurface((x,y,w,h))).T.astype(float)
        mask=ramp((r-208)/41)*ramp((r-b-130)/75)
        if y==730:
            # The river bends left, then spreads towards the foreground.
            centre=np.interp(yy,[730,749,762,771,786,794,805,825,845,854],
                             [2067,2030,1978,2015,1980,2040,2080,2110,2190,2210])
            across=(xx-centre)/115
            mask*=ramp((1-abs(across))*4)*ramp((yy-736)/13)*ramp((854-yy)/12)
            mask*=ramp((g-42)/50)*ramp((xx-1930)/14)*ramp((2230-xx)/20)
            travel=3.48+(yy-736)*.016+np.where(yy<772,-1,1)*(xx-centre)*.002
        else:
            levels,left,right,delay=np.array(BANKS).T
            a=np.interp(yy,levels,left)
            width=np.interp(yy,levels,right)-a
            across=2*(xx-a)/width-1
            travel=np.interp(yy,levels,delay)
            mask*=ramp((1-abs(across))*5)*ramp((yy-273)/9)*ramp((735-yy)/9)
            if y==272:mask[yy>=352]=0
            if y==348:mask[(yy<352)|(yy>=492)]=0
            if y==484:mask[yy<492]=0
        for i in range(COUNT):
            phase=np.pi*(travel-i*2/COUNT)
            lane=across+.07*np.sin(phase*3+across*6)+.04*np.sin(phase*6-across*9)
            flow=(np.sin(phase*5+lane*9)+.62*np.cos(phase*8-lane*14)
                  +.45*np.sin(phase*3+lane*22)+.20*np.sin(phase*13+lane*31))
            hot=ramp((flow+.6)*.60)
            molten=ramp((flow-1.0)*.95)
            # Preserve the white-hot ledges and painted detail beneath the flow.
            color=np.stack((233+22*hot,24+112*hot+96*molten+.25*g,
                            3+19*hot+92*molten+.20*b,
                            mask*(126+80*molten)*(.99-.66*ramp((g-150)/95))),axis=-1)
            color[mask==0]=0
            pose=pg.image.frombytes(np.clip(color,0,255).astype('uint8').tobytes(),(w,h),'RGBA')
            atlas.blit(pose,(i%10*CELL[0]+u,i//10*CELL[1]+v))
    pg.image.save(atlas,DIR/'lava.png')


if __name__=='__main__':prepare()
