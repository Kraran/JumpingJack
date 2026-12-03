"""Bake rigid M-16 guards, electrical collapse and synthesis lighting offline."""
import os,sys,json,math
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from pathlib import Path
import pygame as pg
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare_lohengrin import opaque_asset
from prepare_ares import rows
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'assets/m16';CELL=(520,500)

def prepare_laser_profile():
    image=Image.new('RGBA',(2,9))
    for y,alpha in enumerate((16,55,145,255,255,255,145,55,16)):
        for x in range(2):image.putpixel((x,y),(255,28,20,alpha))
    image.save(ASSETS/'laser-profile.png')

def bake():
    prepare_laser_profile()
    pg.init();pg.display.set_mode((1,1))
    body,bounds=opaque_asset(ASSETS/'body-source-v1.png',220)
    scale=450/body.height;body=body.resize((round(body.width*scale),450),Image.Resampling.LANCZOS)
    base=Image.new('RGBA',CELL);base.alpha_composite(body,(85,30));base.save(ASSETS/'body.png')
    shield,_=opaque_asset(ASSETS/'shield-source-v1.png',180)
    shield=shield.resize((115,210),Image.Resampling.LANCZOS);shield.save(ASSETS/'shield.png')
    atlas=pg.Surface((4160,5000),pg.SRCALPHA).convert_alpha();frames={};index=0;guards=[]
    def add(key,image,metal=None):
        nonlocal index
        surface=pg.image.frombytes(image.tobytes(),CELL,'RGBA');br,bb=rows(pg.mask.from_surface(surface,128),True)
        if metal is not None:sr,sb=rows(pg.mask.from_surface(pg.image.frombytes(metal.tobytes(),CELL,'RGBA'),128))
        else:sr,sb=[None]*500,[0,0,0,0]
        area=[index%8*520,index//8*500,*CELL];atlas.blit(surface,area)
        frames[key]=dict(area=area,anchor=260,rows=sr,bounds=sb,body_rows=br,body_bounds=bb);index+=1
    for step in range(37):
        q=step/36;q=q*q*(3-2*q)
        shield_y=round(258-160*q)
        metal=Image.new('RGBA',CELL);metal.alpha_composite(shield,(85,shield_y))
        # A visible telescopic forearm mount stays attached at both heights.
        mount=Image.new('RGBA',CELL);d=ImageDraw.Draw(mount)
        d.line((180,225,175,shield_y+50),fill=(34,38,43,255),width=14)
        d.line((177,225,172,shield_y+50),fill=(116,121,125,255),width=5)
        d.line((180,225,175,shield_y+50),fill=(166,128,72,255),width=2)
        d.ellipse((171,216,189,234),fill=(61,66,72,255),outline=(151,156,159,255),width=2)
        image=Image.alpha_composite(Image.alpha_composite(base,mount),metal);add(f'move-{step}',image,metal);guards.append(image)
    frames['action-0']=frames['move-0'];frames['action-1']=frames['move-36']
    for guard,source in zip(('low','high'),(guards[0],guards[-1])):
        for i in range(20):
            a=np.asarray(source).copy();t=i/19
            a[...,:3]=np.uint8(a[...,:3].astype(float)*(1-t*.85));a[...,3]=np.uint8(a[...,3]*(1-t)**1.4)
            add(f'defeat-{guard}-{i}',Image.fromarray(a))
    pg.image.save(atlas,ASSETS/'atlas.png')
    def point(x,y):return [85+(x-bounds.x)*scale,30+(y-bounds.y)*scale]
    eyes=[point(482,265),point(593,243)];forge=point(575,552)
    meta=dict(cell=CELL,foot=480,frames=frames,eyes=eyes,forge=forge)
    (ASSETS/'geometry.json').write_text(json.dumps(meta,separators=(',',':')),encoding='utf-8')
    glow=Image.new('RGBA',(520*8,500*3));eye_glow=Image.new('RGBA',(520*8,500))
    gyro=Image.open(ROOT/'assets/gyrosphere-rotation-v1.png').convert('RGBA').crop((0,0,44,44))
    for i in range(24):
        t=(i+1)/24;layer=Image.new('RGBA',CELL);d=ImageDraw.Draw(layer);cx,cy=forge
        radius=18+13*t
        for j in range(3):
            dy=(j-1)*15*(1-t*.3);d.ellipse((cx-radius,cy-7+dy,cx+radius,cy+7+dy),outline=(95,235,255,round(100+140*t)),width=2)
        for j in range(6):
            angle=(j/6+i/24)*math.tau;x=cx+radius*math.cos(angle);y=cy+20*math.sin(angle)
            d.line((x,y,cx,cy),fill=(160,248,255,round(60+100*t)),width=1)
        layer=Image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(5)),layer)
        ball=gyro.copy();ball.putalpha(ball.getchannel('A').point(lambda a,t=t:round(a*t)))
        layer.alpha_composite(ball,(round(cx-22),round(cy-22)));glow.alpha_composite(layer,(i%8*520,i//8*500))
    for i in range(8):
        layer=Image.new('RGBA',CELL);d=ImageDraw.Draw(layer)
        for cx,cy in eyes:
            r=3+i*.65;d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(255,25,15,160+i*12))
        layer=Image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(5)),layer);eye_glow.alpha_composite(layer,(i*520,0))
    glow.save(ASSETS/'synthesis.png');eye_glow.save(ASSETS/'eye-charge.png')
    dais,_=opaque_asset(ASSETS/'dais-source-v1.png',150);dais.resize((780,160),Image.Resampling.LANCZOS).save(ASSETS/'dais.png')
    plate=Image.open(ASSETS/'arena-source-v2.png').convert('RGB');w,h=plate.size;seam=840
    arena=Image.new('RGB',(1920,1080));arena.paste(plate.crop((0,0,w,seam)).resize((1920,975),Image.Resampling.LANCZOS),(0,0))
    arena.paste(plate.crop((0,seam,w,h)).resize((1920,105),Image.Resampling.LANCZOS),(0,975));arena.save(ASSETS/'arena.png')
    guards[0].save(ASSETS/'guard-low.png');guards[-1].save(ASSETS/'guard-high.png')
    print(json.dumps(dict(bounds=list(bounds),eyes=eyes,forge=forge,frames=index)));pg.quit()

if __name__=='__main__':bake()
