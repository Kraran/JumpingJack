"""Campaign geometry, recovery and resource audit using the real jump physics.

This checks traversal opportunities, not human win rates or enemy avoidance.
"""
import json
import math
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from jumpingjack.main import Hero,Platform,STEP,level,WORLD
from jumpingjack.campaign import CONFIGS,TOWERS,PLAYABLE_LEVELS
from jumpingjack.beetle import SPAWNS as BEETLES
from jumpingjack.vulture import SPAWNS as VULTURES
from jumpingjack.crocodile import create_crocodiles
from jumpingjack.obelisk import CHECKPOINT_X
from jumpingjack.medallion import POSITION,touches


def surface(p,x):return p.height_at(x) if hasattr(p,'height_at') else p.y


def jump_windows(platforms,source,target,level_id,*,pit_limit=None):
    """Try running jumps from sampled supported positions before an obstacle."""
    if (target.y>=source.y and source.x+source.w>target.x+32
            and source.x+source.w+32<target.x+target.w):
        x=source.x+source.w-60
        hero=Hero(x,surface(source,x));hero.grounded=True
        for tick in range(210):
            hero.update(STEP,1,False,False,platforms)
            if hero.spike_hit:break
            if tick>1 and hero.x>source.x+source.w+16 and hero.grounded:
                if abs(hero.y-surface(target,hero.x))<2:return dict(valid=1,window=source.w-48,takeoff=None,walk_off=True)
                break
    samples=[]
    edge=min(source.x+source.w-22,target.x-22)
    left=max(source.x+24,edge-280)
    solids=[p for p in platforms if p.x<target.x+target.w and p.x+p.w>left-100]
    for x in range(math.ceil(left),math.floor(edge)+1,16):
        runup=max(source.x+18,x-55)
        hero=Hero(runup,surface(source,runup));hero.grounded=True
        for _ in range(60):
            if hero.x>=x:break
            hero.update(STEP,1,False,False,solids)
            if not hero.grounded:break
        if not hero.grounded:continue
        for tick in range(210):
            hero.update(STEP,1,False,tick==0,solids)
            if hero.spike_hit:break
            if hero.y>((642 if level_id==2 else 622) if pit_limit is None else pit_limit) and not hero.grounded:break
            if tick>1 and hero.grounded:
                if hero.x>target.x+16 and abs(hero.y-surface(target,hero.x))<2:samples.append(x)
                break
    return dict(valid=len(samples),window=round(max(samples)-min(samples)) if samples else 0,
                takeoff=samples[len(samples)//2] if samples else None)


def crossing(platforms,source,target,level_id):
    direct=jump_windows(platforms,source,target,level_id)
    if direct['valid']:return dict(route=[(source.x,source.y),(target.x,target.y)],**direct)
    # Blades are on the underside: landing on their top is a legal route.
    # Some pits require climbing two ledges before the final launch platform.
    nodes=[source]+[p for p in platforms if p is not source and p is not target and not p.ground
                   and source.x+source.w-1000<=p.x<=target.x+120]+[target]
    queue=[(0,[])];seen={0}
    while queue:
        index,path=queue.pop(0);start=nodes[index]
        for following,end in enumerate(nodes):
            if following in seen or end.x+end.w<start.x+40 or end.x>start.x+start.w+380:continue
            if end.y<start.y-202:continue
            jump=jump_windows(platforms,start,end,level_id)
            if not jump['valid']:continue
            chain=path+[(start.x,start.y)]
            if end is target:return dict(route=chain+[(end.x,end.y)],**jump)
            seen.add(following);queue.append((following,chain))
    return dict(route=[],**direct)


def audit_balconies(stages):
    """Reach every horizontal balcony from the verified ground route, both ways."""
    results=[]
    for stage in stages:
        platforms,_=level(stage)
        reached={i for i,p in enumerate(platforms) if p.ground and not p.kind.endswith(('ceiling','wall'))}
        pending={i for i,p in enumerate(platforms) if not p.ground}
        origin=max(p.x+p.w for p in platforms)+1000
        mirrored=[Platform(origin-p.x-p.w,p.y,p.w,p.h,p.ground,spiked=p.spiked,kind=p.kind) for p in platforms]
        paths={};attempted=set()
        while pending:
            progress=False
            for target in sorted(pending):
                end=platforms[target]
                for source in sorted(reached):
                    start=platforms[source]
                    if (source,target) in attempted:continue
                    attempted.add((source,target))
                    if end.y<start.y-202 or end.y>start.y+350:continue
                    if end.x>start.x+start.w+380 or start.x>end.x+end.w+380:continue
                    for reverse in (False,True):
                        objects=mirrored if reverse else platforms
                        jump=jump_windows(objects,objects[source],objects[target],stage)
                        if jump['valid']:
                            reached.add(target);paths[target]=dict(source=source,reverse=reverse)
                            progress=True;break
                    if target in reached:break
            pending-=reached
            assert progress,dict(level=stage,unreachable=[(i,platforms[i].x,platforms[i].y) for i in pending])
        results.append(dict(level=stage,balconies=len(paths),paths=paths))
    return results

def audit_level(level_id):
    platforms,gems=level(level_id)
    config=CONFIGS.get(level_id)
    length=getattr(config,'LENGTH',WORLD)
    checkpoints=(getattr(config,'CHECKPOINTS',None) or (CHECKPOINT_X,))
    checkpoints=[(x,surface(next(p for p in platforms if p.ground and p.x<=x<p.x+p.w),x)) if not isinstance(x,tuple) else x for x in checkpoints]
    enemies=dict(beetles=len(getattr(config,'BEETLES',BEETLES)),vultures=len(getattr(config,'VULTURES',VULTURES)),
                 crocodiles=len(getattr(config,'CROCODILES',create_crocodiles())),
                 scorpions=len(getattr(config,'SCORPIONS',())),gyrospheres=len(getattr(config,'GYROSPHERES',())),
                 hoplites=len(getattr(config,'HOPLITES',())))
    start=getattr(config,'START',(160.,620.))
    if level_id==2:
        from jumpingjack.terrain import sand_height
        start=(160.,sand_height(160))
    respawns=[]
    for x,y in [start]+[(x-60,y) for x,y in checkpoints]:
        supports=[p for p in platforms if p.x+15<=x<=p.x+p.w-15 and abs(surface(p,x)-y)<2]
        respawns.append(dict(x=x,y=y,supported=bool(supports),edge_margin=round(max((min(x-p.x,p.x+p.w-x) for p in supports),default=0))))
    anchor=getattr(config,'MEDALLION',POSITION)
    medal=False
    for p in platforms:
        if not p.spiked and p.x+16<=anchor[0]<=p.x+p.w-16 and 0<surface(p,anchor[0])-anchor[1]<300:
            hero=Hero(anchor[0],surface(p,anchor[0]));hero.grounded=True
            for tick in range(150):
                hero.update(STEP,0,False,tick==0,platforms)
                if hero.spike_hit:break
                if touches(hero,tick*STEP,anchor):medal=True;break
            if medal:break
    gaps=[]
    if level_id not in TOWERS:
        floors=sorted([p for p in platforms if p.ground and p.y>=200],key=lambda p:p.x)
        if level_id==2:
            # The Nile is crossed on five authored bridge spans.
            floors=sorted(floors+[p for p in platforms if p.kind=='bridge'],key=lambda p:p.x)
        for source,target in zip(floors,floors[1:]):
            width=target.x-(source.x+source.w)
            if width<=0:continue
            direct=crossing(platforms,source,target,level_id)
            gaps.append(dict(left=source.x+source.w,right=target.x,width=width,**direct))
    return dict(level=level_id,length=length,collectibles=len(gems),max_ray_budget=(60+len(gems)*10)//30,
                enemies=enemies,total_enemies=sum(enemies.values()),spiked_platforms=sum(p.spiked for p in platforms),
                respawns=respawns,medallion_vertical_jump=medal,gaps=gaps)


if __name__=='__main__':
    report=[audit_level(i) for i in PLAYABLE_LEVELS]
    destination=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'output/balance-after.json'
    destination.write_text(json.dumps(report,indent=2),encoding='utf-8')
    for row in report:
        print(row['level'],dict(enemies=row['enemies'],spikes=row['spiked_platforms'],gems=row['collectibles'],
                               unsupported=[r for r in row['respawns'] if not r['supported']],
                               gaps_without_verified_route=[g for g in row['gaps'] if not g['valid']],medal=row['medallion_vertical_jump']))
