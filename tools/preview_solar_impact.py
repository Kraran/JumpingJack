"""Native solid contacts: right/left walls, grazing edge and tower pier."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,Platform,ROOT


def preview():
    import imageio_ffmpeg
    output=ROOT/'output/solar-impact';output.mkdir(exist_ok=True)
    writer=None;scenes=[]
    with tempfile.TemporaryDirectory(prefix='jj-solar-impact-') as directory:
        private=Path(directory)
        g=Game(False,fullscreen=False,settings_path=private/'settings.json',
               saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                str(output/'solar-impact.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            cases=((13,'right-wall',600,620,1,0,0,Platform(950,460,140,280,True,kind='city_floor')),
                   (15,'left-wall',1400,620,-1,600,0,Platform(1000,460,140,280,True,kind='city_floor')),
                   (15,'grazing-edge',600,620,1,0,0,Platform(950,574,140,166,True,kind='city_floor')),
                   (16,'tower-pier',1000,1500,1,0,1100,None))
            for number,name,x,y,face,camera,camera_y,wall in cases:
                g.start_level(number);g.state='play';g.sound_on=False;g.invuln=0
                g.hero=Hero(x,y);g.hero.face=face;g.hero.grounded=True
                if wall:g.platforms.append(wall)
                g.cam=g.prev_cam=camera;g.cam_y=g.prev_cam_y=camera_y
                g.draw(1,present=False);g.native_canvas.preload(list(g.native_canvas.primitives.values()))
                baseline=g.native_canvas.uploads
                for frame in range(90):
                    pg.event.pump()
                    g.previous_elapsed=g.elapsed;g.elapsed+=1/60;g.time+=1/60
                    g.solar.update(1/60,g.hero,frame in (0,48))
                    g.hero_animation.update(1/60,g.hero,True,g.solar)
                    g.draw(1,present=False)
                    if frame==15:
                        pg.image.save(g.capture(),output/f'{name}-after.png')
                        impact=g.solar.impact;g.solar.impact=None
                        try:g.draw(1,present=False);pg.image.save(g.capture(),output/f'{name}-before.png')
                        finally:g.solar.impact=impact
                        g.draw(1,present=False)
                    writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
                start,center,end=g.solar.geometry(g.hero,g.platforms)
                scenes.append(dict(scene=name,contact=g.solar.impact_point(g.platforms,start,center,end),
                                   new_texture_uploads=g.native_canvas.uploads-baseline))
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=360,scenes=scenes,
                        scope='Controlled stationary firing; actual world textures and solar timing, not combat replay.')
            (ROOT/'output/solar-impact-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and all(s['contact'] and not s['new_texture_uploads'] for s in scenes),report
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':preview()
