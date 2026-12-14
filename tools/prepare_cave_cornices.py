"""Bake three approved cave materials at the six unchanged walking widths."""
import json,math,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jumpingjack.secret_cave_level import LEDGES,SECTIONS

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'assets/secret-cave-03'
STYLES=('dry','wet','buried')
DEPTH=78


def bands(alpha):
    occupied=np.any(alpha>=200,axis=1)
    edges=np.flatnonzero(np.diff(np.r_[False,occupied,False])).reshape(-1,2)
    result=[]
    for a,b in edges:
        if result and a-result[-1][1]<=3:result[-1][1]=int(b)
        else:result.append([int(a),int(b)])
    result=[(a,b) for a,b in result if b-a>20]
    if len(result)!=6:raise ValueError(f'Expected six separate source ledges: {result}')
    return result


def fit(tile,width,depth=DEPTH):
    pixels=np.array(tile);a=pixels[...,3];yy,xx=np.nonzero(a>=200)
    left,right=int(xx.min()),int(xx.max())+1;bottom=int(yy.max())+1;cap=None
    for y in range(int(yy.min()),bottom):
        edges=np.flatnonzero(np.diff(np.r_[False,a[y]>=248,False])).reshape(-1,2)
        if not len(edges):continue
        begin,end=max(edges,key=lambda run:run[1]-run[0])
        # Rock has no decorative cornice overhang: select almost its full
        # top, never an interior run split by one antialiased fracture.
        if end-begin>=(right-left)*.95:
            cap=(int(begin),y,int(end));break
    if cap is None:raise ValueError(f'No continuous stone top for {width}')
    begin,top,end=cap;walking_width=round(width*1.5);scale_x=walking_width/(end-begin)
    # Keep every fracture and its termination inside the previous 78px depth.
    scale_y=min(scale_x,(depth-2)/(bottom-top))
    pad_left=math.ceil((begin-left)*scale_x);pad_right=math.ceil((right-end)*scale_x)
    pixels[...,3]=np.uint8(np.clip((a.astype(float)-64)/(248-64)*255,0,255))
    clean=Image.fromarray(pixels).crop((left,top,right,bottom)).convert('RGBa')
    image=clean.transform((pad_left+walking_width+pad_right,depth),Image.Transform.AFFINE,
                         (1/scale_x,0,(begin-left)-pad_left/scale_x,0,1/scale_y,0),Image.Resampling.BICUBIC).convert('RGBA')
    baked=np.array(image);baked[0,:,3]=0;baked[0,pad_left:pad_left+walking_width,3]=255
    image=Image.fromarray(baked)
    assert np.flatnonzero(baked[0,:,3]).tolist()==list(range(pad_left,pad_left+walking_width))
    assert not np.any(baked[-1,:,3]),'Clipped underside'
    data=dict(anchor_x=pad_left,walking_width=walking_width,height=math.ceil((bottom-top)*scale_y),
              source_cap=cap,source_bounds=(left,top,right,bottom))
    return image,data


def prepare():
    widths=sorted({p[2] for p in LEDGES});metadata={}
    review=Image.new('RGB',(1740,6*110),(47,66,74));draw=ImageDraw.Draw(review)
    for column,style in enumerate(STYLES):
        source=Image.open(OUT/f'cornices-{style}-source-v1.png').convert('RGBA')
        metadata[style]={};source_bands=bands(np.asarray(source)[...,3])
        for row,(width,(top,bottom)) in enumerate(zip(widths,source_bands)):
            tile=source.crop((0,max(0,top-2),source.width,min(source.height,bottom+2)))
            image,data=fit(tile,width);name=f'cornice-{style}-{width}.png';image.save(OUT/name)
            data.update(image=name,source_y=max(0,top-2));metadata[style][str(width)]=data
            x=column*580+45;y=row*110+24;review.paste(image,(x,y),image)
            draw.text((column*580+4,y),str(width),fill='white')
        draw.text((column*580+45,5),style,fill=(245,223,174))
    (OUT/'cornices.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    output=ROOT/'output/secret-cave-03/cornices';output.mkdir(parents=True,exist_ok=True)
    review.save(output/'prepared-cornices.png')
    print(json.dumps(dict(widths=widths,styles=STYLES,zones=SECTIONS,images=18,depth=DEPTH,
                         exact_walking_tops=True,slab_and_rock_one_image=True)))


if __name__=='__main__':prepare()
