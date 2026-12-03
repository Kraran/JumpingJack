"""Isolated native GPU preview of level 10's playable doorway transition."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ.setdefault('SDL_RENDER_DRIVER','direct3d11')
import pygame as pg
import imageio_ffmpeg
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.castle_exit import ENTRY_X,FLOOR_Y


def preview():
    output=ROOT/'output';writer=None
    with tempfile.TemporaryDirectory(prefix='jj-castle-entry-') as directory:
        temporary=Path(directory)
        g=Game(False,fullscreen=False,settings_path=temporary/'settings.json',
               saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            g.new_game();g.start_level(10);g.state='play';g.sound_on=False
            g.hero=Hero(ENTRY_X-110,FLOOR_Y);g.hero.grounded=True;g.invuln=100
            g.cam=g.prev_cam=g.world_length-1280;g.cam_y=g.prev_cam_y=-180
            g.draw(1,present=False)
            g.native_canvas.preload(list(g.native_canvas.primitives.values()))
            uploads=g.native_canvas.uploads;entry_uploads=None
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                str(output/'castle-entry-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for frame in range(240):
                pg.event.pump()
                for _ in range(2):g.time+=STEP;g.update(STEP,1,False,False)
                protection=g.invuln;g.invuln=0
                try:g.draw(.5,present=False)
                finally:g.invuln=protection
                if g.state=='play':entry_uploads=g.native_canvas.uploads-uploads
                if frame in (30,80,130):pg.image.save(g.capture(),output/f'castle-entry-{frame:03}.png')
                writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,
                        entry_texture_uploads=entry_uploads,frames=240,state=g.state,
                        hero=[g.hero.x,g.hero.y],score=g.score,lives=g.lives)
            (output/'castle-entry-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and not entry_uploads and g.state=='win',report
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':preview()
