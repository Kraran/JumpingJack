"""Exercise the attract pilot on all levels with normal physics and sample runs."""
import json
from pathlib import Path
import sys
import argparse
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.attract import SEQUENCES


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true');parser.add_argument('--bosses-only',action='store_true');parser.add_argument('--output',type=Path,default=ROOT/'output/attract-25');args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    temporary=tempfile.TemporaryDirectory(dir=ROOT/'output',prefix='attract-preview-');path=Path(temporary.name)
    game=Game(not args.gpu,fullscreen=False,settings_path=path/'settings.json',saves_path=path/'saves',highscores_path=path/'scores.json')
    try:
        choices=[s for s in SEQUENCES if not args.bosses_only or s[0]=='boss']
        game.set_language('fr');game.attract.start();board=pg.Surface((2400,270*((len(choices)+4)//5)));reports=[]
        for index,selection in enumerate(choices):
            mode=game.attract;mode.show_selection(selection);scene=mode.scene;level=selection[1]
            sounds=[];scene.sound=lambda name,x=None:sounds.append(name)
            initial=(scene.hero.x,scene.hero.y);max_x=initial[0];min_y=initial[1];trace=[];deaths=0;previous_deaths=0;initial_hp=scene.sobek.hp if scene.sobek else None;boss_hp=initial_hp
            for frame in range(719):
                mode.update(1/60);max_x=max(max_x,scene.hero.x);min_y=min(min_y,scene.hero.y)
                if mode.selection!=selection:break
                if scene.sobek is not None:boss_hp=scene.sobek.hp
                deaths+=max(0,scene.deaths-previous_deaths);previous_deaths=scene.deaths
                if frame%60==0:trace.append([round(scene.hero.x),round(scene.hero.y),scene.hero.grounded,round(scene.hero.vx),mode.pilot.goal])
                if frame==359:
                    scene.draw(1,present=False)
                    capture=scene.capture();pg.image.save(capture,args.output/f'{selection[0]}-{level:02}.png')
                    board.blit(pg.transform.smoothscale(capture,(480,270)),(index%5*480,index//5*270))
            from jumpingjack.campaign import TOWERS
            reports.append(dict(kind=selection[0],level=level,progress=round(initial[1]-min_y if level in TOWERS and selection[0]=='level' else max_x-initial[0]),
                                deaths=deaths,score=scene.score,jumps=mode.pilot.jumps,shots=sounds.count('solar'),initial_boss_hp=initial_hp,boss_hp=boss_hp,trace=trace))
        pg.image.save(board,args.output/'attract-25.png')
        (args.output/'validation.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
        scene.draw(1,present=False);before=scene.native_canvas.uploads
        for _ in range(3):scene.draw(1,present=False)
        assert scene.native_canvas.uploads==before
        result=dict(gpu=scene.native_canvas.gpu,repeated_uploads=scene.native_canvas.uploads-before,
                              levels=[{k:v for k,v in row.items() if k!='trace'} for row in reports])
        (args.output/'summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result),flush=True)
    finally:game.close();temporary.cleanup()
