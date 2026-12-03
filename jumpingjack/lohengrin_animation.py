"""Baked head tiles and matching physical silhouette; Ares tracking rules."""
import json
from functools import lru_cache
from pathlib import Path
from jumpingjack.ares_animation import head_target as head_target,head_index as head_index,MAX_SPEED as MAX_SPEED

@lru_cache(maxsize=1)
def head_data():
    return json.loads((Path(__file__).resolve().parents[1]/'assets/lohengrin/head-geometry.json').read_text(encoding='utf-8'))

@lru_cache(maxsize=1024)
def posed_geometry(key,index):
    from jumpingjack.lohengrin import geometry
    original=geometry()
    if index==0 or key not in head_data()['frames']:return original
    frame=dict(original['frames'][key]);rows=list(frame['body_rows'])
    x,y,w,h=head_data()['roi']
    for offset,patch in enumerate(head_data()['rows'][key][index]):
        spans=[];base=rows[y+offset] or []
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
