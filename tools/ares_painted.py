"""Prepare complete repainted Arès poses; no articulated sprite parts.

Registration transforms each complete drawing once, using its head and both
soles. All sampling, transparency cleanup and collision masks are baked here.
"""
import copy
import json
import math
import numpy as np
import pygame as pg
from PIL import Image, ImageChops


def cells(path,columns,count):
    sheet=Image.open(path).convert('RGBA');width,height=sheet.size
    nrows=math.ceil(count/columns)
    for i in range(count):
        bounds=(round(i%columns*width/columns),round(i//columns*height/nrows),
                round((i%columns+1)*width/columns),round((i//columns+1)*height/nrows))
        image=sheet.crop(bounds).convert('RGBa').resize((512,512),Image.Resampling.LANCZOS).convert('RGBA')
        surface=pg.image.frombytes(image.tobytes(),image.size,'RGBA')
        mask=pg.Mask((512,512))
        for component in pg.mask.from_surface(surface,64).connected_components(256):mask.draw(component,(0,0))
        keep=Image.frombytes('RGBA',(512,512),pg.image.tobytes(mask.to_surface(setcolor=(255,255,255,255),unsetcolor=(0,0,0,0)),'RGBA')).getchannel('A')
        image.putalpha(ImageChops.multiply(image.getchannel('A'),keep))
        yield image


def sole(image,left,right):
    alpha=np.asarray(image.getchannel('A'))
    last=None
    for y in range(400,image.height):
        if np.count_nonzero(alpha[y,left:right]>=160)>=20:last=y
    if last is None:raise ValueError('Missing painted sole')
    xs=np.where(np.any(alpha[max(400,last-7):last+1,left:right]>=160,axis=0))[0]
    return (left+(int(xs.min())+int(xs.max()))/2,last+1)


def register(image,high=None):
    alpha=np.asarray(image.getchannel('A'))
    # A high shield can enter y=90..100; never mistake its rim for the head.
    ys,xs=np.where(alpha[:80,130:330]>=160)
    if not len(xs):raise ValueError('Missing painted head')
    crown=int(ys.min())
    # Use hair/upper face only. A cape clasp or shoulder can otherwise enter
    # the bottom of a fixed head window and move the apparent head sideways.
    ys,xs=np.where(alpha[crown:crown+50,130:330]>=160)
    head=(130+(int(xs.min())+int(xs.max()))/2,crown)
    feet=[sole(image,65,195),sole(image,305,435)]
    # Independent painted sheets can have different stances even at the same
    # height. A single affine fit would squash the head to align those soles.
    # Register the complete painting smoothly instead, retaining head width.
    width=int(xs.max())-int(xs.min())
    left_y=crown+float(np.mean(ys[xs==xs.min()]))
    right_y=crown+float(np.mean(ys[xs==xs.max()]))
    vertical=450/(min(point[1] for point in feet)-crown)
    source=[*feet,head,(head[0]-width/2,left_y),(head[0]+width/2,right_y),
            (head[0]+14,crown+90),(head[0]+14,crown+195)]
    target=[(135.,481.),(365.,482.),(245.,31.),(214.,31+(left_y-crown)*vertical),
            (276.,31+(right_y-crown)*vertical),(259.,121.),(259.,226.)]
    # Keep whole painted feet rigid enough that the registration cannot bend
    # their toes around a single sole-center constraint.
    for (_px,py),left,right,tx,ty,near in zip(feet,(65,305),(195,435),(135,365),(481,482),(False,True)):
        band=alpha[max(400,round(py)-8):round(py),left:right]
        occupied=np.where(np.any(band>=160,axis=0))[0]
        lo,hi=left+int(occupied.min()),left+int(occupied.max())
        source.extend(((lo,py-3),(hi,py-3),(lo+12 if near else hi-12,py-24)))
        target.extend(((tx-32,ty-3),(tx+32,ty-3),(tx-20 if near else tx+20,ty-24)))
    if high is not None:
        cx,cy,rx,ry=shield_ellipse(image,high)
        tx,ty=145+35*high,378-190*high
        for u,v in ((0,0),(-1,0),(1,0),(0,-1),(0,1),(-.7,-.7),(.7,.7)):
            source.append((cx+rx*u,cy+ry*v));target.append((tx+73*u,ty+80*v))
    for point in ((0.,0.),(512.,0.),(0.,512.),(512.,512.)):
        source.append(point);target.append(point)
    mapping=PaintingMap(source,target)
    result=mapping.apply(image)
    if high is not None and high<.75:
        # Inspect actual transparent gaps between the painted fist and rim.
        # This is more reliable than classifying bronze-toned skin by color.
        probe=np.asarray(result.getchannel('A'));tx,ty=145+35*high,378-190*high
        top=round(ty-80);gaps=[]
        for x in range(round(tx-30),round(tx+16)):
            start=None
            for y in range(max(1,top-45),min(499,top+8)):
                if probe[y,x]<64 and probe[y-1,x]>=160:start=y
                if start is not None and probe[y,x]>=160:
                    if 3<=y-start<=35 and y>=top-5:gaps.append((x,start-1))
                    start=None
        if len(gaps)>=3:
            point=np.median(np.asarray(gaps),axis=0)
            source.append(tuple(mapping.points([point])[0]));target.append((tx-5,ty-81))
            mapping=PaintingMap(source,target);result=mapping.apply(image)
    return result,mapping,head,feet


class PaintingMap:
    """Smooth whole-drawing registration, never separate rotating parts."""
    def __init__(self,source,target):
        self.source=np.asarray(source)/512.;self.target=np.asarray(target)/512.
        n=len(source);delta=self.target[:,None]-self.target[None,:]
        r2=np.sum(delta*delta,axis=2)
        kernel=r2*np.log(r2+1e-12)
        p=np.column_stack((np.ones(n),self.target))
        system=np.block([[kernel+np.eye(n)*1e-7,p],[p.T,np.zeros((3,3))]])
        self.weights=np.linalg.solve(system,np.vstack((self.source,np.zeros((3,2)))))
        # Forward map exists only for precise metadata points.
        d=self.source[:,None]-self.source[None,:];r2=np.sum(d*d,axis=2)
        q=np.column_stack((np.ones(n),self.source))
        self.forward=np.linalg.solve(np.block([[r2*np.log(r2+1e-12)+np.eye(n)*1e-7,q],[q.T,np.zeros((3,3))]]),np.vstack((self.target,np.zeros((3,2)))))

    def points(self,points,forward=False):
        original=np.asarray(points,dtype=float)
        points=original/512.;centers=self.source if forward else self.target
        d=points[:,None]-centers[None,:];r2=np.sum(d*d,axis=2)
        matrix=np.column_stack((r2*np.log(r2+1e-12),np.ones(len(points)),points))
        result=matrix@(self.forward if forward else self.weights)*512.
        if forward:
            # Match the inverse sampler, rather than assuming two separately
            # fitted smooth maps are exact mathematical inverses.
            for _ in range(8):
                error=self.points(result)-original
                if np.max(np.abs(error))<.001:break
                dx=(self.points(result+[.1,0])-self.points(result-[.1,0]))/.2
                dy=(self.points(result+[0,.1])-self.points(result-[0,.1]))/.2
                for i in range(len(result)):
                    result[i]-=np.linalg.solve(np.column_stack((dx[i],dy[i])),error[i])
        return result

    def apply(self,image):
        mesh=[]
        for y in range(0,500,20):
            for x in range(0,520,20):
                box=(x,y,x+20,min(500,y+20))
                corners=[(box[0],box[1]),(box[0],box[3]),(box[2],box[3]),(box[2],box[1])]
                mesh.append((box,tuple(self.points(corners).reshape(-1))))
        return image.convert('RGBa').transform((520,500),Image.Transform.MESH,mesh,Image.Resampling.BICUBIC).convert('RGBA')

    def tolist(self):return dict(source=(self.source*512).tolist(),target=(self.target*512).tolist())


def transformed(image,forward):
    return forward.apply(image)


def shield_ellipse(image,high):
    """Follow the actual painted shield rim, then clip to opaque artwork."""
    alpha=np.asarray(image.getchannel('A'))
    expected=386-205*high
    profile=[]
    for y in range(max(0,round(expected-80)),min(512,round(expected+80))):
        xs=np.where(alpha[y,35:245]>=160)[0]
        if len(xs):profile.append((int(xs[0])+35,y))
    rim=min(x for x,y in profile)
    front=[y for x,y in profile if x<=rim+3]
    cy=sum(front)/len(front);cx=rim+77;rx,ry=77,84
    arc=np.asarray([(x-rim,y-cy) for x,y in profile if x<=rim+30],dtype=float)
    if len(arc)>12:
        x,y=arc[:,0],arc[:,1]
        a,b,c,d=np.linalg.lstsq(np.column_stack((y*y,y,x,np.ones(len(x)))),x*x,rcond=None)[0]
        if a<0:
            ox=c/2;oy=-b/(2*a);r2=d+ox*ox-a*oy*oy
            if r2>0:
                candidate=(math.sqrt(r2),math.sqrt(r2/-a))
                if 55<candidate[0]<100 and 60<candidate[1]<110:
                    cx,cy=ox+rim,cy+oy;rx,ry=candidate
    return cx,cy,rx,ry


def metal_layer(image,high):
    cx,cy,rx,ry=shield_ellipse(image,high)
    from PIL import ImageDraw
    gate=Image.new('L',(512,512))
    ImageDraw.Draw(gate).ellipse((cx-rx-1,cy-ry-1,cx+rx+1,cy+ry+1),fill=255)
    result=image.copy();result.putalpha(ImageChops.multiply(image.getchannel('A'),gate))
    return result


def prepare_painted(root,cell,foot,rows,ground_pose,bake_fire):
    pg.init();pg.display.set_mode((1,1));assets=root/'assets'
    atlas=pg.Surface((cell[0]*12,cell[1]*9),pg.SRCALPHA).convert_alpha()
    frames={};index=0
    # Actual painted blade points measured on the six new key drawings.
    swords=[((327,281),(205,354)),((378,110),(466,12)),((368,143),(367,7))]*2

    keys=list(cells(assets/'ares-repaint-keys-v2.png',3,6))
    # One physical bronze shield and ram design in every painted pose. The
    # fully painted hand/arm underneath still supplies the actual articulation.
    _,shield_map,_,_=register(keys[4],1.)
    canonical=transformed(metal_layer(keys[4],1.),shield_map)
    def store(key,source,high,blade):
        nonlocal index
        image,matrix,head,raw_feet=register(source,high)
        metal=canonical.transform(cell,Image.Transform.AFFINE,(1.,0.,35*(1-high),0.,1.,-190*(1-high)),Image.Resampling.BICUBIC)
        image.alpha_composite(metal)
        body=pg.image.frombytes(image.tobytes(),cell,'RGBA').convert_alpha()
        shield=pg.image.frombytes(metal.tobytes(),cell,'RGBA').convert_alpha()
        # Contact shadows are separate from physical alpha masks.
        soles=[sole(image,80,185),sole(image,320,425)]
        visual=pg.Surface(cell,pg.SRCALPHA)
        for x,_ in soles:
            pg.draw.ellipse(visual,(43,30,17,28),(round(x)-40,foot-1,80,8))
            pg.draw.ellipse(visual,(38,26,13,48),(round(x)-31,foot,62,6))
        visual.blit(body,(0,0))
        shield_rows,shield_bounds=rows(pg.mask.from_surface(shield,48))
        body_rows,body_bounds=rows(pg.mask.from_surface(body,96),True)
        area=[index%12*cell[0],index//12*cell[1],*cell]
        frame=dict(area=area,anchor=260,rows=shield_rows,bounds=shield_bounds,
                   body_rows=body_rows,body_bounds=body_bounds,ground_offset=0,
                   soles=soles,registration=matrix.tolist(),source_head=head,source_soles=raw_feet)
        for name,point in zip(('sword_hilt','sword_tip'),blade):
            frame[name]=np.rint(matrix.points([point],forward=True)[0]).astype(int).tolist()
        frames[key]=frame;atlas.blit(visual,area);index+=1

    for action,source in enumerate(keys):store(f'action-{action}',source,float(action>=3),swords[action])
    for kind in ('raise','invoke'):
        for guard in ('low','high'):
            base=3 if guard=='high' else 0;end=base+(1 if kind=='raise' else 2)
            for step,source in enumerate(cells(assets/f'ares-repaint-{kind}-{guard}-v2.png',4,8),1):
                t=step/9
                blade=[tuple(a*(1-t)+b*t for a,b in zip(start,finish)) for start,finish in zip(swords[base],swords[end])]
                store(f'{kind}-{guard}-{step}',source,float(guard=='high'),blade)
    for action in ('idle','shoot','invoke'):
        base={'idle':0,'shoot':1,'invoke':2}[action]
        frames[f'guard-{action}-0']=copy.deepcopy(frames[f'action-{base}'])
        for step,source in enumerate(cells(assets/f'ares-repaint-guard-{action}-v2.png',4,16),1):
            store(f'guard-{action}-{step}',source,step/17,swords[base])
        frames[f'guard-{action}-17']=copy.deepcopy(frames[f'action-{base+3}'])
    for step in range(8):frames[f'move-{step}']=copy.deepcopy(frames[f'guard-idle-{round(step/7*17)}'])
    # Approved defeat retained until a separate full-figure repaint is ready.
    for pose,source in enumerate(cells(assets/'ares-defeat-source-v1.png',3,6)):
        surface=pg.image.frombytes(source.tobytes(),source.size,'RGBA').convert_alpha()
        scaled=pg.transform.smoothscale(surface,(507,507))
        image,body,_,shift,contacts=ground_pose(scaled,(6,foot-round(472*.99)),'defeat',pose,frames)
        body_rows,body_bounds=rows(pg.mask.from_surface(body,96),True)
        area=[index%12*cell[0],index//12*cell[1],*cell]
        frames[f'defeat-{pose}']=dict(area=area,anchor=260,rows=[None]*cell[1],bounds=[0,0,0,0],
                                    body_rows=body_rows,body_bounds=body_bounds,ground_offset=shift,soles=contacts)
        atlas.blit(image,area);index+=1
    assert index==92
    pg.image.save(atlas,assets/'ares-shield-animated-v1.png')
    bake_fire(assets,frames)
    (assets/'ares-shield-geometry-v1.json').write_text(json.dumps(dict(cell=cell,foot=foot,frames=frames),separators=(',',':')),encoding='utf-8')
    pg.quit();print('Prepared 92 complete painted Ares poses; no articulated sprite parts.')
