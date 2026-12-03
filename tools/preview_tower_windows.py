"""Inspect tower window parallax during three protected real-physics climbs."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP
from jumpingjack.campaign import TOWERS


def preview(video=False):
    output=ROOT/'output/tower-windows';output.mkdir(exist_ok=True)
    writer=None;scenes=[]
    with tempfile.TemporaryDirectory(prefix='jj-tower-windows-') as directory:
        private=Path(directory)
        g=Game(False,fullscreen=False,settings_path=private/'settings.json',
               saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            g.start_level(16);g.state='play';g.sound_on=False;g.invuln=100
            tower=TOWERS[16];route=tower.route_platforms(g.platforms)
            for camera,name in ((13680,'base'),(9000,'rectangular'),(6500,'stepped'),
                                (1200,'steel'),(0,'roof')):
                ledge=min(route,key=lambda p:abs(p.y-camera-430))
                g.hero=Hero(ledge.x+ledge.w/2,ledge.y);g.hero.grounded=True;g.cam_y=g.prev_cam_y=camera
                g.draw(1,present=False);pg.image.save(g.capture(),output/f'after-{name}.png')
            if video:
                import imageio_ffmpeg
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                    str(output/'tower-windows-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for desired,name in ((9000,'rectangular-climb'),(6500,'stepped-climb'),(1200,'steel-climb')):
                start=min(range(len(route)-8),key=lambda i:abs(route[i].y-desired-430))
                g.new_game();g.start_level(16);g.state='play';g.sound_on=False;g.invuln=100
                route=tower.route_platforms(g.platforms)
                point=tower.START if start is None else (route[start].x+route[start].w/2,route[start].y)
                g.hero=Hero(*point);g.hero.grounded=True;index=0 if start is None else start+1
                g.cam_y=g.prev_cam_y=tower.camera_target(g.hero.y);centering=True
                g.draw(1,present=False);g.native_canvas.preload(list(g.native_canvas.primitives.values()))
                baseline=g.native_canvas.uploads
                for frame in range(180):
                    pg.event.pump()
                    for _ in range(2):
                        hero=g.hero;target=route[index];jump=False
                        source=tower.START[0] if index==0 else route[index-1].x+route[index-1].w/2
                        if centering:
                            error=source-(hero.x+hero.vx*abs(hero.vx)/4800)
                            axis=1 if error>2 else -1 if error<-2 else 0
                            if abs(hero.x-source)<4 and abs(hero.vx)<8 and hero.recovery<=0:centering=False;jump=True
                        if not centering:
                            error=target.x+target.w/2-(hero.x+hero.vx*abs(hero.vx)/3500)
                            axis=1 if error>2 else -1 if error<-2 else 0
                            if not jump and hero.grounded and abs(hero.y-target.y)<1:index+=1;centering=True
                        g.time+=STEP;g.update(STEP,axis,False,jump)
                    protection=g.invuln;g.invuln=0
                    try:g.draw(.5,present=False)
                    finally:g.invuln=protection
                    if writer:writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
                scenes.append(dict(scene=name,deaths=g.deaths,new_texture_uploads=g.native_canvas.uploads-baseline))
            if writer:
                writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=540,scenes=scenes,
                        resident_textures=len(g.native_canvas.textures),exterior_ratio=.06,wall_ratio=.24,scope='Protected controlled climbs, not a complete combat replay.')
            (ROOT/'output/tower-windows-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and all(not r['deaths'] and not r['new_texture_uploads'] for r in scenes),report
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--video',action='store_true')
    preview(parser.parse_args().video)
