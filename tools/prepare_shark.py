"""Bake the Malibu robot shark sheet from Franck's photo, design B (chrome + cyan).

Source : assets/shark-robot-cut-v1.png, the photo cut out from its sky (rembg),
facing right. The sheet has 2 rows (bestiary cyan, attack orange) and 3 columns
(idle jets, idle jets flickering, boost). Every cell holds the whole shark with
its body axis on the cell center, so the game rotates it around that pivot.

Run: python tools/prepare_shark.py  (dev dependencies: numpy, Pillow)
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'assets'/'shark-robot-cut-v1.png'
TARGET=ROOT/'assets'/'shark-robot-v1.png'
# Shared with jumpingjack/shark.py: native size of one cell and of the body.
CELL=(400,170)
BODY_WIDTH=300
# Body axis in source fractions (between the snout and the tail engine).
PIVOT=(.546,.512)
# Engine nozzles in source fractions: tail engine, belly engine.
JETS=((.093,.667,1.),(.316,.747,.8))
LIGHTS={'cyan':(.35,.97,.95),'alert':(1.,.42,.10)}
EYES={'cyan':(1.,.15,.10),'alert':(1.,.85,.20)}
FLAMES={'cyan':((.30,.95,.95),(.9,1.,1.)),'alert':((1.,.45,.10),(1.,.95,.70))}
# (length, brightness) of the jets for each column.
POWER=((.55,.75),(.45,.6),(1.,1.))


def blur(mask,radius):
    image=Image.fromarray((np.clip(mask,0,1)*255).astype(np.uint8))
    return np.asarray(image.filter(ImageFilter.GaussianBlur(radius))).astype(np.float32)/255


def tint(color,target,amount):return color*(1-amount[...,None])+np.array(target)[None,None,:]*amount[...,None]


def cell(source,light,power):
    scale=BODY_WIDTH/source.width
    size=(BODY_WIDTH,round(source.height*scale))
    shark=source.resize(size,Image.LANCZOS)
    canvas=Image.new('RGBA',CELL,(0,0,0,0))
    origin=(CELL[0]//2-round(PIVOT[0]*size[0]),CELL[1]//2-round(PIVOT[1]*size[1]))
    canvas.alpha_composite(shark,origin)
    a=np.asarray(canvas).astype(np.float32)/255
    rgb,alpha=a[...,:3],a[...,3]
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    lum=rgb@np.array([.299,.587,.114])
    height,width=alpha.shape
    rows=np.linspace(0,1,height)[:,None]*np.ones((1,width))
    lights=blur(np.clip(((b-r)-.10)*5,0,1)*(b>.3)*alpha,.6)
    eye=blur(np.clip(((r-g)-.25)*4,0,1)*(r>.5)*alpha,.5)
    grey=np.clip((lum-.05)*1.4+.10,0,1)
    body=np.dstack([grey,grey*.99,grey*.97])
    # Warm sunset reflection on the back, as on the beach panorama.
    body=tint(body,(1.,.80,.55),np.clip(1-(rows-origin[1]/height)*2.4,0,1)*.32*np.clip(lum*2,0,1))
    body=tint(body,LIGHTS[light],lights*.8)
    body=tint(body,EYES[light],eye)
    halo=blur(lights,4)*.5;eye_halo=blur(eye,5)*.9
    glow=np.array(LIGHTS[light])[None,None,:]*halo[...,None]+np.array(EYES[light])[None,None,:]*eye_halo[...,None]
    flame_alpha=np.zeros_like(alpha)
    length,brightness=power
    X=np.arange(width)[None,:];Y=np.arange(height)[:,None]
    for fx,fy,strength in JETS:
        x0=origin[0]+fx*size[0];y0=origin[1]+fy*size[1]
        reach=max(1.,95*strength*length);dx=(x0-X)/reach
        dy=(Y-y0-(x0-X)*.32)/(5.5*strength)
        spread=np.maximum(1+dx*2,.2)
        with np.errstate(over='ignore',invalid='ignore'):
            shape=np.clip(1-dx,0,1)*np.exp(-dy**2*np.maximum(1+dx*3,0)/spread)*np.clip((dx+.05)*8,0,1)
        shape=np.nan_to_num(shape)
        flame_alpha=np.maximum(flame_alpha,shape*brightness)
    flame_alpha=blur(flame_alpha,1.2)
    outer,core=FLAMES[light]
    flames=np.array(outer)[None,None,:]*flame_alpha[...,None]+np.array(core)[None,None,:]*(flame_alpha**2)[...,None]
    under=np.clip(glow+flames,0,1);under_alpha=np.clip(np.maximum(halo+eye_halo,flame_alpha),0,1)
    color=body*alpha[...,None]+under*(1-alpha[...,None])+glow*alpha[...,None]*.25
    total=np.maximum(alpha,under_alpha)
    straight=np.clip(color/np.maximum(total[...,None],1e-4),0,1)
    return Image.fromarray((np.dstack([straight,total])*255).round().astype(np.uint8),'RGBA')


def prepare():
    source=Image.open(SOURCE).convert('RGBA')
    sheet=Image.new('RGBA',(CELL[0]*len(POWER),CELL[1]*len(LIGHTS)),(0,0,0,0))
    for row,light in enumerate(LIGHTS):
        for column,power in enumerate(POWER):
            sheet.alpha_composite(cell(source,light,power),(column*CELL[0],row*CELL[1]))
    sheet.save(TARGET,optimize=True)
    return TARGET


if __name__=='__main__':print(prepare())
