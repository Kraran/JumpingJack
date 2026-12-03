"""Bake approved Arès poses and painted metal/body collision masks offline."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import math
import json
import copy
import sys
from pathlib import Path
import pygame as pg

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
CELL=(520,500)
FOOT=480
ACTION_SHIELDS=[(172,338,79,86),(150,338,79,86),(154,338,79,86),
                (177,178,78,85),(151,178,78,85),(156,178,78,85)]
MOTION_SHIELDS=[(176,y,76,83) for y in (337,305,274,239,206,176,154,129)]
ACTION_SWORDS=[((350,268),(238,330)),((384,109),(454,18)),((396,112),(396,6)),
               ((350,268),(238,330)),((384,109),(454,18)),((396,112),(396,6))]


def sole_contact(image,left,right):
    """Use a visible sole span, rather than a lone antialiased bottom pixel."""
    contact=None
    for y in range(400,CELL[1]):
        occupied=[x for x in range(left,right) if image.get_at((x,y)).a>=160]
        if len(occupied)>=20:contact=((occupied[0]+occupied[-1])//2,y+1)
    return contact


def ground_pose(scaled,dest,kind,pose,frames):
    probe=pg.Surface(CELL,pg.SRCALPHA);probe.blit(scaled,dest)
    if kind=='defeat':
        contact=sole_contact(probe,65,465)
        shift=frames['defeat-3']['ground_offset'] if pose>=4 else FOOT+1-contact[1] if contact else 0
        contacts=[]
    else:
        contacts=[sole_contact(probe,80,185),sole_contact(probe,320,425)]
        if any(contact is None for contact in contacts):raise ValueError(f'Missing sole: {kind}-{pose}')
        # The farther sole meets the top; the nearer one rests a few pixels
        # into the painted top face, preserving the original foot perspective.
        shift=FOOT+1-min(contact[1] for contact in contacts)
    image=pg.Surface(CELL,pg.SRCALPHA)
    for x,_ in contacts:
        # Alpha stays below the body-mask threshold: shadows never cause hits.
        pg.draw.ellipse(image,(43,30,17,28),(x-40,FOOT-1,80,8))
        pg.draw.ellipse(image,(38,26,13,48),(x-31,FOOT,62,6))
        pg.draw.ellipse(image,(32,22,11,72),(x-23,FOOT+1,46,3))
    adjusted=(dest[0],dest[1]+shift)
    body=pg.Surface(CELL,pg.SRCALPHA);body.blit(scaled,adjusted)
    image.blit(body,(0,0))
    return image,body,adjusted,shift,[[x,y+shift] for x,y in contacts]


def bake_sword_fire(assets,frames):
    from jumpingjack.fire_death import flame_patterns,flame_field
    patterns=flame_patterns()
    fire_cell=(128,160)
    atlas=pg.Surface((fire_cell[0]*8,fire_cell[1]*4),pg.SRCALPHA).convert_alpha()
    for guard,key in enumerate(('action-1','action-4')):
        hilt=frames[key]['sword_hilt'];tip=frames[key]['sword_tip']
        dx,dy=tip[0]-hilt[0],tip[1]-hilt[1];length2=dx*dx+dy*dy
        left=max(0,min(hilt[0],tip[0])-20);top=max(0,min(hilt[1],tip[1])-32)
        right=min(CELL[0],max(hilt[0],tip[0])+20);bottom=min(CELL[1],max(hilt[1],tip[1])+12)
        region=pg.Rect(left,top,right-left,bottom-top)
        assert region.w<=fire_cell[0] and region.h<=fire_cell[1]
        frames[key]['sword_fire_offset']=[left,top]
        for frame in range(16):
            reach=(frame+1)/8 if frame<8 else 1.
            density=[[0. for _ in range(48)] for _ in range(56)]
            for x in range(56):
                for y in range(48):
                    px=left+(x+.5)*region.w/56;py=top+(y+.5)*region.h/48
                    along=max(0.,min(reach,((px-hilt[0])*dx+(py-hilt[1])*dy)/length2))
                    distance=math.hypot(px-hilt[0]-along*dx,py-hilt[1]-along*dy)
                    density[x][y]=max(0.,1-distance/6)
            image=pg.transform.smoothscale(flame_field(density,patterns[frame%8]),region.size)
            end=(round(hilt[0]+dx*reach)-left,round(hilt[1]+dy*reach)-top)
            pg.draw.line(image,(255,221,111,170),(hilt[0]-left,hilt[1]-top),end,3)
            index=guard*16+frame
            atlas.blit(image,(index%8*fire_cell[0],index//8*fire_cell[1]))
    pg.image.save(atlas,assets/'ares-sword-fire-v1.png')


def rows(mask,full=False):
    result=[]
    for y in range(CELL[1]):
        runs=[];start=None
        for x in range(CELL[0]+1):
            on=x<CELL[0] and mask.get_at((x,y))
            if on and start is None:start=x
            elif not on and start is not None:runs.extend((start,x));start=None
        result.append((runs if full else [runs[0],runs[-1]]) if runs else None)
    boxes=mask.get_bounding_rects()
    return result,list(boxes[0].unionall(boxes[1:])) if boxes else [0,0,0,0]


def prepare():
    """Original six actions, eight shield poses and defeat, with sole fixes."""
    pg.init();pg.display.set_mode((1,1));assets=ROOT/'assets'
    atlas=pg.Surface((CELL[0]*5,CELL[1]*4),pg.SRCALPHA).convert_alpha();frames={}
    index=0
    for kind,filename,columns,count,scale in (
            ('action','ares-actions-source-v2.png',3,6,.99),
            ('move','ares-motion-source-v2.png',4,8,.94),
            ('defeat','ares-defeat-source-v1.png',3,6,.99)):
        sheet=pg.image.load(str(assets/filename)).convert_alpha()
        width,height=sheet.get_size();nrows=math.ceil(count/columns)
        for pose in range(count):
            left,right=round(pose%columns*width/columns),round((pose%columns+1)*width/columns)
            top,bottom=round(pose//columns*height/nrows),round((pose//columns+1)*height/nrows)
            source=pg.transform.smoothscale(sheet.subsurface((left,top,right-left,bottom-top)),(512,512))
            alpha=pg.mask.from_surface(source,12).to_surface(setcolor=(255,255,255,255),unsetcolor=(255,255,255,0))
            source.blit(alpha,(0,0),special_flags=pg.BLEND_RGBA_MULT)
            baseline=source.subsurface((65,400,400,112)).get_bounding_rect(min_alpha=96).bottom+400
            if kind=='defeat':baseline=472
            size=round(512*scale);dest=((CELL[0]-size)//2,FOOT-round(baseline*scale))
            scaled=pg.transform.smoothscale(source,(size,size))
            image,body,dest,ground_offset,soles=ground_pose(scaled,dest,kind,pose,frames)
            shield=pg.Surface(CELL,pg.SRCALPHA)
            if kind!='defeat':
                cx,cy,rx,ry=(ACTION_SHIELDS if kind=='action' else MOTION_SHIELDS)[pose]
                gate=pg.Surface((512,512),pg.SRCALPHA)
                polygon=[(round(cx+rx*math.cos(a*math.tau/48)),round(cy+ry*math.sin(a*math.tau/48))) for a in range(48)]
                pg.draw.polygon(gate,(255,255,255,255),polygon)
                metal=source.copy();metal.blit(gate,(0,0),special_flags=pg.BLEND_RGBA_MULT)
                shield.blit(pg.transform.smoothscale(metal,(size,size)),dest)
            shield_rows,shield_bounds=rows(pg.mask.from_surface(shield,48))
            opaque=pg.mask.from_surface(body,96);silhouette=pg.Mask(CELL)
            for component in opaque.connected_components(16):silhouette.draw(component,(0,0))
            body_rows,body_bounds=rows(silhouette,True)
            area=[index%5*CELL[0],index//5*CELL[1],*CELL]
            anchor=(260,240,240,260,240,240)[pose] if kind=='action' else 260
            frames[f'{kind}-{pose}']=dict(area=area,anchor=dest[0]+round(anchor*scale),
                    rows=shield_rows,bounds=shield_bounds,body_rows=body_rows,body_bounds=body_bounds,
                    ground_offset=ground_offset,soles=soles)
            if kind in ('action','move'):
                hilt,tip=ACTION_SWORDS[pose] if kind=='action' else ((375,270),(253,348))
                for name,point in (('sword_hilt',hilt),('sword_tip',tip)):
                    frames[f'{kind}-{pose}'][name]=[dest[0]+round(point[0]*scale),dest[1]+round(point[1]*scale)]
            atlas.blit(image,area);index+=1
    movement=[copy.deepcopy(frames[f'move-{i}']) for i in range(6)]
    for i,frame in enumerate([frames['action-0'],*movement,frames['action-3']]):
        frames[f'move-{i}']=copy.deepcopy(frame)
    pg.image.save(atlas,assets/'ares-shield-animated-v1.png')
    bake_sword_fire(assets,frames)
    (assets/'ares-shield-geometry-v1.json').write_text(json.dumps(dict(cell=CELL,foot=FOOT,frames=frames),separators=(',',':')),encoding='utf-8')
    pg.quit();print('Restored original Ares: 20 painted cells and calibrated soles.')


if __name__=='__main__':prepare()
