"""Bake whole painted keys, guided guard morphs and resident lightning FX."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import json,math,sys,hashlib,random,argparse
from pathlib import Path
import numpy as np
import pygame as pg
from PIL import Image,ImageDraw,ImageFilter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare_ares import rows
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'assets/zeus'
CELL=(520,500);FOOT=480
LOWER_BODY=300
HEAD_ROI=(224,60,116,112)
HEAD_PIVOT=(281,147)
HEAD_COUNT=25
Y,X=np.mgrid[:500,:520].astype('float32')


def premult(image):return np.asarray(image.convert('RGBa'),dtype='float32')/255


def picture(array):return Image.fromarray(np.rint(np.clip(array,0,1)*255).astype('uint8'),'RGBa').convert('RGBA')


def head_patch(body,index):
    """Bend the portrait around its neck; the shoulder seam stays stationary."""
    x,y,w,h=HEAD_ROI;yy,xx=np.mgrid[y:y+h,x:x+w].astype('float32')
    weight=np.clip((158-yy)/27,0,1);weight=weight*weight*(3-2*weight)
    angle=np.deg2rad(8*index/24)*weight;c=np.cos(angle);s=np.sin(angle)
    dx=xx-HEAD_PIVOT[0];dy=yy-HEAD_PIVOT[1]
    sx=HEAD_PIVOT[0]+c*dx-s*dy;sy=HEAD_PIVOT[1]+s*dx+c*dy
    x0=np.floor(sx).astype('int32');y0=np.floor(sy).astype('int32');fx=sx-x0;fy=sy-y0
    source=premult(body);out=np.zeros((h,w,4),dtype='float32')
    for a,b,k in ((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
        out+=source[y0+b,x0+a]*k[...,None]
    return picture(out)


def heads(guards,bodies,shields):
    """Bake each guard occlusion after the head bend, keeping Medusa rigid."""
    x,y,w,h=HEAD_ROI;mapping={};patch_rows={};tiles=[];dedupe={};cols=16
    neutral_mismatch=0;shield_mismatch=0
    for step,(guard,body,shield) in enumerate(zip(guards,bodies,shields)):
        key=f'guard-{step}';mapping[key]=[];patch_rows[key]=[]
        metal=shield.crop((x,y,x+w,y+h));shield_alpha=np.asarray(metal)[...,3]
        original=np.asarray(guard.crop((x,y,x+w,y+h)))
        for index in range(HEAD_COUNT):
            patch=(guard.crop((x,y,x+w,y+h)) if index==0
                   else Image.alpha_composite(head_patch(body,index),metal))
            pixels=np.asarray(patch)
            shield_mismatch+=int(np.count_nonzero(np.any(pixels!=original,axis=2)&(shield_alpha==255)))
            if index==0:neutral_mismatch+=int(np.count_nonzero(pixels!=original))
            digest=hashlib.sha256(patch.tobytes()).hexdigest()
            if digest not in dedupe:dedupe[digest]=len(tiles);tiles.append(patch)
            mapping[key].append(dedupe[digest]);runs=[]
            solid=(pixels[...,3]>=128)&((np.arange(x,x+w)[None,:]>=225)|(shield_alpha>=128))
            for line in solid:
                edges=np.flatnonzero(np.diff(np.r_[False,line,False])).tolist()
                runs.append([v+x for v in edges] if edges else None)
            patch_rows[key].append(runs)
            # The replacement is confined to this ROI, entirely above the legs.
            assert y+h<LOWER_BODY
    assert neutral_mismatch==shield_mismatch==0
    atlas=Image.new('RGBA',(cols*w,math.ceil(len(tiles)/cols)*h))
    for i,tile in enumerate(tiles):atlas.paste(tile,(i%cols*w,i//cols*h))
    atlas.save(OUT/'head-atlas.png')
    data=dict(roi=HEAD_ROI,pivot=HEAD_PIVOT,count=HEAD_COUNT,max_degrees=8,columns=cols,
              frames=mapping,rows=patch_rows,tiles=len(tiles))
    (OUT/'head-geometry.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
    return dict(tiles=len(tiles),size=atlas.size,neutral_mismatches=neutral_mismatch,
                opaque_shield_mismatches=shield_mismatch)


def warp(a,source,target):
    sx=np.zeros_like(X);sy=np.zeros_like(Y);total=np.zeros_like(X)
    for (sp,sq,importance),(dp,dq,_) in zip(source,target):
        sp,sq,dp,dq=map(np.asarray,(sp,sq,dp,dq));sd=sq-sp;dd=dq-dp
        sl=max(.001,np.linalg.norm(sd));dl=max(.001,np.linalg.norm(dd))
        xx=X-dp[0];yy=Y-dp[1];u=(xx*dd[0]+yy*dd[1])/(dl*dl);v=(-xx*dd[1]+yy*dd[0])/dl
        px=sp[0]+u*sd[0]-v*sd[1]/sl;py=sp[1]+u*sd[1]+v*sd[0]/sl
        distance=np.where(u<0,np.hypot(xx,yy),np.where(u>1,np.hypot(X-dq[0],Y-dq[1]),np.abs(v)))
        weight=importance*(math.sqrt(dl)/(2+distance))**2
        sx+=(px-X)*weight;sy+=(py-Y)*weight;total+=weight
    x=X+np.clip(sx/total,-64,64);y=Y+np.clip(sy/total,-64,64)
    x0=np.floor(x).astype('int32');y0=np.floor(y).astype('int32');fx=x-x0;fy=y-y0
    out=np.zeros_like(a)
    for dx,dy,w in ((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
        xx=x0+dx;yy=y0+dy;valid=(xx>=0)&(xx<520)&(yy>=0)&(yy<500)
        out+=a[np.clip(yy,0,499),np.clip(xx,0,519)]*(w*valid)[...,None]
    return out


def guides(center):
    x,y=center
    return [((250,80),(290,110),40),((160,473),(385,473),80),((285,170),(285,365),16),
            ((230,175),(x,y-30),2),((x-65,y),(x+65,y),15),((x,y-65),(x,y+65),15)]


def effect_line(draw,points,alpha=255,branch=False):
    draw.line(points,fill=(255,167,12,round(alpha*.25)),width=5 if branch else 9)
    draw.line(points,fill=(255,219,38,round(alpha*.85)),width=2 if branch else 4)
    draw.line(points,fill=(255,255,194,alpha),width=1)


def electric_glow(image):
    return Image.alpha_composite(image.filter(ImageFilter.GaussianBlur(2.2)),image)


def bolt_paths(phase):
    """Stable seed, irregular forks: crackle changes shape, never trajectory."""
    rng=random.Random(6317+phase*919)
    points=[(-34+n*6.8,(1-abs(-34+n*6.8)/38)*rng.uniform(3,8)*(-1 if n%2 else 1))
            for n in range(11)]
    paths=[(points,False)]
    for n in (2,4,6,8):
        x,y=points[n];side=rng.choice((-1,1));length=rng.uniform(11,20)
        branch=[(x,y),(x+3,y+side*length*.38),(x-2,y+side*length*.65),(x+5,y+side*length)]
        paths.append((branch,True))
        if (phase+n)%3==0:
            paths.append(([branch[1],(x-5,y+side*length*.55),(x-8,y+side*length*.8)],True))
    return paths


def effects():
    charge=Image.new('RGBA',(160*8,160*3))
    for i in range(24):
        image=Image.new('RGBA',(160,160));d=ImageDraw.Draw(image);rng=random.Random(3571+i*31)
        for strand in range(3):
            points=[(20+t*118,120-t*92+(rng.uniform(-8,8) if 0<t<1 else 0))
                    for t in (0,.12,.27,.39,.56,.7,.84,1)]
            effect_line(d,points,170+rng.randrange(86),branch=strand>0)
            for n in (2,4,6):
                x,y=points[n];side=rng.choice((-1,1))
                effect_line(d,[(x,y),(x-5,y+side*5),(x-13,y+side*8),(x-11,y+side*13)],190,True)
        charge.alpha_composite(electric_glow(image),(i%8*160,i//8*160))
    charge.save(OUT/'charge.png')
    bolts=Image.new('RGBA',(96*16,96*12))
    for direction in range(16):
        angle=math.tau*direction/16;c,s=math.cos(angle),math.sin(angle)
        for phase in range(12):
            image=Image.new('RGBA',(96,96));d=ImageDraw.Draw(image)
            for points,branch in bolt_paths(phase):
                rotated=[(48+x*c-y*s,48+x*s+y*c) for x,y in points]
                effect_line(d,rotated,205+(phase*37)%51 if not branch else 150+(phase*29)%90,branch)
            bolts.alpha_composite(electric_glow(image),(direction*96,phase*96))
    bolts.save(OUT/'bolts.png')
    impacts=Image.new('RGBA',(128*12,128))
    for i in range(12):
        image=Image.new('RGBA',(128,128));d=ImageDraw.Draw(image);t=i/11;rng=random.Random(9241+i*73)
        for ray in range(18):
            angle=ray*math.tau/18+rng.uniform(-.12,.12);r=(12+36*t)*rng.uniform(.65,1)
            pts=[(64+math.cos(angle)*(r*f)+rng.uniform(-3,3),64+math.sin(angle)*(r*f)+rng.uniform(-3,3))
                 for f in (.05,.3,.5,.75,1)]
            effect_line(d,pts,round(245*(1-t)),branch=ray%3!=0)
            if ray%2==0:
                x,y=pts[2]
                effect_line(d,[(x,y),(x+math.cos(angle+.8)*r*.3,y+math.sin(angle+.8)*r*.3)],round(180*(1-t)),True)
        flash=round(8*(1-t));d.ellipse((64-flash,64-flash,64+flash,64+flash),fill=(255,250,176,round(220*(1-t)**2)))
        impacts.alpha_composite(electric_glow(image),(i*128,0))
    impacts.save(OUT/'impacts.png')


def medusa_disk(pose):
    # The painted rim is a tilted ellipse. Sample just inside the gold
    # so neither transparent fringe nor the tunic enters the rigid disk.
    metal=pose.convert('RGB').transform((160,160),Image.Transform.AFFINE,
        (62/78,-4/78,202.5-80*58/78,0,67/78,331.5-80*67/78),
        Image.Resampling.BICUBIC)
    y,x=np.mgrid[:160,:160]
    coverage=np.clip(78.5-np.hypot(x-79.5,y-79.5),0,1)
    metal.putalpha(Image.fromarray(np.rint(coverage*255).astype('uint8')))
    return metal


def prepare():
    pg.init();pg.display.set_mode((1,1))
    sheet=Image.open(OUT/'guard-source-v2.png').convert('RGBA');poses=[]
    for index in range(5):
        cell=sheet.crop((round(index*sheet.width/5),0,round((index+1)*sheet.width/5),sheet.height))
        # Use a common canvas and baseline, with no per-frame size fitting.
        # Generated variations outside the moving arm are excluded below.
        array=np.array(cell);array[:,:,3]=np.where(array[:,:,3]>=128,255,0)
        cell=Image.fromarray(array).resize((304,507),Image.Resampling.LANCZOS)
        image=Image.new('RGBA',CELL);image.alpha_composite(cell,(120,15));poses.append(image)
    centers=[(204,333),(208,290),(202,261),(205,234),(206,211)]
    arrays=[premult(p) for p in poses];features=[guides(c) for c in centers]
    # The raised guard exposes a complete leg. Keep that whole lower body,
    # including its own feet, rather than joining a moving knee to fixed boots.
    # The low guard's painted shield hides this region in its source image.
    stable=arrays[-1]
    dynamic=Image.new('L',CELL);ImageDraw.Draw(dynamic).polygon([(115,128),(264,128),(282,210),(277,416),(105,416)],fill=255)
    dm=np.asarray(dynamic.filter(ImageFilter.GaussianBlur(2)))/255
    # The five painted chins differ by up to 18 px. Keep the entire beard
    # on the portrait layer. The highest key already contains a painted
    # shield rim below the beard. The middle key exposes the collar and
    # shoulder together, seven pixels to the right of the portrait.
    collar=np.clip((Y-126)/6,0,1)*np.clip((281-X)/13,0,1)*np.clip((191-Y)/8,0,1)
    stable=stable.copy()
    mix=collar[:191,:281,None]
    stable[:191,:281]=stable[:191,:281]*(1-mix)+arrays[2][:191,7:288]*mix
    # The low guard exposes the full chest and belt. Register them once
    # under the collar, fading into the raised guard's unobstructed skirt.
    torso=np.clip((Y-163)/9,0,1)*np.clip((293-X)/18,0,1)
    torso*=np.clip((X-215)/9,0,1)
    torso*=np.clip((np.minimum(286,263+(X-226)*.55)-Y)/10,0,1)
    mix=torso[:286,:293,None]
    stable[:286,:293]=stable[:286,:293]*(1-mix)+arrays[0][:286,13:306]*mix
    # Confine the morph to the shield arm, following the armpit and cape.
    arm_edge=np.interp(Y,[177,198,219],[224,234,231])
    dm*=np.clip((Y-164)/17,0,1)*np.clip((arm_edge-X)/7,0,1)
    # Register the upper arm to the same shoulder, easing out before the elbow.
    for pose,shift in zip(arrays,(18,14,7,2,0)):
        if not shift:continue
        weight=np.clip((223-Y[:223,:282])/53,0,1)*np.clip((282-X[:223,:282])/18,0,1)
        sx=X[:223,:282]+shift*weight
        x0=sx.astype('int32');fraction=(sx-x0)[...,None]
        yy=np.arange(223)[:,None]
        pose[:223,:282]=pose[yy,x0]*(1-fraction)+pose[yy,x0+1]*fraction
    dm*=np.clip((LOWER_BODY-Y)/10,0,1)
    # Metal remains one rigid painted disk while whole anatomical arm poses
    # are morphed behind it. The Medusa face never stretches or crossfades.
    metal=medusa_disk(poses[0])
    frames={};atlas=Image.new('RGBA',(520*8,500*10));index=0;guards=[];lower_body_changes=[];bodies=[];shields=[]
    def add(key,image,shield=None):
        nonlocal index
        surface=pg.image.frombytes(image.tobytes(),CELL,'RGBA')
        opaque=pg.mask.from_surface(surface,128)
        # The loose left cape is decorative; only the held metal and actual
        # torso/limbs should intercept a shot coming from the left.
        core=pg.Mask(CELL)
        for y in range(500):
            left=225 if y<335 else 145
            for x in range(left,470):
                if opaque.get_at((x,y)):core.set_at((x,y))
        sh=pg.Mask(CELL)
        if shield is not None:
            sh=pg.mask.from_surface(pg.image.frombytes(shield.tobytes(),CELL,'RGBA'),128);core.draw(sh,(0,0))
        br,bb=rows(core,True);sr,sb=rows(sh)
        area=[index%8*520,index//8*500,*CELL];atlas.alpha_composite(image,tuple(area[:2]))
        frames[key]=dict(area=area,anchor=290,rows=sr,bounds=sb,body_rows=br,body_bounds=bb,bolt_tip=[280,365])
        index+=1
    for step in range(37):
        q=step/36;q=q*q*(3-2*q);segment=min(3,int(q*4));u=q*4-segment
        target=[(tuple(np.array(p)*(1-u)+np.array(r)*u),tuple(np.array(v)*(1-u)+np.array(w)*u),imp)
                for (p,v,imp),(r,w,_) in zip(features[segment],features[segment+1])]
        a=warp(arrays[segment],features[segment],target);b=warp(arrays[segment+1],features[segment+1],target)
        image=picture(stable*(1-dm[...,None])+(a*(1-u)+b*u)*dm[...,None])
        # The arm warp can pull fragments of the painted keys outside the
        # disk. Only the rigid shield occupies this strip above the cape.
        image.paste((0,0,0,0),(0,0,166,LOWER_BODY))
        cx,cy=np.array(centers[segment])*(1-u)+np.array(centers[segment+1])*u
        shield=Image.new('RGBA',CELL);shield.alpha_composite(metal,(round(cx-80),round(cy-80)))
        bodies.append(image.copy());shields.append(shield)
        image.alpha_composite(shield);guards.append(image);add(f'guard-{step}',image,shield)
        visible=(np.asarray(shield)[...,3]==0)&(Y>=LOWER_BODY)
        lower_body_changes.append(int(np.count_nonzero(np.any(np.asarray(image)!=np.asarray(picture(stable)),axis=2)&visible)))
        if step in (0,9,18,27,36):image.save(OUT/f'pose-{step:02}.png')
    for guard,source in (('low',guards[0]),('high',guards[-1])):
        for step in range(20):
            a=np.asarray(source).copy();t=step/19
            a[...,:3]=np.uint8(np.clip(a[...,:3]*(1-t)+np.array([184,228,255])*t,0,255))
            a[...,3]=np.uint8(a[...,3]*(1-t)**1.4)
            add(f'defeat-{guard}-{step}',Image.fromarray(a))
    atlas.save(OUT/'atlas.png')
    (OUT/'geometry.json').write_text(json.dumps(dict(cell=CELL,foot=FOOT,frames=frames),separators=(',',':')))
    effects()
    # Ignore only pixels actually covered by the moving disk, including its
    # translucent outline, when checking the stationary anatomical base.
    assert not any(lower_body_changes),lower_body_changes
    head_report=heads(guards,bodies,shields)
    report=dict(guard_frames=37,defeat_frames=40,stationary_head_feet=True,rigid_medusa=True,
                stationary_lower_body_from_y=LOWER_BODY,visible_lower_body_changes=lower_body_changes,
                head_follow=head_report)
    (OUT/'preparation.json').write_text(json.dumps(report,indent=2));print(report);pg.quit()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--effects',action='store_true')
    args=parser.parse_args()
    if args.effects:effects()
    else:prepare()
