"""Sweep real level 02 sand contacts with jumps and glides in both directions."""
import json
import os
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from jumpingjack.main import Hero,STEP,level
from jumpingjack.terrain import DuneGround,sand_height
from jumpingjack.desert_level import RIVER,LENGTH


def audit():
    platforms,_=level(2);failures=[];runs=0;steps=0;airborne_steps=0
    for start in range(25,LENGTH,25):
        if RIVER[0]-20<start<RIVER[1]+20:continue
        if any(p.kind=='rock' and p.x-15<start<p.x+p.w+15 for p in platforms):continue
        for direction in (-1,1):
            for glide in (False,True):
                runs+=1;hero=Hero(start,sand_height(start));hero.grounded=True;hero.vx=direction*340
                for tick in range(260):
                    hero.update(STEP,direction,glide,tick==0,platforms);steps+=1
                    airborne_steps+=not hero.grounded
                    ground=next((p for p in platforms if isinstance(p,DuneGround) and p.x+16<hero.x<p.x+p.w-16),None)
                    if ground and hero.y>ground.height_at(hero.x)+3:
                        failures.append(dict(start=start,direction=direction,glide=glide,tick=tick,
                                             x=hero.x,y=hero.y,surface=ground.height_at(hero.x)))
                        break
    report=dict(runs=runs,physics_steps=steps,airborne_steps=airborne_steps,failures=failures,
                scope='Actual level geometry, jump/glide launches every 25 units on dry sand, both directions; excludes enemy combat.')
    (ROOT/'output/desert-ground-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(dict(runs=runs,physics_steps=steps,airborne_steps=airborne_steps,failures=len(failures)),flush=True)
    if failures:print(failures[:8],flush=True)
    assert not failures,failures[:8]
    assert airborne_steps>runs*5,'Jump/glide audit must exercise actual airborne trajectories'


if __name__=='__main__':audit()
