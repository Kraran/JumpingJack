"""Isolated native GPU doorway, level-14 result and level-15 lobby preview."""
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
from jumpingjack.city_exit import ENTRY_X,FLOOR_Y


def preview():
    output=ROOT/'output';writer=None
    with tempfile.TemporaryDirectory(prefix='jj-city-entry-') as directory:
        temporary=Path(directory)
        g=Game(False,fullscreen=False,settings_path=temporary/'settings.json',
               saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            g.new_game();g.start_level(14);g.state='play';g.sound_on=False
            g.hero=Hero(ENTRY_X-110,FLOOR_Y);g.hero.grounded=True;g.invuln=100
            g.cam=g.prev_cam=g.world_length-1280;g.cam_y=g.prev_cam_y=0
            g.draw(1,present=False)
            g.native_canvas.preload(list(g.native_canvas.primitives.values()))
            uploads=g.native_canvas.uploads;entry_uploads=None
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                str(output/'city-entry-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for frame in range(240):
                pg.event.pump()
                for _ in range(2):g.time+=STEP;g.update(STEP,1,False,False)
                protection=g.invuln;g.invuln=0
                try:g.draw(.5,present=False)
                finally:g.invuln=protection
                if g.state=='play':entry_uploads=g.native_canvas.uploads-uploads
                if frame in (30,80,130):pg.image.save(g.capture(),output/f'city-entry-{frame:03}.png')
                writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
            assert g.state=='win'
            before=(g.lives,g.energy.value,g.score)
            g.continue_or_restart();g.invuln=100
            assert (g.lives,g.energy.value,g.score)==before
            interior_uploads=g.native_canvas.uploads
            for frame in range(180):
                pg.event.pump()
                for _ in range(2):g.time+=STEP;g.update(STEP,1,False,False)
                protection=g.invuln;g.invuln=0
                try:g.draw(.5,present=False)
                finally:g.invuln=protection
                if frame==100:pg.image.save(g.capture(),output/'city-entry-lobby.png')
                writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
            interior_uploads=g.native_canvas.uploads-interior_uploads
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,
                        entry_texture_uploads=entry_uploads,interior_texture_uploads=interior_uploads,frames=420,state=g.state,level=g.level_id,
                        hero=[g.hero.x,g.hero.y],score=g.score,lives=g.lives)
            (output/'city-entry-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and not entry_uploads and not interior_uploads and (g.level_id,g.state)==(15,'play'),report
            assert g.lives==before[0],report
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':preview()
