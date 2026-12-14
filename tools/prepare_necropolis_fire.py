"""Bake a looping violet plume with rising filaments and detached sparks."""
import numpy as np
import pygame as pg
from prepare_styx_fire import noise,OUT,TAU

W,H=144,162
Y,X=np.mgrid[0:H,0:W]
Z=(H-1-Y)/H
X=(X-W/2)/W


def frame(t):
    p=TAU*t
    swirl=noise(5*X+11,4*Z-7*t,7)
    x=X-Z*(.108*np.sin(10*Z-2*p)+.062*np.sin(16*Z-3*p))-(.03+.09*Z)*swirl
    currents=noise(13*x,6*Z-11*t+.35*swirl,11)
    curls=noise(32*x,12*Z-22*t+.5*currents,22)
    plume=.83-Z-2.95*abs(x+.036*currents)+.20*currents+.06*curls
    for side in (-1,1):
        ribbon=x-side*(.25-.18*Z)+.04*currents
        plume=np.maximum(plume,.54-1.23*Z-5*abs(ribbon)+.19*currents+.05*curls)
    def smooth(a):
        v=np.clip(a,0,1)
        return v*v*(3-2*v)
    haze=smooth((plume+.20)*3)
    flame=smooth((plume+.03)*7)
    core=smooth((plume-.25)*2.5)
    threads=np.exp(-((plume-.11)*12)**2)
    rgb=np.stack((16*haze+40*flame+126*core+28*threads,
                  6*haze+12*flame+160*core+13*threads,
                  36*haze+68*flame+88*core+38*threads),axis=-1)
    for j in range(7):
        age=(t*(2+j%2)+j*.371)%1
        cx=.27*np.sin(j*4)+.04*np.sin(7*age+j)
        ember=np.exp(-((X-cx)*W/1.1)**2-((Z-.13-.64*age)*H/2.3)**2)
        rgb+=ember[...,None]*np.sin(age*np.pi)**2*[110,72,160]
    rgb*=(smooth((1-Z)*7)*smooth((.5-abs(X))*10))[...,None]
    return np.clip(rgb,0,255).astype('uint8')


if __name__=='__main__':
    atlas=pg.Surface((W*12,H*10))
    for i in range(120):
        cell=atlas.subsurface((i%12*W,i//12*H,W,H))
        pg.surfarray.blit_array(cell,frame(i/120).swapaxes(0,1))
    pg.image.save(atlas,OUT.with_name('necropolis-fire.png'))
