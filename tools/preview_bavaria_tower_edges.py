"""Controlled full-game views of level 12's two side walls."""
import json
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT
from jumpingjack.campaign import TOWERS


def preview(before=False):
    output=ROOT/'output/bavaria-tower-edges';output.mkdir(exist_ok=True)
    output=output/('before' if before else 'after');output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-castle-tower-edges-') as directory:
        private=Path(directory)
        g=Game(False,fullscreen=False,settings_path=private/'settings.json',
               saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            g.start_level(12);g.state='play';g.sound_on=False;g.invuln=0
            route=TOWERS[12].route_platforms(g.platforms);scenes=[]
            frames=1 if before else 60
            for camera,name in ((13680,'base'),(11000,'lower'),(8000,'middle'),
                                (5000,'upper'),(2000,'high-gallery'),(0,'summit')):
                p=min(route,key=lambda p:abs(p.y-camera-430))
                if name=='summit':p=next(p for p in route if p.kind=='bavarian_roof')
                g.hero=Hero(p.x+p.w/2,p.y);g.hero.grounded=True
                g.cam_y=g.prev_cam_y=camera
                g.draw(1,present=False)
                g.native_canvas.preload(list(g.native_canvas.primitives.values()));baseline=g.native_canvas.uploads
                for frame in range(frames):
                    pg.event.pump();g.cam_y=g.prev_cam_y=max(0,camera-frame/3)
                    g.draw(1,present=False)
                    if frame==0:pg.image.save(g.capture(),output/f'{name}.png')
                scenes.append(dict(scene=name,new_texture_uploads=g.native_canvas.uploads-baseline))
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,
                        frames=frames*len(scenes),scenes=scenes,
                        scope='Controlled tower rendering and vertical camera motion, not a combat replay.')
            (output/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and not any(r['new_texture_uploads'] for r in scenes),report
        finally:g.close()


if __name__=='__main__':preview('--before' in sys.argv)
