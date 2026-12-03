"""Actual GPU lobby views and a protected back-and-forth parallax preview."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP


def preview(video=False):
    output=ROOT/'output/hall-windows';output.mkdir(exist_ok=True)
    writer=None
    with tempfile.TemporaryDirectory(prefix='jj-hall-windows-') as directory:
        private=Path(directory)
        g=Game(False,fullscreen=False,settings_path=private/'settings.json',
               saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            g.start_level(15);g.state='play';g.invuln=100;g.sound_on=False
            for camera,name in ((0,'start'),(7500,'middle'),(10500,'windows'),(13120,'end')):
                floor=next(p for p in g.platforms if p.ground and p.x+p.w>camera+180)
                x=max(floor.x+80,min(camera+512,floor.x+floor.w-100))
                g.hero=Hero(x,620);g.hero.grounded=True;g.cam=g.prev_cam=camera
                g.draw(1,present=False);pg.image.save(g.capture(),output/f'after-{name}.png')
            g.hero=Hero(10000,620);g.hero.grounded=True;g.cam=g.prev_cam=9488
            g.draw(1,present=False)
            g.native_canvas.preload(list(g.native_canvas.primitives.values()))
            baseline=g.native_canvas.uploads
            if video:
                import imageio_ffmpeg
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                    str(output/'hall-windows-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for frame in range(360):
                pg.event.pump();axis=1 if frame<120 else -1 if frame<240 else 0
                for _ in range(2):g.time+=STEP;g.update(STEP,axis,False,False)
                protection=g.invuln;g.invuln=0
                try:g.draw(.5,present=False)
                finally:g.invuln=protection
                if writer:writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
            if writer:
                writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=360,
                        new_texture_uploads=g.native_canvas.uploads-baseline,deaths=g.deaths,
                        exterior_ratio=g.new_york_art.hall_windows.VIEW_RATIO,wall_ratio=.08,
                        resident_textures=len(g.native_canvas.textures),
                        scope='Protected real walking physics, not a full combat replay.')
            (ROOT/'output/hall-windows-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and not report['deaths'] and not report['new_texture_uploads'],report
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--video',action='store_true')
    preview(parser.parse_args().video)
