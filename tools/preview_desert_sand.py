"""Isolated GPU shots and real walking physics for the level 02 sand material."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game,Hero,STEP,VIEW_W
from jumpingjack.terrain import sand_height


def preview(stem='desert-sand-v2'):
    import imageio_ffmpeg
    writer=None
    with tempfile.TemporaryDirectory(prefix='jj-desert-sand-') as directory:
        temporary=Path(directory)
        g=Game(False,fullscreen=False,settings_path=temporary/'settings.json',
               saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            g.new_game();g.start_level(2);g.state='play';g.sound_on=False;g.cheats=['INVI']
            for name,x in (('bank',350),('dune',5480),('rock',5990),('uphill',5310),('downhill',5590)):
                g.hero=Hero(x,sand_height(x));g.hero.grounded=True
                g.cam=g.prev_cam=max(0,min(g.world_length-VIEW_W,x-500))
                g.draw(1,present=False);pg.image.save(g.capture(),ROOT/f'output/{stem}-{name}.png')
            g.hero=Hero(4350,sand_height(4350));g.hero.grounded=True;g.hero_animation.reset()
            g.cam=g.prev_cam=g.hero.x-500;g.draw(1,present=False)
            g.native_canvas.preload(list(g.native_canvas.primitives.values()))
            uploads=g.native_canvas.uploads;error=0.;ungrounded=0
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                str(ROOT/f'output/{stem}-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for frame in range(420):
                pg.event.pump()
                for _ in range(2):
                    g.time+=STEP;g.update(STEP,1 if frame<260 else -1,False,False)
                    error=max(error,abs(g.hero.y-sand_height(g.hero.x)))
                    ungrounded+=not g.hero.grounded
                g.cam=g.prev_cam=max(0,min(g.world_length-VIEW_W,g.hero.x-500))
                g.draw(.5,present=False);writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=420,
                        texture_size=list(g.desert_art.sand.get_size()),new_texture_uploads=g.native_canvas.uploads-uploads,
                        max_foot_height_error=error,ungrounded_steps=ungrounded,lives=g.lives,
                        scope='Real walking physics with INVI; dune climb, descent and backtracking, plus bank/outcrop scenery shots.')
            (ROOT/f'output/{stem}-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and not report['new_texture_uploads'] and error<1e-6 and not ungrounded and g.lives==3,report
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':preview()
