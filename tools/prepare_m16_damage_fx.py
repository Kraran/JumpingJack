"""Bake M-16 armour arcs and an oversized version of the scorpion fire/smoke."""
import os,sys,json,random
from pathlib import Path
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import pygame as pg
from PIL import Image,ImageDraw,ImageFilter,ImageChops
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jumpingjack.beetle import load_sheet
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'assets/m16'
CELL=(900,720);ANCHOR=(450,600);FRAMES=60;DURATION=2.5

def prepare():
    pg.init();pg.display.set_mode((1,1));rng=random.Random(161604)
    body=Image.open(ASSETS/'body.png').convert('RGBA');mask=body.getchannel('A')
    arcs=Image.new('RGBA',(520*8,500))
    sites=[((145,145),(212,172)),((215,175),(288,202)),((315,150),(340,220)),
           ((222,245),(282,270)),((180,328),(157,390)),((292,340),(316,414)),((165,418),(208,448))]
    for i in range(8):
        layer=Image.new('RGBA',(520,500));d=ImageDraw.Draw(layer)
        for a,b in rng.sample(sites,3):
            points=[a]+[(round(a[0]+(b[0]-a[0])*j/7+rng.uniform(-6,6)),round(a[1]+(b[1]-a[1])*j/7+rng.uniform(-6,6))) for j in range(1,7)]+[b]
            d.line(points,fill=(60,208,255,225),width=5);d.line(points,fill=(224,253,255,255),width=2)
        layer=Image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(5)),layer)
        layer.putalpha(ImageChops.multiply(layer.getchannel('A'),mask));arcs.alpha_composite(layer,(i*520,0))
    arcs.save(ASSETS/'damage-arcs.png')
    flames=[Image.frombytes('RGBA',f.get_size(),pg.image.tobytes(f,'RGBA')).convert('RGBa').resize((860,650),Image.Resampling.LANCZOS).convert('RGBA')
            for f in load_sheet(ROOT/'assets/robot-beetle-explosion-v1.png',4,4,1,True)]
    chunks=[(190,30,95,120),(122,110,80,90),(280,105,100,100),(210,155,75,95),(325,210,65,80),
            (160,280,65,90),(275,290,65,90),(125,410,90,70),(280,412,85,70)]
    fragments=[]
    for x,y,w,h in chunks:
        piece=body.crop((x,y,x+w,y+h));shard=Image.new('L',(w,h))
        ImageDraw.Draw(shard).polygon([(round(w*.15),0),(round(w*.78),round(h*.04)),(w-1,round(h*.22)),
            (round(w*.9),round(h*.78)),(round(w*.68),h-1),(round(w*.14),round(h*.91)),(0,round(h*.62)),(round(w*.04),round(h*.2))],fill=255)
        piece.putalpha(ImageChops.multiply(piece.getchannel('A'),shard))
        fragments.append((piece,(x+w/2,y+h/2),rng.uniform(-180,180),rng.uniform(-340,-160),rng.uniform(-200,200)))
    sparks=[(rng.uniform(-100,100),rng.uniform(-270,270),rng.uniform(-420,-180)) for _ in range(35)]
    pages=[Image.new('RGBA',(CELL[0]*4,CELL[1]*4)) for _ in range(4)]
    for i in range(FRAMES):
        t=i/(FRAMES-1);seconds=t*DURATION;image=Image.new('RGBA',CELL)
        for piece,(x,y),vx,vy,spin in fragments:
            fragment=piece.convert('RGBa').rotate(spin*seconds,Image.Resampling.BICUBIC,expand=True).convert('RGBA')
            fragment.putalpha(fragment.getchannel('A').point(lambda a,t=t:round(a*(1-t)**1.2)))
            cx=ANCHOR[0]-260+x+vx*seconds;cy=ANCHOR[1]-480+y+vy*seconds+180*seconds*seconds
            image.alpha_composite(fragment,(round(cx-fragment.width/2),round(cy-fragment.height/2)))
        phase=min(15.,t/.92*15);lo=min(14,int(phase))
        flame=Image.blend(flames[lo].convert('RGBa'),flames[lo+1].convert('RGBa'),phase-lo).convert('RGBA')
        root_a=(.76,.79,.81,.82)[lo//4];root_b=(.76,.79,.81,.82)[(lo+1)//4]
        root=root_a+(root_b-root_a)*(phase-lo)
        flame.putalpha(flame.getchannel('A').point(lambda a,t=t:round(a*min(1.,(1-t)/.12))))
        image.alpha_composite(flame,(20,round(570-root*650)))
        light=Image.new('RGBA',CELL);d=ImageDraw.Draw(light)
        if t<.1:
            r=90+500*t;d.ellipse((450-r,360-r,450+r,360+r),fill=(255,236,190,round(180*(1-t/.1))))
        for x,vx,vy in sparks:
            px=450+x+vx*seconds;py=420+vy*seconds+180*seconds*seconds;fade=max(0.,1-t/.7)
            if fade:d.line((px,py,px-vx*.025,py-(vy+360*seconds)*.025),fill=(255,round(130+100*fade),65,round(255*fade)),width=2)
        image=Image.alpha_composite(image,light)
        if i==FRAMES-1:image=Image.new('RGBA',CELL)
        pages[i//16].paste(image,((i%16)%4*CELL[0],(i%16)//4*CELL[1]))
    for i,page in enumerate(pages):page.save(ASSETS/f'explosion-{i}.png')
    meta=dict(cell=CELL,anchor=ANCHOR,frames=FRAMES,duration=DURATION,pages=len(pages),columns=4,per_page=16,
              source='assets/robot-beetle-explosion-v1.png',scorpion_flame_size=[432,288],m16_flame_size=[860,650])
    (ASSETS/'damage-fx.json').write_text(json.dumps(meta,indent=2),encoding='utf-8');print(json.dumps(meta));pg.quit()

if __name__=='__main__':prepare()
