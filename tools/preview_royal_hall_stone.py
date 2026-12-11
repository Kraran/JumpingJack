"""Controlled full-game views of level 11's sculpted stone lower planes."""
import json
import argparse
import math
import subprocess
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT
from jumpingjack.campaign import CONFIGS


def preview(output=None,motion=False):
    custom=output is not None
    output=Path(output) if custom else ROOT/'output/royal-hall-stone';output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-royal-hall-') as directory:
        private=Path(directory)
        g=Game(False,fullscreen=False,settings_path=private/'settings.json',
               saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            g.startup_intro.close(g.native_canvas)
            g.new_game()
            g.start_level(11);g.state='play';g.sound_on=False;g.invuln=0
            geometry=[vars(p).copy() for p in g.platforms]
            progress=(g.score,g.lives,g.energy.value)
            scenes=[]
            for camera,name,x in ((256,'entrance',900),(1300,'first-pit',2100),
                                   (4500,'gallery',5400),(7900,'balcony',8500),
                                   (12300,'last-pit',13000),(13120,'tower-door',14000)):
                floor=CONFIGS[11].floor_height(x)
                g.hero=Hero(x,floor);g.hero.grounded=True;g.cam=g.prev_cam=camera
                g.cam_y=g.prev_cam_y=floor-620
                g.previous_elapsed=g.elapsed=.8;g.draw(1,present=False)
                g.native_canvas.preload(list(g.native_canvas.primitives.values()));baseline=g.native_canvas.uploads
                for frame in range(60):
                    pg.event.pump();g.previous_elapsed=g.elapsed=.8+frame/60
                    g.cam=g.prev_cam=camera+frame/6
                    g.draw(1,present=False)
                    if frame==0:pg.image.save(g.capture(),output/f'{name}.png')
                scenes.append(dict(scene=name,new_texture_uploads=g.native_canvas.uploads-baseline))
            baseline=g.native_canvas.uploads
            floors=sorted((p for p in g.platforms if p.ground and p.kind!='bavarian_ceiling'),key=lambda p:p.x)
            pits=[(a.x+a.w,b.x) for a,b in zip(floors,floors[1:]) if b.x>a.x+a.w]
            with patch('pygame.image.load',side_effect=AssertionError('late image load')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')):
                for index,(left,right) in enumerate(pits):
                    camera=round(max(0,min(13120,(left+right)/2-640)))
                    support=min(floors,key=lambda p:abs(p.x+p.w/2-(camera+480)))
                    x=max(support.x+40,min(support.x+support.w-40,camera+480))
                    g.hero=Hero(x,support.y);g.hero.grounded=True
                    g.cam=g.prev_cam=camera;g.cam_y=g.prev_cam_y=0
                    g.draw(1,present=False)
                    pg.image.save(g.capture(),output/f'pit-{index:02}.png')
                for camera in (*range(0,13121,47),*range(13120,0,-53)):g.background(camera+.375)
            assert g.native_canvas.uploads==baseline,'Late texture upload during pan'
            assert geometry==[vars(p).copy() for p in g.platforms]
            assert progress==(g.score,g.lives,g.energy.value)
            if motion:
                import imageio_ffmpeg
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                    str(output/'window-parallax.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                try:
                    with patch('pygame.image.load',side_effect=AssertionError('late image load')),\
                         patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')):
                        for frame in range(360):
                            pg.event.pump();camera=6000+3500*math.sin(math.tau*frame/360)
                            g.native_canvas.begin();g.bavaria_art.background(g.canvas,camera,11)
                            writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
                    writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                    if writer.returncode:raise RuntimeError(errors)
                finally:
                    if writer.poll() is None:writer.kill();writer.wait()
                assert g.native_canvas.uploads==baseline,'Late texture upload during window motion'
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=60*len(scenes),scenes=scenes,
                        pits=len(pits),geometry_unchanged=True,progress_unchanged=True,
                        window_motion_frames=360 if motion else 0,
                        scope='Controlled rendering and camera motion, not a combat replay.')
            report_path=output/'verification.json' if custom else ROOT/'output/royal-hall-stone-validation.json'
            report_path.write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and not any(r['new_texture_uploads'] for r in scenes),report
        finally:g.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path)
    parser.add_argument('--window-motion',action='store_true');args=parser.parse_args()
    preview(args.output,args.window_motion)
