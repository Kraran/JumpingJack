"""Native factory smoke views with stationary and scrolling facade shots."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT


def preview():
    import imageio_ffmpeg
    output=ROOT/'output/chimney-smoke';output.mkdir(exist_ok=True)
    writer=None
    with tempfile.TemporaryDirectory(prefix='jj-chimney-smoke-') as directory:
        private=Path(directory)
        g=Game(False,fullscreen=False,settings_path=private/'settings.json',
               saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            g.start_level(14);g.state='play';g.sound_on=False;g.invuln=0
            for index,camera in enumerate((1800,4500,7200)):
                g.hero=Hero(camera+512,620);g.hero.grounded=True
                g.cam=g.prev_cam=camera;g.elapsed=g.previous_elapsed=.8
                g.draw(1,present=False);pg.image.save(g.capture(),output/f'factory-{index+1}.png')
            g.hero=Hero(2312,620);g.hero.grounded=True;g.cam=g.prev_cam=1800
            g.draw(1,present=False);g.native_canvas.preload(list(g.native_canvas.primitives.values()))
            baseline=g.native_canvas.uploads
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                str(output/'chimney-smoke.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for frame in range(360):
                pg.event.pump();g.previous_elapsed=g.elapsed=frame/60
                camera=1800+400*math.sin(max(0,frame-180)*math.pi/180)
                g.cam=g.prev_cam=camera
                g.draw(1,present=False)
                if frame in (0,60,120):pg.image.save(g.capture(),output/f'phase-{frame:03}.png')
                writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            smoke=g.new_york_art.chimney_smoke
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=360,
                        new_texture_uploads=g.native_canvas.uploads-baseline,
                        chimney_mouths_per_factory=3,emitters_per_three_panel_cycle=len(smoke.emitters),
                        atlas_size=smoke.atlas.get_size(),ratio=smoke.RATIO,period=smoke.PERIOD,
                        scope='Controlled level-14 scenery views, using the level clock; no combat replay.')
            (ROOT/'output/chimney-smoke-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and not report['new_texture_uploads'],report
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':preview()
