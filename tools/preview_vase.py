"""Demonstrate solid pottery and an actual solar-ray shatter in the temple."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))  # dossier du jeu
import argparse
import json
import subprocess
import tempfile
from pathlib import Path
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP


def preview(native=False,level_id=3,stem=None):
    import imageio_ffmpeg
    stem=stem or ('hollywood-bin' if level_id==17 else 'city-press' if level_id==13 else 'royal-barrel' if level_id==9 else 'egyptian-vase')
    with tempfile.TemporaryDirectory() as directory:
        g=Game(not native,fullscreen=False,settings_path=Path(directory)/'settings.json',saves_path=Path(directory)/'saves',highscores_path=Path(directory)/'scores.json')
        writer=None
        try:
            g.startup_intro.close(g.native_canvas)
            if level_id in (9,13,17):
                from jumpingjack.campaign import TOWERS
                for sample in range(level_id,level_id+4):
                    g.start_level(sample);g.state='play'
                    barrel=g.vases[0];g.hero=Hero(barrel.center-65,barrel.floor);g.hero.grounded=True
                    g.cam=g.prev_cam=0 if sample in TOWERS else max(0,barrel.center-640)
                    g.cam_y=g.prev_cam_y=TOWERS[sample].camera_target(barrel.floor) if sample in TOWERS else 0
                    g.draw(1,present=False)
                    pg.image.save(g.capture(),ROOT/'output'/f'{stem}-level-{sample:02}.png')
            g.start_level(level_id);g.state='play';g.sound_on=False;g.invuln=100
            g.scorpions=[];g.beetle_motions=[]
            target=g.vases[0]
            g.hero=Hero(target.center-140,target.floor);g.hero.grounded=True
            sound='hollywood-bin-break-v1.wav' if level_id==17 else 'city-press-break-v1.wav' if level_id==13 else 'royal-barrel-break-v1.wav'
            audio_args=(['-i',str(ROOT/'assets/audio'/sound),
                         '-filter_complex','[1:a]adelay=1567|1567,apad[a]',
                         '-map','0:v:0','-map','[a]','-t','4','-c:a','aac'] if level_id in (9,13,17) else ['-an'])
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
                '-s','1280x720','-r','60','-i','-',*audio_args,'-c:v','libx264','-crf','18','-pix_fmt','yuv420p',
                str(ROOT/'output'/f'{stem}-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            uploads=0;blocked=False
            for frame in range(240):
                pg.event.pump()
                for step in range(2):
                    move=1 if (frame<65 or frame>125) and g.hero.x<target.center+130 else 0
                    g.time+=STEP;g.update(STEP,move,False,False,fire=frame==85 and step==0)
                if frame==64:blocked=abs(g.hero.x-(g.vases[0].x-15))<.1
                g.cam=g.prev_cam=max(0,target.center-520);before=g.native_canvas.uploads;protection=g.invuln;g.invuln=0
                try:g.draw(1)
                finally:g.invuln=protection
                uploads+=g.native_canvas.uploads-before;image=g.capture()
                if frame in (60,103,220):
                    suffix='game' if frame==60 else 'shattering' if frame==103 else 'debris'
                    pg.image.save(image,ROOT/'output'/f'{stem}-{suffix}.png')
                writer.stdin.write(pg.image.tobytes(pg.transform.smoothscale(image,(1280,720)),'RGB'))
            writer.stdin.close();error=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(error)
            assert blocked and g.vases[0].broken and g.hero.x>g.vases[0].x+g.vases[0].w and g.lives==3
            (ROOT/'output'/f'{stem}-validation.json').write_text(json.dumps({'gpu':g.native_canvas.gpu,
                'renderer':g.presentation.renderer,'new_texture_uploads':uploads,'blocked_before_ray':blocked,
                'broken':g.vases[0].broken,'passed_after_ray':True,'lives':g.lives,
                'scope':'Protected isolated geometry/animation demonstration, not combat balance'},indent=2),encoding='utf-8')
        finally:
            if writer is not None and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true')
    parser.add_argument('--level',type=int,choices=(3,9,13,17),default=3);parser.add_argument('--stem')
    args=parser.parse_args();preview(args.native_check,args.level,args.stem)
