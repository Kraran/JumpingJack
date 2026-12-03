"""Controlled full-game views of level 10's rocky lower planes."""
import json
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT
from jumpingjack.campaign import CONFIGS


def preview():
    output=ROOT/'output/castle-approach';output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-castle-approach-') as directory:
        private=Path(directory)
        g=Game(False,fullscreen=False,settings_path=private/'settings.json',
               saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            g.start_level(10);g.state='play';g.sound_on=False;g.invuln=0
            scenes=[]
            for camera,name,x in ((256,'approach',900),(1100,'first-pit',2100),
                                   (4500,'middle-terrace',5700),(7900,'mossy-rock',8300),(8500,'upper-terrace',9500),
                                   (12300,'last-pit',13000),(13120,'castle-door',14000)):
                floor=CONFIGS[10].floor_height(x)
                g.hero=Hero(x,floor);g.hero.grounded=True;g.cam=g.prev_cam=camera
                g.cam_y=g.prev_cam_y=floor-620
                g.previous_elapsed=g.elapsed=.8;g.draw(1,present=False)
                g.native_canvas.preload(list(g.native_canvas.primitives.values()));baseline=g.native_canvas.uploads
                for frame in range(60):
                    pg.event.pump();g.previous_elapsed=g.elapsed=.8+frame/60
                    g.cam=g.prev_cam=camera+frame/6
                    g.draw(1,present=False)
                    if frame==0:pg.image.save(g.capture(),output/f'{name}.png')
                scenes.append(dict(scene=name,new_texture_uploads=g.native_canvas.uploads-baseline))
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=60*len(scenes),scenes=scenes,
                        scope='Controlled rendering and camera motion, not a combat replay.')
            (ROOT/'output/castle-approach-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and not any(r['new_texture_uploads'] for r in scenes),report
        finally:g.close()


if __name__=='__main__':preview()
