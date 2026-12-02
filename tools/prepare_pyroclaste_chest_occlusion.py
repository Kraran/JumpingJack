"""Bake chest emission behind the forearms of each complete painted guard."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageChops
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'assets/pyroclaste/whole-poses-v3'

def prepare():
    source=Image.open(ASSETS/'chest-glow.png').convert('RGBA')
    geometry=json.loads((ASSETS/'geometry.json').read_text(encoding='utf-8'))
    phases=[source.crop((i%8*520,i//8*500,i%8*520+520,i//8*500+500)) for i in range(16)]
    bounds=phases[-1].getchannel('A').getbbox();left,top,right,bottom=bounds;w,h=right-left,bottom-top
    atlas=Image.new('RGBA',(w*16,h*25));hidden_pixels=0
    for guard in range(25):
        mask=Image.new('L',(520,500));draw=ImageDraw.Draw(mask)
        for y,row in enumerate(geometry['frames'][str(guard)]['rows']):
            if row:
                for i in range(0,len(row),2):draw.line((row[i],y,row[i+1]-1,y),fill=255)
        # Include the opaque antialiased edge so the blurred glow cannot sit on its rim.
        visible=ImageChops.invert(mask.filter(ImageFilter.MaxFilter(7)))
        for phase,image in enumerate(phases):
            cropped=image.crop(bounds);cropped.putalpha(ImageChops.multiply(cropped.getchannel('A'),visible.crop(bounds)))
            atlas.alpha_composite(cropped,(phase*w,guard*h))
        if guard==24:
            before=sum(phases[-1].getchannel('A').get_flattened_data());after=sum(cropped.getchannel('A').get_flattened_data());hidden_pixels=before-after
    atlas.save(ASSETS/'chest-glow-occluded-v1.png')
    meta=dict(roi=[left,top,w,h],phases=16,guards=25,high_guard_removed_alpha=hidden_pixels)
    (ASSETS/'chest-glow-occluded-v1.json').write_text(json.dumps(meta,indent=2),encoding='utf-8');print(json.dumps(meta))

if __name__=='__main__':prepare()
