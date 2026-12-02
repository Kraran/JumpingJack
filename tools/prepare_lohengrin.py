"""Prepare rigid shield guards, luminous invocation and dissolution offline."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import json,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pygame as pg
from PIL import Image,ImageDraw,ImageFilter
from prepare_ares import rows

ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'assets/lohengrin'
CELL=(520,500);FOOT=480

def opaque_asset(path,threshold=245):
    raw=pg.image.load(str(path)).convert_alpha()
    mask=max(pg.mask.from_surface(raw,threshold).connected_components(100),key=lambda p:p.count())
    bounds=mask.get_bounding_rects()[0]
    image=Image.frombytes('RGBA',raw.get_size(),pg.image.tobytes(raw,'RGBA'))
    alpha=Image.frombytes('RGBA',raw.get_size(),pg.image.tobytes(mask.to_surface(setcolor=(255,255,255,255),unsetcolor=(0,0,0,0)),'RGBA')).getchannel('A')
    image.putalpha(alpha)
    return image.crop((bounds.left,bounds.top,bounds.right,bounds.bottom)),bounds

def bake():
    pg.init();pg.display.set_mode((1,1))
    body,source_bounds=opaque_asset(ASSETS/'body-source-v2.png')
    scale=450/body.height;size=(round(body.width*scale),450);body=body.resize(size,Image.Resampling.LANCZOS)
    base=Image.new('RGBA',CELL);base.alpha_composite(body,(85,30))
    # One opaque body avoids every exposed-armour gap during guard changes.
    base.save(ASSETS/'body.png')
    # The loose left cape is decorative: it must not be struck before the
    # metal held in front of the armour. Keep the actual torso, greaves,
    # helmet and sword in the physical silhouette.
    core=np.asarray(base).copy()
    for yy in range(110,440):
        left=160 if yy<245 else 190
        core[yy,:left,3]=0
    core=Image.fromarray(core)
    shield,_=opaque_asset(ASSETS/'shield-source-v1.png',160)
    shield=shield.resize((155,177),Image.Resampling.LANCZOS)
    shield.save(ASSETS/'shield.png')
    atlas=pg.Surface((520*8,500*10),pg.SRCALPHA).convert_alpha();frames={};index=0
    def add(key,image,metal=None,physical=None):
        nonlocal index
        surface=pg.image.frombytes(image.tobytes(),CELL,'RGBA')
        physical=surface if physical is None else pg.image.frombytes(physical.tobytes(),CELL,'RGBA')
        # Match the shield threshold: a faint antialiased rim must not become
        # a body hit a pixel in front of the metal that should parry the ray.
        br,bb=rows(pg.mask.from_surface(physical,128),True)
        if metal is not None:
            sh=pg.image.frombytes(metal.tobytes(),CELL,'RGBA');sr,sb=rows(pg.mask.from_surface(sh,128))
        else:sr,sb=[None]*500,[0,0,0,0]
        area=[index%8*520,index//8*500,*CELL];atlas.blit(surface,area)
        frames[key]=dict(area=area,anchor=260,rows=sr,bounds=sb,body_rows=br,body_bounds=bb)
        index+=1
    guards=[]
    for step in range(37):
        q=step/36;q=q*q*(3-2*q)
        metal=Image.new('RGBA',CELL);metal.alpha_composite(shield,(round(110+10*q),round(260-160*q)))
        image=Image.alpha_composite(base,metal);add(f'move-{step}',image,metal,Image.alpha_composite(core,metal));guards.append(image)
    frames['action-0']=frames['move-0'];frames['action-1']=frames['move-36']
    for guard,source in (('low',guards[0]),('high',guards[-1])):
        for step in range(20):
            array=np.asarray(source).copy();amount=step/19
            # Corruption dissolves upward into a pale silver silhouette.
            colour=array[...,:3].astype(float);light=(np.max(colour,axis=2)/255.)[...,None]
            array[...,:3]=np.uint8(np.clip(colour*(1-amount*.6)+np.array([210,225,236])*amount*.6*light,0,255))
            alpha=np.asarray(source)[...,3].astype(float)*(1-amount)**1.4
            array[...,3]=np.uint8(alpha);add(f'defeat-{guard}-{step}',Image.fromarray(array))
    pg.image.save(atlas,ASSETS/'atlas.png')
    (ASSETS/'geometry.json').write_text(json.dumps(dict(cell=CELL,foot=FOOT,frames=frames),separators=(',',':')),encoding='utf-8')
    # The sword stays rigid. Emission travels from hilt to tip, never a shot.
    hilt=(85+(780-source_bounds.x)*scale,30+(850-source_bounds.y)*scale)
    tip=(85+(1000-source_bounds.x)*scale,30+(1400-source_bounds.y)*scale)
    emission=Image.new('RGBA',(520*8,500*3))
    for i in range(24):
        progress=(i+1)/24;end=(hilt[0]+(tip[0]-hilt[0])*progress,hilt[1]+(tip[1]-hilt[1])*progress)
        line=Image.new('L',CELL);d=ImageDraw.Draw(line);d.line([hilt,end],fill=255,width=4)
        broad=line.filter(ImageFilter.GaussianBlur(7));narrow=line.filter(ImageFilter.GaussianBlur(2))
        glow=Image.new('RGBA',CELL,(210,35,55,0));glow.putalpha(broad.point(lambda a:min(190,a*2)))
        inner=Image.new('RGBA',CELL,(255,205,174,0));inner.putalpha(narrow)
        glow=Image.alpha_composite(glow,inner);core=Image.new('RGBA',CELL);ImageDraw.Draw(core).line([hilt,end],fill=(255,247,224,225),width=2)
        glow=Image.alpha_composite(glow,core);emission.alpha_composite(glow,(i%8*520,i//8*500))
    emission.save(ASSETS/'invocation-glow.png')
    effects=Image.new('RGBA',(160*8,80))
    for i in range(8):
        layer=Image.new('RGBA',(160,80));d=ImageDraw.Draw(layer);pulse=.75+.25*math.sin(i*math.tau/8)
        d.ellipse((18,23,142,58),outline=(235,67,86,round(210*pulse)),width=3)
        d.ellipse((28,28,132,52),outline=(249,225,204,round(180*pulse)),width=2)
        for j in range(8):
            a=(j/8+i/64)*math.tau;x=80+55*math.cos(a);y=40+14*math.sin(a)
            d.ellipse((x-2,y-2,x+2,y+2),fill=(255,192,178,180))
        effects.alpha_composite(Image.alpha_composite(layer.filter(ImageFilter.GaussianBlur(4)),layer),(i*160,0))
    effects.save(ASSETS/'summon-effects.png')
    dais,_=opaque_asset(ASSETS/'dais-source-v1.png',128)
    dais.resize((780,160),Image.Resampling.LANCZOS).save(ASSETS/'dais.png')
    plate=Image.open(ASSETS/'arena-source-v1.png').convert('RGB');w,h=plate.size;seam=814
    arena=Image.new('RGB',(1920,1080));arena.paste(plate.crop((0,0,w,seam)).resize((1920,975),Image.Resampling.LANCZOS),(0,0))
    arena.paste(plate.crop((0,seam,w,h)).resize((1920,105),Image.Resampling.LANCZOS),(0,975));arena.save(ASSETS/'arena.png')
    report=dict(body_scale=scale,source_bounds=list(source_bounds),sword_hilt=hilt,sword_tip=tip,frames=index)
    (ASSETS/'preparation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    guards[0].save(ASSETS/'guard-low.png');guards[-1].save(ASSETS/'guard-high.png');pg.quit();print(json.dumps(report,indent=2))

if __name__=='__main__':bake()
