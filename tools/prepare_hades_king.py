"""Bake a rigid shield sweep, stable body, tracking head and collision rows."""
from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]/'assets/hades'
CELL=(400,460)


def rows(mask):
    runs=[np.flatnonzero(np.diff(np.r_[False,line,False])).tolist() or None for line in mask]
    y,x=np.nonzero(mask)
    return runs,[int(x.min()),int(y.min()),int(np.ptp(x)+1),int(np.ptp(y)+1)]


def prepare():
    source=Image.open(ROOT/'king.png').convert('RGBA')
    body=Image.new('RGBA',CELL)
    body.alpha_composite(source.crop((0,0,850,1024)).resize((374,451),Image.Resampling.LANCZOS),(12,4))
    shield=source.crop((927,212,1492,780)).resize((188,188),Image.Resampling.LANCZOS)
    circle=Image.new('L',shield.size)
    ImageDraw.Draw(circle).ellipse((1,1,186,186),fill=255)
    shield.putalpha(circle)
    shield.save(ROOT/'skull.png')
    body.save(ROOT/'body.png')
    foot=body.getchannel('A').point(lambda a:255 if a>150 else 0).getbbox()[3]
    heads=Image.new('RGBA',(150*5,110*5))
    for i in range(25):
        tile=body.crop((114,0,264,110))
        rotated=tile.rotate(i/3,Image.Resampling.BICUBIC,center=(81,87))
        yy,xx=np.mgrid[:110,:150]
        weight=np.minimum.reduce([(110-yy)/23,xx/14,(149-xx)/22])
        mask=Image.fromarray(np.uint8(255*np.clip(weight,0,1)))
        heads.paste(Image.composite(rotated,tile,mask),(i%5*150,i//5*110))
    heads.save(ROOT/'heads.png')
    frames={}
    for i in range(37):
        t=i/36
        t=t*t*(3-2*t)
        pos=(round(61-31*np.sin(t*np.pi)),round(196-128*t))
        layer=Image.new('RGBA',CELL)
        layer.alpha_composite(shield,pos)
        guard=np.asarray(layer)[...,3]>127
        torso=np.asarray(body)[...,3]>127
        torso[:,:112]=False # loose cape
        sr,sb=rows(guard)
        br,bb=rows(torso|guard)
        frames[f'guard-{i}']=dict(anchor=206,shield=pos,rows=sr,bounds=sb,
                                   body_rows=br,body_bounds=bb,bolt_tip=[334,34])
    (ROOT/'king-geometry.json').write_text(json.dumps(dict(cell=CELL,foot=foot-7,frames=frames),separators=(',',':')))


if __name__=='__main__':prepare()
