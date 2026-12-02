"""Bake directional hot-metal spark showers; no image work during impacts."""
import json,math,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'assets/m16'
CELL=224;FRAMES=28;DURATION=.46;DIRECTIONS=8;COLUMNS=16

def prepare():
    rng=random.Random(161608)
    particles=[(rng.uniform(-1.05,1.05),rng.uniform(120,235),rng.uniform(.30,.46),rng.uniform(1.5,3.1)) for _ in range(64)]
    atlas=Image.new('RGBA',(CELL*COLUMNS,CELL*14))
    for direction in range(DIRECTIONS):
        for frame in range(FRAMES):
            t=frame/(FRAMES-1)*DURATION;layer=Image.new('RGBA',(CELL,CELL));draw=ImageDraw.Draw(layer)
            for spread,speed,life,width in particles:
                if t>=life:continue
                angle=direction*math.tau/DIRECTIONS+spread;vx=math.cos(angle)*speed;vy=math.sin(angle)*speed
                x=112+vx*t;y=112+vy*t+62*t*t;age=max(0.,t-.025)
                tail=(112+vx*age,112+vy*age+62*age*age);fade=(1-t/life)**.55
                color=(255,round(115+130*fade),round(35+145*fade),round(255*fade))
                draw.line((tail,(x,y)),fill=color,width=round(width));draw.ellipse((x-1,y-1,x+1,y+1),fill=(255,245,210,round(255*fade)))
            if t<.10:
                r=4+9*(1-t/.10);draw.ellipse((112-r,112-r,112+r,112+r),fill=(255,246,212,round(250*(1-t/.10))))
            layer=Image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(3)),layer)
            if frame==FRAMES-1:layer=Image.new('RGBA',(CELL,CELL))
            i=direction*FRAMES+frame;atlas.paste(layer,(i%COLUMNS*CELL,i//COLUMNS*CELL))
    atlas.save(OUT/'laser-sparks.png')
    (OUT/'laser-sparks.json').write_text(json.dumps(dict(cell=CELL,frames=FRAMES,duration=DURATION,directions=DIRECTIONS,columns=COLUMNS),indent=2),encoding='utf-8')

if __name__=='__main__':prepare()
