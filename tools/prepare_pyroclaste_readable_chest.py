"""Illuminate exposed torso fissures in every guard, keeping arms opaque."""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'assets/pyroclaste/whole-poses-v3'

def prepare():
    geometry=json.loads((ASSETS/'geometry.json').read_text(encoding='utf-8'))
    bank=Image.open(ASSETS/'guard-atlas.png').convert('RGBA');roi=(170,110,142,225);x,y,w,h=roi
    output=Image.new('RGBA',(w*16,h*25));report=[]
    yy,xx=np.indices((500,520))
    cy,cx=np.indices((h,w))
    # A glow is never allowed to end as a lit rectangle at the crop boundary.
    edge=np.minimum.reduce((np.clip(cy/16,0,1),np.clip((h-1-cy)/8,0,1),
                            np.clip(cx/8,0,1),np.clip((w-1-cx)/8,0,1)))
    edge_mask=Image.fromarray(np.uint8(np.rint(edge*255)))
    for guard in range(25):
        image=bank.crop((guard%8*520,guard//8*500,guard%8*520+520,guard//8*500+500))
        pixels=np.asarray(image);r=pixels[:,:,0].astype(float);g=pixels[:,:,1].astype(float)
        # Painted magma fissures in the sternum, exposed lower chest/abdomen,
        # and base of the neck. No new symbol or light painted on the arms.
        seed=(r>145)&(r>g*1.55)&(xx>190)&(xx<285)&(yy>112)&(yy<328)&(pixels[:,:,3]>128)
        seeds=Image.fromarray(np.uint8(seed*255));occluder=Image.new('L',(520,500));draw=ImageDraw.Draw(occluder)
        for row,line in enumerate(geometry['frames'][str(guard)]['rows']):
            if line:
                for i in range(0,len(line),2):draw.line((line[i],row,line[i+1]-1,row),fill=255)
        visible=ImageChops.multiply(ImageChops.invert(occluder.filter(ImageFilter.MaxFilter(7))),image.getchannel('A'))
        layers=[(seeds.filter(ImageFilter.GaussianBlur(12)),(255,111,12),2.6),
                (seeds.filter(ImageFilter.GaussianBlur(3)),(255,160,20),1.8),
                (seeds,(255,239,130),.95)]
        strongest=None
        for phase in range(16):
            strength=phase/15;result=Image.new('RGBA',(520,500))
            for mask,color,gain in layers:
                light=Image.new('RGBA',(520,500),(*color,0))
                alpha=mask.point(lambda value:min(255,round(value*gain*strength)))
                light.putalpha(ImageChops.multiply(alpha,visible));result=Image.alpha_composite(result,light)
            strongest=result
            cropped=result.crop((x,y,x+w,y+h));cropped.putalpha(ImageChops.multiply(cropped.getchannel('A'),edge_mask))
            output.alpha_composite(cropped,(phase*w,guard*h))
        report.append(sum(cropped.getchannel('A').get_flattened_data()))
    output.save(ASSETS/'chest-glow-readable-v3.png')
    meta=dict(roi=roi,phases=16,guards=25,high_guard_alpha=report[24],low_guard_alpha=report[0],
              description='Pose-specific exposed torso magma, opaque forearms, feathered crop behind moving head',edge_fade=[8,16,8,8])
    (ASSETS/'chest-glow-readable-v3.json').write_text(json.dumps(meta,indent=2),encoding='utf-8');print(json.dumps(meta))

if __name__=='__main__':prepare()
