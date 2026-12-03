"""Native roof views and the last three jumps with real hero physics."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP
from jumpingjack.campaign import TOWERS


def preview():
    import imageio_ffmpeg
    output=ROOT/'output/tower-terrace';output.mkdir(exist_ok=True)
    writer=None
    with tempfile.TemporaryDirectory(prefix='jj-terrace-') as directory:
        private=Path(directory)
        g=Game(False,fullscreen=False,settings_path=private/'settings.json',
               saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            g.start_level(16);g.state='play';g.sound_on=False;g.invuln=100
            tower=TOWERS[16];route=tower.route_platforms(g.platforms)
            for camera,name,point in ((0,'terrace',tower.SUMMIT),(120,'approach',(940,400)),
                                      (320,'underside',(540,718))):
                g.hero=Hero(*point);g.hero.grounded=True;g.cam_y=g.prev_cam_y=camera
                g.draw(1,present=False);pg.image.save(g.capture(),output/f'{name}.png')
            start=route[92];g.hero=Hero(start.x+start.w/2,start.y);g.hero.grounded=True
            g.cam_y=g.prev_cam_y=tower.camera_target(g.hero.y);index=93;centering=True;completed=False
            g.draw(1,present=False);g.native_canvas.preload(list(g.native_canvas.primitives.values()))
            baseline=g.native_canvas.uploads
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                str(output/'terrace-arrival.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for frame in range(360):
                pg.event.pump()
                for _ in range(2):
                    if completed:break
                    hero=g.hero;target=route[index];jump=False
                    source=route[index-1].x+route[index-1].w/2
                    if centering:
                        error=source-(hero.x+hero.vx*abs(hero.vx)/4800)
                        axis=1 if error>2 else -1 if error<-2 else 0
                        if abs(hero.x-source)<4 and abs(hero.vx)<8 and hero.recovery<=0:centering=False;jump=True
                    if not centering:
                        error=target.x+target.w/2-(hero.x+hero.vx*abs(hero.vx)/3500)
                        axis=1 if error>2 else -1 if error<-2 else 0
                        if not jump and hero.grounded and abs(hero.y-target.y)<1:
                            index+=1;centering=True
                    g.time+=STEP;g.update(STEP,axis,False,jump)
                    if g.state=='win':completed=True;g.state='play'
                protection=g.invuln;g.invuln=0
                try:g.draw(.5,present=False)
                finally:g.invuln=protection
                writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=360,
                        completed=completed,deaths=g.deaths,new_texture_uploads=g.native_canvas.uploads-baseline,
                        arrival=[round(g.hero.x,2),round(g.hero.y,2)],
                        scope='Last three jumps with enemy protection; victory overlay omitted to inspect the roof.')
            (ROOT/'output/tower-terrace-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert completed and report['gpu'] and not report['deaths'] and not report['new_texture_uploads'],report
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':preview()
