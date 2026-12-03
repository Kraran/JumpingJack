"""Isolated level-09 footing, pit and parallax inspection on the real renderer."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP


def preview(native=False,label="after"):
    output=ROOT/'output/level09-ground';output.mkdir(exist_ok=True)
    observations=[]
    with tempfile.TemporaryDirectory(prefix='jumpingjack-alpine-ground-') as directory:
        temporary=Path(directory)
        game=Game(not native,fullscreen=False,settings_path=temporary/'settings.json',
                  saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            for camera,name in ((256,'forest'),(1300,'first-pit'),(3300,'bridge-left'),
                                (5200,'bridge-right'),(7009.72,'beech'),(10720,'last-cliff')):
                game.new_game();game.start_level(9);game.state='play';game.sound_on=False
                floor=next(p for p in game.platforms if p.ground and p.x+p.w>camera+180 and p.x<camera+1100)
                x=max(floor.x+80,min(camera+512,floor.x+floor.w-100))
                game.hero=Hero(x,620);game.hero.grounded=True;game.invuln=100
                game.cam=game.prev_cam=camera
                game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                uploads=game.native_canvas.uploads
                for frame in range(1 if label=="before" else 90):
                    for event in pg.event.get():
                        if event.type==pg.QUIT or event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE:raise KeyboardInterrupt()
                    for _ in range(2):game.time+=STEP;game.update(STEP,0,False,False)
                    game.cam=game.prev_cam=camera+frame*.25
                    protection=game.invuln;game.invuln=0
                    try:game.draw(.5,present=native)
                    finally:game.invuln=protection
                    if frame==0:pg.image.save(game.capture(),output/f'{label}-{name}.png')
                row=dict(scene=name,deaths=game.deaths,new_texture_uploads=game.native_canvas.uploads-uploads)
                observations.append(row);print(row,flush=True)
            # The visible foundation must move by exactly the foreground camera delta.
            floor=game.platforms[0];images=[]
            for camera in (100,110):
                game.native_canvas.begin();game.bavaria_art.platform(game.canvas,floor,camera,9)
                images.append(game.capture())
            anchored=pg.image.tobytes(images[0].subsurface((15,930,1800,150)),'RGB')==pg.image.tobytes(images[1].subsurface((0,930,1800,150)),'RGB')
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,frames=6 if label=="before" else 540,
                        floor_phase_anchored=anchored,scenes=observations,
                        scope='Controlled scenery inspection with real physics and enemy protection; unchanged geometry.')
            (ROOT/'output/level09-ground-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            assert anchored and all(not r['deaths'] and not r['new_texture_uploads'] for r in observations),report
            if native:assert game.native_canvas.gpu
        finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true')
    parser.add_argument("--label",choices=("before","after"),default="after")
    args=parser.parse_args();preview(args.native_check,args.label)
