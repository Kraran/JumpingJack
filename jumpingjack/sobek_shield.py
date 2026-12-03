"""Physical shield geometry baked from the same painted frames as rendering."""
import json
import math
import pygame as pg
from functools import lru_cache
from pathlib import Path
from jumpingjack.gpu_render import SCALE


def frame_key(boss):
    custom=getattr(boss,'animation_frame_key',None)
    if custom is not None:return custom()
    if boss.guard_next!=boss.guard and 0<boss.guard_warning<.3:
        frame=min(7,round((.3-boss.guard_warning)/.3*7))
        if boss.guard=='high':frame=7-frame
        return f'move-{frame}'
    action=1 if boss.state in ('aim','volley') else 2 if boss.state=='summon' else 0
    return f'action-{action+(3 if boss.guard=="high" else 0)}'


@lru_cache(maxsize=2)
def geometry(filename='sobek-shield-geometry-v3.json'):
    return json.loads((Path(__file__).resolve().parents[1]/'assets'/filename).read_text(encoding='utf-8'))


class ShieldSurface:
    row_key='rows'
    bounds_key='bounds'

    def __init__(self,boss):
        from jumpingjack.sobek import BOSS_FOOT
        data=boss.geometry();self.frame=data['frames'][frame_key(boss)]
        self.origin_x=round(boss.x*SCALE)-self.frame['anchor']
        self.origin_y=round(BOSS_FOOT*SCALE)-data['foot']
        x,y,w,h=self.frame[self.bounds_key]
        self.x=(self.origin_x+x)/SCALE;self.y=(self.origin_y+y)/SCALE
        self.w=w/SCALE;self.h=h/SCALE

    def height_at(self,x):return self.y

    def ray_distance(self,start,bottom,facing,maximum):
        """Sweep the full 24-unit beam against the selected opaque pixels."""
        rows=self.frame[self.row_key];start_px=start*SCALE;result=maximum
        top=max(0,math.floor((bottom-24)*SCALE-self.origin_y))
        end=min(len(rows),math.ceil(bottom*SCALE-self.origin_y))
        if end<=top:return maximum
        for row in rows[top:end]:
            if row is None:continue
            for index in range(0,len(row),2):
                left,right=(self.origin_x+row[index],self.origin_x+row[index+1])
                if facing>0 and right>start_px:result=min(result,max(0.,(left-start_px)/SCALE))
                elif facing<0 and left<start_px:result=min(result,max(0.,(start_px-right)/SCALE))
        return result


class BodySurface(ShieldSurface):
    """Opaque painted silhouette, retaining gaps between legs, arms and tail."""
    row_key='body_rows'
    bounds_key='body_bounds'

    @property
    def rect(self):return pg.Rect(math.floor(self.x),math.floor(self.y),math.ceil(self.w),math.ceil(self.h))

    def hits(self,hero):
        rows=self.frame[self.row_key]
        dx,dy=hero.x-hero.px,hero.y-hero.py
        height=max(hero.body_height,round(54-22*getattr(hero,'previous_crouch',0)))
        samples=max(1,math.ceil(max(abs(dx),abs(dy))*SCALE/3))
        bx,by,bw,bh=self.frame[self.bounds_key]
        for step in range(samples+1):
            t=step/samples;x=hero.px+dx*t;y=hero.py+dy*t
            left=math.floor((x-15)*SCALE-self.origin_x)
            right=math.ceil((x+15)*SCALE-self.origin_x)
            top=math.floor((y-height)*SCALE-self.origin_y)
            bottom=math.ceil(y*SCALE-self.origin_y)
            if right<=bx or left>=bx+bw or bottom<=by or top>=by+bh:continue
            for row in rows[max(0,top):min(len(rows),bottom)]:
                if row is None:continue
                if any(left<row[i+1] and right>row[i] for i in range(0,len(row),2)):return True
        return False
