"""Whole painted poses + guided Beier-Neely morph, protected face/feet/tail.

Same field interpolation technique as the approved Ares experiment. No arm
cutouts, no arm pivots, no independently assembled shoulders at any frame.
"""
import os,sys,json,math,hashlib
from pathlib import Path
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import pygame as pg
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare_ares import rows
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'assets/pyroclaste/whole-poses-v3'
CELL=(520,500);Y,X=np.mgrid[:500,:520].astype('float32');ROI=(120,0,240,190)

def premult(image):return np.asarray(image.convert('RGBa'),dtype='float32')/255
def picture(a):return Image.fromarray(np.rint(np.clip(a,0,1)*255).astype('uint8'),'RGBa').convert('RGBA')
def sample(a,x,y):
    x0=np.floor(x).astype('int32');y0=np.floor(y).astype('int32');fx=x-x0;fy=y-y0;out=np.zeros((*x.shape,4),'float32')
    for dx,dy,w in ((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
        xx=x0+dx;yy=y0+dy;valid=(xx>=0)&(xx<520)&(yy>=0)&(yy<500)
        out+=a[np.clip(yy,0,499),np.clip(xx,0,519)]*(w*valid)[...,None]
    return out
def warp(a,source,target):
    sx=np.zeros_like(X);sy=np.zeros_like(Y);total=np.zeros_like(X)
    for (sp,sq,importance),(dp,dq,_) in zip(source,target):
        sp,sq,dp,dq=map(np.asarray,(sp,sq,dp,dq));sd=sq-sp;dd=dq-dp;sl=max(.001,np.linalg.norm(sd));dl=max(.001,np.linalg.norm(dd))
        xx=X-dp[0];yy=Y-dp[1];u=(xx*dd[0]+yy*dd[1])/(dl*dl);v=(-xx*dd[1]+yy*dd[0])/dl
        px=sp[0]+u*sd[0]-v*sd[1]/sl;py=sp[1]+u*sd[1]+v*sd[0]/sl
        distance=np.where(u<0,np.hypot(xx,yy),np.where(u>1,np.hypot(X-dq[0],Y-dq[1]),np.abs(v)))
        weight=importance*(math.sqrt(dl)/(2+distance))**2;sx+=(px-X)*weight;sy+=(py-Y)*weight;total+=weight
    # Short field corrections only; the five painted keys provide the real anatomy.
    return sample(a,X+np.clip(sx/total,-12,12),Y+np.clip(sy/total,-12,12))

def lines(elbows,wrists):
    return [((161,159),elbows[0],8.),(elbows[0],wrists[0],16.),((309,159),elbows[1],8.),(elbows[1],wrists[1],16.),
            ((240,30),(240,118),12.),((150,450),(330,450),14.),((400,240),(400,430),12.),((235,170),(235,325),2.)]

def spans(image):return rows(pg.mask.from_surface(pg.image.frombytes(image.tobytes(),image.size,'RGBA'),128),True)

def bake():
    pg.init();pg.display.set_mode((1,1));OUT.mkdir(exist_ok=True)
    paths=[OUT/'low-source.png',OUT/'quarter-source.png',ROOT/'assets/pyroclaste/whole-poses-v2/low-source.png',OUT/'three-quarter-source.png',ROOT/'assets/pyroclaste/whole-poses-v2/high-source.png']
    originals=[Image.open(p).convert('RGBA') for p in paths]
    # One common scale and canvas anchor: never normalize the endpoints separately.
    size=(354,450)
    def normalize(source):
        img=Image.new('RGBA',CELL);img.alpha_composite(source.resize(size,Image.Resampling.LANCZOS),(84,30));return img
    poses=[normalize(p) for p in originals];a=[premult(p) for p in poses]
    elbows=[((148,261),(303,261)),((146,245),(310,245)),((142,239),(309,239)),((143,218),(309,218)),((142,197),(309,197))]
    wrists=[((142,367),(277,367)),((180,324),(242,324)),((245,281),(196,281)),((283,182),(180,182)),((283,139),(180,139))]
    guides=[lines(e,w) for e,w in zip(elbows,wrists)]
    dynamic=Image.new('L',CELL);d=ImageDraw.Draw(dynamic);d.polygon([(115,128),(325,128),(348,225),(330,410),(102,410),(104,215)],fill=255)
    dm=np.asarray(dynamic.filter(ImageFilter.GaussianBlur(2)))/255
    # All stationary pixels are copied exactly, not re-interpolated.
    dm[:122]=0;dm[416:]=0;dm[:,350:]=0
    guards=[];frames={};atlas=Image.new('RGBA',(520*8,500*4));shield_masks=[]
    polygons=[[(108,245),(168,242),(178,395),(105,405)],[(112,242),(171,245),(220,330),(160,350),(110,283)],[(125,222),(210,246),(282,231),(328,243),(312,308),(174,321),(112,278)],[(128,167),(313,167),(337,252),(292,280),(173,279),(125,233)],[(128,126),(313,126),(337,211),(292,239),(173,238),(125,192)]]
    # Near and far forearms are one painted guard, their metal-like scales are the physical parry.
    for step in range(25):
        t=step/24;q=t*t*(3-2*t);segment=min(3,int(q*4));u=q*4-segment
        target=[(tuple(np.array(p)*(1-u)+np.array(r)*u),tuple(np.array(v)*(1-u)+np.array(w)*u),imp) for (p,v,imp),(r,w,_) in zip(guides[segment],guides[segment+1])]
        left=warp(a[segment],guides[segment],target);right=warp(a[segment+1],guides[segment+1],target)
        result=a[0]*(1-dm[...,None])+(left*(1-u)+right*u)*dm[...,None]
        img=picture(result);guards.append(img)
        # Offline masks follow the same field morph as the painted forearms.
        mask_images=[]
        for index in (segment,segment+1):
            mask=Image.new('RGBA',CELL);draw=ImageDraw.Draw(mask)
            draw.polygon(polygons[index],fill='white')
            if index==0:draw.polygon([(268,245),(328,242),(331,395),(261,405)],fill='white')
            if index==1:draw.polygon([(274,242),(330,242),(315,283),(254,350),(220,330)],fill='white')
            mask_images.append(warp(premult(mask),guides[index],target))
        shield=(mask_images[0]*(1-u)+mask_images[1]*u)[...,3]
        shield=np.minimum(shield,np.asarray(img)[...,3]/255)
        metal=np.zeros((500,520,4),'uint8');metal[:,:,3]=np.rint(shield*255).astype('uint8')
        sr,sb=spans(Image.fromarray(metal));br,bb=spans(img)
        area=[step%8*520,step//8*500,520,500];atlas.alpha_composite(img,tuple(area[:2]));frames[str(step)]=dict(area=area,anchor=260,rows=sr,bounds=sb,body_rows=br,body_bounds=bb)
        if step in (0,6,12,18,24):img.save(OUT/f'pose-{step:02}.png')
    atlas.save(OUT/'guard-atlas.png')
    # Whole painted open mouth, with the same continuous neck warp as Ares.
    open_pose=normalize(Image.open(OUT/'open-source.png').convert('RGBA'));closed=guards[0]
    selection=Image.new('L',CELL);d=ImageDraw.Draw(selection)
    d.polygon([(165,18),(302,18),(312,110),(281,150),(217,140),(165,112)],fill=255)
    weight=np.asarray(selection)/255;weight[120:]*=np.clip((152-np.arange(120,500))/32,0,1)[:,None]
    erase=(weight>0).astype(float)
    # Keep a generous stationary lower neck and the rear dorsal plates behind
    # the moving portrait. Erasing them creates a triangular sky hole on tilt.
    erase[108:]*=np.clip((122-np.arange(108,500))/14,0,1)[:,None]
    erase[:,275:]*=np.clip((303-np.arange(275,520))/28,0,1)[None,:]
    count=25;opening=9;tiles=[];head_rows=[];mouths=[];rx,ry,rw,rh=ROI
    # A gentle continuous field turns the face while pinning the neck attachment.
    for oi in range(opening):
        u=oi/(opening-1);portrait=(premult(closed)*(1-u)+premult(open_pose)*u)*weight[...,None]
        for hi in range(count):
            angle=math.radians(-36+hi*3);c,s=math.cos(angle),math.sin(angle);pivot=(251,134)
            sx=pivot[0]+c*(X-pivot[0])-s*(Y-pivot[1]);sy=pivot[1]+s*(X-pivot[0])+c*(Y-pivot[1])
            img=picture(sample(portrait,sx,sy));tile=img.crop((rx,ry,rx+rw,ry+rh));tiles.append(tile)
            clipped=Image.new('RGBA',CELL);clipped.alpha_composite(tile,(rx,ry));hr,hb=spans(clipped);head_rows.append(hr)
            dx,dy=184-pivot[0],105-pivot[1];mouths.append([pivot[0]+dx*c+dy*s,pivot[1]-dx*s+dy*c])
    head_atlas=Image.new('RGBA',(rw*16,rh*math.ceil(len(tiles)/16)))
    for i,img in enumerate(tiles):head_atlas.alpha_composite(img,(i%16*rw,i//16*rh))
    head_atlas.save(OUT/'head-atlas.png')
    # Erase only the original head, preserving the painted arm under its chin.
    atlas=Image.new('RGBA',(520*8,500*4))
    for step,img in enumerate(guards):
        clean=picture(premult(img)*(1-erase[...,None]));br,bb=spans(clean);frames[str(step)]['body_rows']=br;frames[str(step)]['body_bounds']=bb
        atlas.alpha_composite(clean,(step%8*520,step//8*500))
    atlas.save(OUT/'guard-atlas.png')
    soles=np.asarray(guards[0])[...,3]
    foot=max(y for y in range(400,500) if (soles[y,90:380]>=160).sum()>=20)+1
    meta=dict(cell=CELL,foot=foot,frames=frames,roi=ROI,head_rows=head_rows,mouths=mouths,head_count=count,opening_count=opening,angles=list(range(-36,37,3)))
    (OUT/'geometry.json').write_text(json.dumps(meta,separators=(',',':')),encoding='utf-8')
    # Chest-only luminous mask generated from the real fixed torso seams.
    base=np.array(guards[0]);yy,xx=np.indices((500,520));mask=(base[:,:,0]>base[:,:,1]*1.6)&(base[:,:,0]>145)&(yy>125)&(yy<245)&(xx>185)&(xx<290)
    glow=Image.new('RGBA',(520*8,500*2))
    for i in range(16):
        z=np.zeros_like(base);z[:,:,:3]=(255,170,28);z[:,:,3]=(mask*(60+195*i/15)).astype('uint8');p=Image.fromarray(z)
        p=Image.alpha_composite(p.filter(ImageFilter.GaussianBlur(6)),p);glow.alpha_composite(p,(i%8*520,i//8*500))
    glow.save(OUT/'chest-glow.png')
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    report=dict(method='Whole-pose guided field morph, same algorithm as approved Ares',poses=25,head_tiles=len(tiles),source_hashes=hashes,protected_pixels_exact=all(np.array_equal(np.array(g)[dm==0],np.array(guards[0])[dm==0]) for g in guards))
    (OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report));pg.quit()

if __name__=='__main__':bake()
