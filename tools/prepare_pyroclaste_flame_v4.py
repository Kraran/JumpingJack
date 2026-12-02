"""Bake travelling turbulence and ragged flame tips for arbitrary clipping.

No image construction or alpha masks at render time: one resident flowing jet
plus a short tip atlas, with eight distance bands and 24 animation frames.
"""
import json,math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'assets/pyroclaste'
FRAMES=24;WIDTH=1536;HEIGHT=256;TIP=192;BANDS=8

def sample(source,x,y):
    h,w=source.shape[:2];x0=np.floor(x).astype('int32');y0=np.floor(y).astype('int32');fx=x-x0;fy=y-y0
    result=np.zeros((*x.shape,4),'float32')
    for dx,dy,weight in ((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
        xx=x0+dx;yy=y0+dy;valid=(xx>=0)&(xx<w)&(yy>=0)&(yy<h)
        result+=source[np.clip(yy,0,h-1),np.clip(xx,0,w-1)]*(weight*valid)[...,None]
    return result

def picture(premult):
    a=premult[...,3:4];rgb=np.divide(premult[...,:3],a,out=np.zeros_like(premult[...,:3]),where=a>1e-6)
    return Image.fromarray(np.uint8(np.rint(np.clip(np.concatenate((rgb,a),axis=2),0,1)*255)))

def prepare():
    source=Image.open(ASSETS/'flame-source-v1.png').convert('RGBA');bounds=source.getchannel('A').point(lambda a:255 if a>=32 else 0).getbbox()
    source=source.crop(bounds).resize((WIDTH,220),Image.Resampling.LANCZOS)
    p=np.asarray(source,dtype='float32')/255;p[...,:3]*=p[...,3:4]
    y,x=np.mgrid[:HEIGHT,:WIDTH].astype('float32');ramp=np.minimum(1,x/220)
    atlas=Image.new('RGBA',(WIDTH,HEIGHT*FRAMES));tips=Image.new('RGBA',(TIP*8,HEIGHT*FRAMES))
    ty,tx=np.mgrid[:HEIGHT,:TIP].astype('float32');tip_areas=[]
    for frame in range(FRAMES):
        phase=frame/FRAMES*math.tau
        # Two travelling waves carry curls from the mouth towards the front.
        sx=x-ramp*(30*np.sin(x/66-phase)+13*np.sin(x/23-phase*2))
        sy=y-18-ramp*(11*np.sin(x/71-phase)+6*np.sin(x/29-phase*2)+3*np.sin(y/17+x/97-phase))
        flow=sample(p,sx,sy)
        light=1+.09*ramp*np.sin(x/45-phase*2)
        flow[...,:3]*=light[...,None]
        atlas.alpha_composite(picture(flow),(0,frame*HEIGHT))
        for band in range(BANDS):
            end=(band+1)*TIP;piece=flow[:,end-TIP:end].copy()
            # Different fronts at every height: curling tongues and wisps,
            # never a vertical rectangle at the crop of the collision point.
            front=188+9*np.sin(ty/19-phase)+7*np.sin(ty/8+phase*2)+3*np.sin(ty/3-phase*3)
            front=np.clip(front,163,191)
            fade=np.clip((front-tx)/23,0,1)
            fade*=np.clip((191-tx)/5,0,1)
            # Long overlap with the exact trunk UVs hides distance-band colour
            # differences instead of replacing one rectangle at a hard seam.
            fade*=np.clip(tx/96,0,1)
            # Tiny variations break the smooth fade into moving filaments.
            filament=.80+.20*np.sin(tx/11-ty/13-phase*2)**2
            fade*=np.where(tx>120,filament,1)
            piece*=fade[...,None]
            area=[band*TIP,frame*HEIGHT,TIP,HEIGHT]
            tips.alpha_composite(picture(piece),tuple(area[:2]));tip_areas.append(area)
    atlas.save(ASSETS/'flames-v4.png');tips.save(ASSETS/'flame-tips-v4.png')
    meta=dict(frames=FRAMES,fps=30,width=WIDTH,height=HEIGHT,tip_width=TIP,bands=BANDS,columns=8,
              tip_last_column_transparent=True,method='Premultiplied travelling field, distance-banded ragged alpha tips')
    (ASSETS/'flames-v4.json').write_text(json.dumps(meta,indent=2),encoding='utf-8');print(json.dumps(meta))

if __name__=='__main__':prepare()
