"""Fit approved painted balconies to the six existing walking widths offline."""
import json,math,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jumpingjack.secret_olympus_level import LEDGES

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/secret-olympus-08'


def prepare():
    source=Image.open(OUT/'balconies-source-v1.png').convert('RGBA')
    widths=sorted({p[2] for p in LEDGES});metadata={};review=Image.new('RGB',(800,len(widths)*130),(73,104,133))
    draw=ImageDraw.Draw(review)
    for row,width in enumerate(widths):
        tile=source.crop((0,round(row*source.height/6),source.width,round((row+1)*source.height/6)))
        pixels=np.array(tile);a=pixels[...,3];yy,xx=np.nonzero(a>=200)
        left,right=int(xx.min()),int(xx.max())+1;bottom=int(yy.max())+1
        # Find a continuous piece of the painted marble cap, below its tiny
        # perspective bevel. This gives a precise flat support at y=0.
        cap=None
        for y in range(int(yy.min()),bottom):
            edges=np.flatnonzero(np.diff(np.r_[False,a[y]>=248,False])).reshape(-1,2)
            if not len(edges):continue
            begin,end=max(edges,key=lambda run:run[1]-run[0])
            if end-begin>=(right-left)*.8:
                cap=(int(begin),y,int(end));break
        if cap is None:raise ValueError(f'No continuous marble cap for {width}')
        begin,top,end=cap;walking_width=round(width*1.5);scale=walking_width/(end-begin)
        pad_left=math.ceil((begin-left)*scale);pad_right=math.ceil((right-end)*scale)
        height=math.ceil((bottom-top)*scale)
        if height>92:raise ValueError(f'Balcony exceeds the previous decorative depth: {width}, {height}')
        # Remove the generated faint matte; retain a narrow antialiased edge.
        pixels[...,3]=np.uint8(np.clip((a.astype(float)-64)/(248-64)*255,0,255))
        clean=Image.fromarray(pixels).crop((left,top,right,bottom)).convert('RGBa')
        image=clean.transform((pad_left+walking_width+pad_right,92),Image.Transform.AFFINE,
                             (1/scale,0,(begin-left)-pad_left/scale,0,1/scale,0),Image.Resampling.BICUBIC).convert('RGBA')
        baked=np.array(image);baked[0,:,3]=0;baked[0,pad_left:pad_left+walking_width,3]=255
        image=Image.fromarray(baked);filename=f'balcony-{width}.png';image.save(OUT/filename)
        top_run=np.flatnonzero(baked[0,:,3])
        assert top_run.tolist()==list(range(pad_left,pad_left+walking_width))
        metadata[str(width)]=dict(image=filename,anchor_x=pad_left,walking_width=walking_width,
                                  height=height,source_cap=cap,source_bounds=(left,top,right,bottom))
        review.paste(image,(100,row*130+28),image)
        draw.text((10,row*130+30),str(width),fill='white')
        draw.line((100+pad_left,row*130+26,100+pad_left+walking_width-1,row*130+26),fill=(255,231,123))
    (OUT/'balconies.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    output=ROOT/'output/secret-olympus-08/balconies';output.mkdir(parents=True,exist_ok=True)
    review.save(output/'prepared-balconies.png')
    print(json.dumps(metadata,indent=2))


if __name__=='__main__':prepare()
