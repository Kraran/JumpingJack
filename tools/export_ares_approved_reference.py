"""Freeze pose/render evidence from the approved isolated worktree."""
import argparse,os,sys,json,hashlib
from pathlib import Path
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
ROOT=Path(__file__).resolve().parents[1]
GAP_ROI=(174,264,54,20)

def reference_geometry(frame,ignore_gap=False):
    if ignore_gap:
        frame=json.loads(json.dumps(frame));rx,ry,rw,rh=GAP_ROI
        for y in range(ry,ry+rh):
            spans=[];row=frame['body_rows'][y] or []
            for a,b in zip(row[::2],row[1::2]):
                if a<rx:spans.extend((a,min(b,rx)))
                if b>rx+rw:spans.extend((max(a,rx+rw),b))
            frame['body_rows'][y]=spans or None
    return hashlib.sha256(json.dumps(frame,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def reference_pixels(surface,ignore_gap=False):
    import pygame as pg
    if ignore_gap:
        surface=surface.copy();surface.fill((0,0,0,0),GAP_ROI)
    return hashlib.sha256(pg.image.tobytes(surface,'RGBA')).hexdigest()

def scenarios():
    for head in (0.,4.,8.):
        for state in ('idle','aim','summon'):
            for guard,next_guard in (('low','high'),('high','low')):
                for step in range(1,36):
                    yield dict(state=state,guard=guard,guard_next=next_guard,guard_warning=.3-step/36*.3,timer=.8,_head_pitch=head,_head_previous=head)
        for state in ('aim','recover'):
            for step in range(37):
                yield dict(state=state,timer=(.3 if state=='aim' else .28)*step/36,invocation=8.,_head_pitch=head,_head_previous=head)
        for guard in ('low','high'):
            for state in ('intro','idle','aim','volley','summon','phase','recover','defeat','done'):
                yield dict(state=state,guard=guard,guard_next=guard,timer=.8,hp=0 if state in ('defeat','done') else 12,_head_pitch=head,_head_previous=head)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('source_worktree',type=Path);args=parser.parse_args()
    source=args.source_worktree.resolve();sys.path.insert(0,str(source))
    import pygame as pg
    from ares_head_trial import HeadAres,HeadArt
    from ares_guard_morph_trial import guard_fire_frame
    from jumpingjack.sobek_shield import frame_key
    pg.init();pg.display.set_mode((1,1));art=HeadArt(source/'assets')
    surface=pg.Surface((520,500),pg.SRCALPHA)
    class Native:
        def blit(self,image,dest,area=None):return surface.blit(image,pg.Rect(dest).move(-1090,-345),area)
    class Canvas:native=Native()
    records=[]
    for setup in scenarios():
        boss=HeadAres();vars(boss).update(setup);surface.fill((0,0,0,0));art.draw(Canvas(),boss,1)
        key=frame_key(boss);frame=boss.geometry()['frames'][key]
        record=dict(setup=setup,key=key,fire=guard_fire_frame(boss),
            pixels=reference_pixels(surface),geometry=reference_geometry(frame))
        if key.startswith('guard-'):
            record.update(pixels_without_gap=reference_pixels(surface,True),geometry_without_gap=reference_geometry(frame,True))
        records.append(record)
    target=ROOT/'assets/ares-animation/approved-reference.json'
    target.write_text(json.dumps(dict(source_commit='e60d812',save_document=HeadAres().document(),poses=records),separators=(',',':')),encoding='utf-8')
    print(f'Exported {len(records)} approved poses');pg.quit()

if __name__=='__main__':main()
