"""Bake a looping turquoise flame field. NumPy is only used offline."""
from pathlib import Path
import numpy as np
import pygame as pg

OUT=Path(__file__).resolve().parents[1]/'assets/hades/styx-fire.png'
TAU=2*np.pi
W,H=132,126
Y,X=np.mgrid[0:H,0:W]
Z=(H-1-Y)/H
X=(X-W/2)/W
RNG=np.random.default_rng(42)
GRID=RNG.uniform(-1,1,(64,64))


def noise(x,y,period):
    a=np.floor(x).astype(int)
    b=np.floor(y).astype(int)
    u=x-a
    v=y-b
    u=u*u*(3-2*u)
    v=v*v*(3-2*v)
    def row(j):
        return GRID[j%period,a%64]*(1-u)+GRID[j%period,(a+1)%64]*u
    return row(b)*(1-v)+row(b+1)*v


def frame(t,*,forge=False):
    # Buoyant turbulence travels upwards. Integer periods close the loop.
    p=TAU*t
    drift=.11*Z*np.sin(2*p-6*Z)+.06*Z*np.sin(5*p-11*Z)
    x=X-drift
    twist=noise(5*x+23,4*Z-10*t,10)
    x=x+(.03+.07*Z)*twist
    flow=noise(12*x+8,6*Z-16*t+twist*.45,16)
    curl=noise(25*x+15,12*Z-32*t+flow*.6,32)
    fine=noise(52*x+22,21*Z-48*t+.7*curl,48)
    heat=.83-1.10*Z-2.65*abs(x+.034*flow)+.28*flow+.13*curl+.047*fine
    heat+=.10*twist+.04*np.sin(4*p-10*Z)
    # Separate short jets along the rim from the tall central plume.
    for side in (-1,1):
        d=x-side*(.225-.19*Z)+.027*curl
        jet=.54-1.55*Z-4.5*abs(d)+.21*flow+.10*curl+.05*fine
        heat=np.maximum(heat,jet)
    def ramp(v):
        a=np.clip(v,0,1)
        return a*a*(3-2*a)
    veil=ramp((heat+.23)*3)
    flame=ramp((heat+.035)*9)
    hot=ramp((heat-.25)*3.3)
    core=ramp((heat-.48)*3.5)
    glow=np.exp(-18*x*x-5*Z)*(.85+.12*np.sin(4*p)+.09*twist)
    rgb=np.stack((12*hot+195*core+9*glow,
                  38*veil+77*flame+57*hot+56*glow,
                  36*veil+64*flame+62*hot+49*glow),axis=-1)
    if forge:
        rgb=np.stack((48*veil+92*flame+60*hot+42*glow,
                      9*veil+41*flame+91*hot+87*core+13*glow,
                      4*flame+18*hot+130*core),axis=-1)
    for j in range(10):
        age=(t*(2+j%3)+j*.371)%1
        cx=.24*np.sin(7.8*j)+.045*np.sin(7*age+j)+.055*age
        cz=.09+age*(.49+.32*np.cos(j*2.7)**2)
        ember=np.exp(-((X-cx)*W/1.05)**2-((Z-cz)*H/1.85)**2)*np.sin(age*np.pi)**2
        rgb+=ember[...,None]*([240,150,46] if forge else [100,182,155])
    rgb*= (ramp((1-Z)*7)*ramp((.5-abs(X))*10))[...,None]
    return np.clip(rgb,0,255).astype('uint8')


if __name__=='__main__':
    atlas=pg.Surface((W*12,H*10))
    for i in range(120):
        pg.surfarray.blit_array(atlas.subsurface((i%12*W,i//12*H,W,H)),frame(i/120).swapaxes(0,1))
    pg.image.save(atlas,OUT)
