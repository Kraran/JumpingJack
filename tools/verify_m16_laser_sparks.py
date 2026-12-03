"""Actual GPU laser impacts on a wall, floor, ledge and vulnerable hero."""
import sys,tempfile,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
ROOT=Path(__file__).resolve().parents[1]

def main():
    import pygame as pg
    from jumpingjack.main import Game,STEP
    out=ROOT/'output/m16/laser-sparks-v2';out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-m16-sparks-') as directory:
        p=Path(directory);g=Game(False,fullscreen=False,settings_path=p/'settings',saves_path=p/'saves',highscores_path=p/'scores')
        try:
            rows=[]
            for label,target in (('wall',(0,320)),('floor',(450,700)),('ledge',(180,623)),('hero',None)):
                g.new_game();g.start_level(16);g.state='play';g.enter_sobek();g.sound_on=False;g.invuln=0
                boss=g.sobek;boss.state='volley';boss.guard_timer=6
                boss.target=list(target) if target is not None else boss.aim_point(g.hero)
                g.draw(1,present=False);g.native_canvas.preload(list(g.native_canvas.primitives.values()));baseline=g.native_canvas.uploads
                captured=False
                for tick in range(360):
                    pg.event.pump();g.time+=STEP;g.update(STEP,0,False,False)
                    sparks=boss._laser_sparks
                    if label=='hero':ready=g.hero_death.active and any(abs(s[0]-g.hero_death.hero_x)<40 and s[3]>.08 for s in sparks)
                    else:ready=len(sparks)>=2 and max(s[3] for s in sparks)>.14
                    if ready:
                        g.draw(1,present=False);pg.image.save(g.capture(),out/f'{label}.png')
                        rows.append(dict(case=label,seconds=round(tick*STEP,3),sparks=len(sparks),deaths=g.deaths,
                                         points=[[round(s[0],2),round(s[1],2),s[2]] for s in sparks],
                                         new_texture_uploads=g.native_canvas.uploads-baseline));captured=True;break
                assert captured,label
            report=dict(renderer=g.presentation.renderer,gpu=g.native_canvas.gpu,cases=rows,
                        scope='Actual moving pulses and impact timing; no invincibility. Hero case includes actual laser death.')
            (out/'gpu-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
        finally:g.close()

if __name__=='__main__':main()
