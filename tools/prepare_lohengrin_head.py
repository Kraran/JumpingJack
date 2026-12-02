"""Bake small neck-pivot poses, retaining every original body/guard pixel."""
import sys,json,math,hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets/lohengrin'
ROI=(174,14,112,124)
PIVOT=(232,118)
COUNT=25

def bake():
    body=Image.open(ASSETS/'body.png').convert('RGBA')
    shield=Image.open(ASSETS/'shield.png').convert('RGBA')
    selection=Image.new('L',body.size)
    ImageDraw.Draw(selection).polygon([(188,24),(265,24),(267,96),(247,110),
                                      (248,125),(207,125),(202,110),(190,101)],fill=255)
    weight=np.asarray(selection,dtype=float)/255
    weight[105:]*=np.clip((125-np.arange(105,500))/20,0,1)[:,None]
    portrait=body.copy();portrait.putalpha(Image.fromarray(np.uint8(np.asarray(body)[...,3]*weight)))
    erase=(weight>0).astype(float);erase[105:]=0
    backdrop=body.copy();backdrop.putalpha(Image.fromarray(np.uint8(np.asarray(body)[...,3]*(1-erase))))
    heads=[portrait.convert('RGBa').rotate(8*i/24,Image.Resampling.BICUBIC,
           center=PIVOT).convert('RGBA') for i in range(COUNT)]
    x,y,w,h=ROI;tiles=[];dedupe={};mapping={};patch_rows={}
    for step in range(37):
        q=step/36;q=q*q*(3-2*q)
        metal=Image.new('RGBA',body.size);metal.alpha_composite(shield,(round(110+10*q),round(260-160*q)))
        variants=[];spans=[]
        for i,head in enumerate(heads):
            image=Image.alpha_composite(body if i==0 else Image.alpha_composite(backdrop,head),metal)
            patch=image.crop((x,y,x+w,y+h));digest=hashlib.sha256(patch.tobytes()).hexdigest()
            if digest not in dedupe:dedupe[digest]=len(tiles);tiles.append(patch)
            variants.append(dedupe[digest]);runs=[]
            for line in np.asarray(patch)[...,3]>128:
                edges=np.flatnonzero(np.diff(np.r_[False,line,False])).tolist()
                runs.append([v+x for v in edges] if edges else None)
            spans.append(runs)
        key=f'move-{step}';mapping[key]=variants;patch_rows[key]=spans
    for alias,key in (('action-0','move-0'),('action-1','move-36')):
        mapping[alias]=mapping[key];patch_rows[alias]=patch_rows[key]
    columns=16;atlas=Image.new('RGBA',(columns*w,math.ceil(len(tiles)/columns)*h))
    for i,tile in enumerate(tiles):atlas.paste(tile,(i%columns*w,i//columns*h))
    atlas.save(ASSETS/'head-atlas.png')
    data=dict(roi=ROI,pivot=PIVOT,count=COUNT,max_degrees=8,columns=columns,
              frames=mapping,rows=patch_rows,tiles=len(tiles))
    (ASSETS/'head-geometry.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
    sheet=Image.new('RGB',(520*4,530),(35,39,44));draw=ImageDraw.Draw(sheet)
    for j,i in enumerate((0,8,16,24)):
        image=Image.alpha_composite(body if i==0 else Image.alpha_composite(backdrop,heads[i]),Image.new('RGBA',body.size))
        sheet.paste(image,(j*520,30),image);draw.text((j*520+20,10),f'{8*i/24:.1f} degrees',fill='white')
    sheet.save(ROOT/'output/lohengrin/head-inspection.png')
    print(json.dumps(dict(tiles=len(tiles),size=atlas.size,roi=ROI,pivot=PIVOT)))

if __name__=='__main__':bake()
