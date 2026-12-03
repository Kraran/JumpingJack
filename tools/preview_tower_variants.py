"""Isolated GPU views of the five Egyptian tower background modules."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game,Hero
from jumpingjack import tower_level as tower


def preview():
    import imageio_ffmpeg
    writer=None;rows=[]
    with tempfile.TemporaryDirectory(prefix='jj-tower-walls-') as directory:
        tmp=Path(directory)
        g=Game(False,fullscreen=False,settings_path=tmp/'settings.json',saves_path=tmp/'saves',highscores_path=tmp/'scores.json')
        try:
            g.new_game();g.start_level(4);g.state='play';g.sound_on=False
            period=g.tower_art.far_variants[0].get_height()
            scenes=[('base',tower.HEIGHT-720)]+[(name,index*period/(1.5*.18))
                        for index,name in reversed(list(enumerate(g.tower_art.FAR_NAMES[:-1])))]
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                str(ROOT/'output/tower-backgrounds-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            route=tower.route_platforms(g.platforms)
            for name,camera in scenes:
                support=min(route,key=lambda p:abs(p.y-(camera+550)))
                g.hero=Hero(support.x+support.w/2,support.y);g.hero.grounded=True
                g.cam_y=g.prev_cam_y=camera;g.draw(1,present=False)
                g.native_canvas.preload(list(g.native_canvas.primitives.values()))
                uploads=g.native_canvas.uploads
                for frame in range(120):
                    pg.event.pump();g.cam_y=g.prev_cam_y=max(0,camera-frame*.55)
                    g.draw(1,present=False)
                    if frame==30:pg.image.save(g.capture(),ROOT/f'output/tower-background-{name}.png')
                    writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
                rows.append(dict(scene=name,camera=camera,new_texture_uploads=g.native_canvas.uploads-uploads))
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=600,
                        variants=g.tower_art.FAR_NAMES,far_ratio=.18,middle_ratio=.42,scenes=rows,
                        scope='Controlled scenery shots along the tower, with real level platforms and camera movement; no combat replay.')
            (ROOT/'output/tower-backgrounds-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and not any(row['new_texture_uploads'] for row in rows),report
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':preview()
