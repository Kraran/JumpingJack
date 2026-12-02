"""Approved baked sword, shield and head animation; no image transforms in play."""
import json,math
from functools import lru_cache
from pathlib import Path
from sobek import FLOOR,LEDGES
ASSETS=Path(__file__).resolve().parent/'assets/ares-animation'
RAISE=.30
LOWER=.28
STEPS=36

@lru_cache(maxsize=1)
def base_geometry():
    sword=json.loads((ASSETS/'sword-geometry.json').read_text(encoding='utf-8'))
    guard=json.loads((ASSETS/'guard-geometry.json').read_text(encoding='utf-8'))
    return {**guard,'frames':{**sword['frames'],**guard['frames']}}

def changing_guard(boss):
    return boss.guard_next!=boss.guard and 0<boss.guard_warning<.3

def posture(boss):
    return 'shoot' if boss.state in ('aim','volley') else 'invoke' if boss.state=='summon' else 'idle'

def animation_frame_key(boss):
    if changing_guard(boss):
        step=min(36,max(0,round((.3-boss.guard_warning)/.3*36)))
        return f'guard-{posture(boss)}-{36-step if boss.guard=="high" else step}'
    if boss.guard=='high':return f'guard-{posture(boss)}-36'
    if boss.state=='summon':return 'guard-invoke-0'
    if boss.state=='aim':return f'morph-{round(min(1.,boss.timer/RAISE)*STEPS)}'
    if boss.state=='volley':return f'morph-{STEPS}'
    if boss.state=='recover' and boss.timer<LOWER and boss.invocation<=11.5:
        return f'morph-{STEPS-round(boss.timer/LOWER*STEPS)}'
    if boss.state in ('idle','recover'):return 'morph-0'
    action=1 if boss.state in ('aim','volley') else 2 if boss.state=='summon' else 0
    return f'action-{action}'

def sword_fire_frame(boss):
    if changing_guard(boss) or boss.state not in ('aim','volley'):return None
    if boss.guard=='high':
        if boss.state=='aim' and boss.timer<.6:return min(7,int(boss.timer/.6*8))
        return 8+int(boss.clock*20)%8
    if animation_frame_key(boss)!='morph-36':return None
    if boss.state=='aim' and boss.timer<.6:
        return min(7,int(max(0.,boss.timer-RAISE)/(.6-RAISE)*8))
    return 8+int(boss.clock*20)%8

from sobek_shield import frame_key

MAX_PITCH=8.
MAX_SPEED=18.

@lru_cache(maxsize=1)
def head_data():
    return json.loads((ASSETS/'head-geometry.json').read_text(encoding='utf-8'))

def head_target(boss,hero):
    if boss.state not in ('idle','aim','volley','recover','summon'):return 0.
    front=(hero.x-boss.x)*boss.facing
    weight=max(0.,min(1.,(front-20)/80))
    eye=hero.y-hero.body_height*.75
    upper=LEDGES[-1][1]-54*.75;lower=FLOOR-54*.75
    return MAX_PITCH*max(0.,min(1.,(eye-upper)/(lower-upper)))*weight

def head_index(boss,alpha=1.):
    previous=getattr(boss,'_head_previous',0.);current=getattr(boss,'_head_pitch',0.)
    pitch=previous+(current-previous)*max(0.,min(1.,alpha))
    return max(0,min(24,round(pitch/MAX_PITCH*24)))

@lru_cache(maxsize=512)
def posed_geometry(key,index):
    original=base_geometry()
    if key not in head_data()['groups'] or index==0:return original
    f=original['frames'][key];frame=dict(f);rows=list(f['body_rows'])
    x,y,w,h=head_data()['roi'];group=str(head_data()['groups'][key])
    for offset,patch in enumerate(head_data()['rows'][group][index]):
        spans=[]
        base=rows[y+offset] or []
        for i in range(0,len(base),2):
            a,b=base[i:i+2]
            if a<x:spans.append((a,min(b,x)))
            if b>x+w:spans.append((max(a,x+w),b))
        if patch:spans.extend(zip(patch[::2],patch[1::2]))
        merged=[]
        for a,b in sorted(spans):
            if merged and a<=merged[-1]:merged[-1]=max(merged[-1],b)
            else:merged.extend((a,b))
        rows[y+offset]=merged or None
    occupied=[(i,r) for i,r in enumerate(rows) if r]
    left=min(r[0] for _,r in occupied);right=max(r[-1] for _,r in occupied)
    top=occupied[0][0];bottom=occupied[-1][0]+1
    frame.update(body_rows=rows,body_bounds=[left,top,right-left,bottom-top])
    return {**original,'frames':{**original['frames'],key:frame}}
