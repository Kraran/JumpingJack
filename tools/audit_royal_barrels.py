"""Audit all new props against actual geometry and Hero physics, without combat."""
import json
from pathlib import Path
import sys
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Hero,STEP,level
from jumpingjack.campaign import CONFIGS
from jumpingjack.royal_barrel import create_obstacles


def audit_routes(level_ids=range(9,13),tower_id=12,stem='royal-barrels'):
    from tools import audit_balance,verify_tower
    tower_module=CONFIGS[tower_id] if tower_id is not None else None
    original_level=audit_balance.level;original_build=tower_module.build if tower_module is not None else None
    def with_barrels(level_id):
        platforms,gems=original_level(level_id)
        props=create_obstacles(level_id,CONFIGS[level_id])
        # The generic auditor uses 'ground' to enumerate floor segments; props
        # remain exact physical solids but must not masquerade as pit banks.
        for prop in props:prop.ground=False
        return platforms+props,gems
    def tower_build(platform_type,exit_margin=96):
        platforms,gems=original_build(platform_type,exit_margin)
        return platforms+create_obstacles(tower_id,tower_module),gems
    with patch.object(audit_balance,'level',with_barrels):
        levels=[audit_balance.audit_level(i) for i in level_ids]
        for report in levels:
            assert all(g['valid'] for g in report['gaps']),report
            assert all(p['supported'] for p in report['respawns']),report
            assert report['medallion_vertical_jump'],report
    tower=None
    if tower_module is not None:
        with patch.object(verify_tower,'tower',tower_module),patch.object(tower_module,'build',tower_build):
            tower=verify_tower.verify(inspect_spikes=True)
            assert not tower['unsafe_spike_rows'],tower
    report={'levels':levels,'tower':tower,'scope':'Full geometry with all intact props; no enemies or invincibility used; not a combat audit'}
    path=Path(__file__).resolve().parents[1]/f'output/{stem}-routes.json'
    path.write_text(json.dumps(report,indent=2),encoding='utf8')
    print({'pits':sum(len(r['gaps']) for r in levels),'medallions':len(levels),'tower_steps':tower['platforms_reached'] if tower else 0})


def audit(level_ids=range(9,13)):
    results=[]
    for level_id in level_ids:
        config=CONFIGS[level_id];platforms,_=level(level_id)
        barrels=create_obstacles(level_id,config)
        for barrel in barrels:
            support=[p for p in platforms if not p.spiked and abs(p.y-barrel.floor)<.01 and p.x<=barrel.x and p.x+p.w>=barrel.x+barrel.w]
            head=pg.Rect(round(barrel.center-15),round(barrel.y-54),30,54)
            headroom=not any(head.colliderect(p.rect) for p in platforms)
            checkpoint_clear=all(abs(barrel.floor-y)>70 or abs(barrel.center-x)>150 for x,y in config.CHECKPOINTS)
            start_clear=abs(barrel.floor-config.START[1])>70 or abs(barrel.center-config.START[0])>200
            medal_clear=abs(barrel.floor-config.MEDALLION[1])>80 or abs(barrel.center-config.MEDALLION[0])>100
            top=Hero(barrel.center,barrel.y);top.grounded=True
            top.update(STEP,0,False,False,platforms+barrels)
            stable_top=top.grounded and abs(top.y-barrel.y)<.01
            # Vertical takeoff and controlled air movement over the intact obstacle.
            crossings=[]
            for direction in (-1,1):
                hero=Hero(barrel.center-direction*43,barrel.floor);hero.grounded=True
                passed=False
                for tick in range(180):
                    target=barrel.center+direction*43
                    distance=(target-hero.x)*direction
                    axis=direction if distance>20 else 0
                    hero.update(STEP,axis,False,tick==0,platforms+barrels)
                    if hero.grounded and tick>15 and (hero.x-barrel.center)*direction>=34:
                        passed=True;break
                    if hero.y>barrel.floor+100:break
                crossings.append(passed)
            result=dict(level=level_id,index=barrel.index,x=barrel.center,y=barrel.floor,
                        supported=bool(support),headroom=headroom,checkpoint_clear=checkpoint_clear,
                        start_clear=start_clear,medallion_clear=medal_clear,stable_top=stable_top,
                        jump_left=crossings[0],jump_right=crossings[1])
            results.append(result)
    return results


if __name__=='__main__':
    city='--city' in sys.argv;hollywood='--hollywood' in sys.argv
    ids=range(17,21) if hollywood else range(13,17) if city else range(9,13)
    stem='hollywood-bin' if hollywood else 'city-press' if city else 'royal-barrels'
    results=audit(ids);path=Path(__file__).resolve().parents[1]/f'output/{stem}-geometry.json'
    path.write_text(json.dumps(results,indent=2),encoding='utf8')
    keys=('supported','headroom','checkpoint_clear','start_clear','medallion_clear','stable_top','jump_left','jump_right')
    failed=[r for r in results if not all(r[k] for k in keys)]
    print(json.dumps({'count':len(results),'failed':failed},indent=2))
    if failed:sys.exit(1)
    if '--routes' in sys.argv:audit_routes(ids,None if hollywood else 16 if city else 12,stem)
