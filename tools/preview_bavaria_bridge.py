"""Full-game GPU views of both bank joins and the carved-oak bridge center."""
import json
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT


def preview():
    output=ROOT/'output/bavaria-stone-oak-bridge';output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-bavarian-bridge-') as directory:
        private=Path(directory)
        g=Game(False,fullscreen=False,settings_path=private/'settings.json',
               saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            g.start_level(9);g.state='play';g.sound_on=False;g.invuln=0
            scenes=[]
            for camera,name,x in ((3300,'left-bank',4300),(4200,'center',4800),(5200,'right-bank',5500)):
                g.hero=Hero(x,620);g.hero.grounded=True;g.cam=g.prev_cam=camera
                g.previous_elapsed=g.elapsed=.8;g.draw(1,present=False)
                g.native_canvas.preload(list(g.native_canvas.primitives.values()));baseline=g.native_canvas.uploads
                for frame in range(60):
                    pg.event.pump();g.previous_elapsed=g.elapsed=.8+frame/60;g.draw(1,present=False)
                    if frame==0:pg.image.save(g.capture(),output/f'{name}.png')
                scenes.append(dict(scene=name,new_texture_uploads=g.native_canvas.uploads-baseline))
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=180,scenes=scenes,
                        scope='Controlled full-game views of both abutments and center, not a combat replay.')
            (ROOT/'output/bavaria-stone-oak-bridge-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and not any(r['new_texture_uploads'] for r in scenes),report
        finally:g.close()


if __name__=='__main__':preview()
