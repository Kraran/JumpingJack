"""Isolated controlled GPU scenes, screenshots and optional New York video."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))  # dossier du jeu
import argparse
import json
import subprocess
import tempfile
import math
from unittest.mock import patch
from pathlib import Path
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP,VIEW_W
from jumpingjack.campaign import CONFIGS,TOWERS,PLAYABLE_LEVELS


def preview(native=False,video=False):
    output=ROOT/'output';writer=None;observations=[]
    with tempfile.TemporaryDirectory(prefix='jumpingjack-new-york-') as directory:
        temporary=Path(directory)
        game=Game(not native,fullscreen=False,settings_path=temporary/'settings.json',
                  saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            if video:
                import imageio_ffmpeg
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                    str(output/'new-york-world-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            scenes=((13,400,'quays'),(13,11600,'bridge'),(14,400,'railway'),(14,13000,'skyscraper'),
                    (14,13950,'entrance'),(15,400,'hall-entry'),(15,5900,'hall'),(15,13070,'service'),
                    (16,None,'tower-base'),(16,31,'tower-middle'),(16,75,'tower-upper'),(16,89,'summit-approach'))
            for level,start,name in scenes:
                game.new_game();game.start_level(level);game.state='play';game.sound_on=False
                config=CONFIGS[level];tower=TOWERS.get(level);route=[];index=0;centering=True
                if tower:
                    route=tower.route_platforms(game.platforms)
                    point=tower.START if start is None else (route[start].x+route[start].w/2,route[start].y)
                    game.hero=Hero(*point);index=0 if start is None else start+1
                    game.cam_y=game.prev_cam_y=tower.camera_target(game.hero.y)
                else:
                    game.hero=Hero(start,620)
                    game.cam=game.prev_cam=max(0,min(config.LENGTH-VIEW_W,start-480))
                game.hero.grounded=True;game.invuln=100
                game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                uploads=game.native_canvas.uploads
                for frame in range(150):
                    for event in pg.event.get():
                        if event.type==pg.QUIT or event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE:raise KeyboardInterrupt('Preview cancelled')
                    for _ in range(2):
                        hero=game.hero;axis=1 if frame<65 else 0;jump=False
                        if tower and index<len(route):
                            target=route[index]
                            source=tower.START[0] if index==0 else route[index-1].x+route[index-1].w/2
                            if centering:
                                error=source-(hero.x+hero.vx*abs(hero.vx)/4800)
                                axis=1 if error>2 else -1 if error<-2 else 0
                                if abs(hero.x-source)<4 and abs(hero.vx)<8 and hero.recovery<=0:centering=False;jump=True
                            if not centering:
                                error=target.x+target.w/2-(hero.x+hero.vx*abs(hero.vx)/3500)
                                axis=1 if error>2 else -1 if error<-2 else 0
                                if not jump and hero.grounded and abs(hero.y-target.y)<1:index+=1;centering=True
                        elif tower:axis=0
                        game.time+=STEP;game.update(STEP,axis,False,jump)
                    protection=game.invuln;game.invuln=0
                    try:game.draw(.5,present=native)
                    finally:game.invuln=protection
                    if frame==100:pg.image.save(game.capture(),output/f'new-york-{name}.png')
                    if writer:writer.stdin.write(pg.image.tobytes(game.capture(),'RGB'))
                row=dict(level=level,scene=name,deaths=game.deaths,
                         new_texture_uploads=game.native_canvas.uploads-uploads,
                         camera=[round(game.cam,2),round(game.cam_y,2)],hero=[round(game.hero.x,2),round(game.hero.y,2)])
                observations.append(row);print(row,flush=True)
            if writer:
                writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                if writer.returncode:raise RuntimeError(errors)
            game.start_level(16);game.state='play';game.hero=Hero(*TOWERS[16].SUMMIT);game.hero.grounded=True
            game.cam_y=game.prev_cam_y=0
            game.draw(1,present=False);pg.image.save(game.capture(),output/'new-york-summit.png')
            returns=[]
            for level in (*PLAYABLE_LEVELS,1,13,16,1):
                game.new_game();game.start_level(level);game.state='play'
                uploads=game.native_canvas.uploads;game.draw(.5,present=False)
                returns.append(dict(level=level,new_texture_uploads=game.native_canvas.uploads-uploads))
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                        frames=150*len(scenes),resident_textures=len(game.native_canvas.textures),
                        total_uploads=game.native_canvas.uploads,campaign_returns=returns,
                        scope='Controlled shots with real physics and enemy protection; not full combat replays.',levels=observations)
            (output/'new-york-world-render-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            assert all(not scene['deaths'] and not scene['new_texture_uploads'] for scene in observations),report
            assert all(not row['new_texture_uploads'] for row in returns),returns
            if native:assert game.native_canvas.gpu,'GPU renderer unavailable'
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            game.close()


def preview_hall(output,motion=False):
    """Inspect authored hall, all pits and window motion without simulation."""
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-art-deco-hall-') as directory:
        private=Path(directory)
        game=Game(False,fullscreen=False,settings_path=private/'settings.json',
                  saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            game.startup_intro.close(game.native_canvas)
            game.new_game();game.start_level(15);game.state='play';game.sound_on=False
            geometry=[vars(p).copy() for p in game.platforms]
            progress=(game.score,game.lives,game.energy.value)
            end=CONFIGS[15].LENGTH-VIEW_W
            scenes=[(0,'entrance'),(2500,'elevators'),(5500,'transition'),
                    (8500,'clock'),(11000,'city-windows'),(end,'service')]
            floors=[p for p in game.platforms if p.ground and p.kind=='city_floor']
            for index,(a,b) in enumerate(zip(floors,floors[1:])):
                if b.x>a.x+a.w:
                    scenes.append((max(0,min(end,(a.x+a.w+b.x)/2-640)),f'pit-{index:02}'))
            observations=[]
            for camera,name in scenes:
                support=min(floors,key=lambda p:abs(p.x+p.w/2-(camera+480)))
                x=max(support.x+40,min(support.x+support.w-40,camera+480))
                game.hero=Hero(x,support.y);game.hero.grounded=True
                game.cam=game.prev_cam=camera
                game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                baseline=game.native_canvas.uploads
                for frame in range(30):
                    pg.event.pump();game.cam=game.prev_cam=camera+min(5,frame/6)
                    game.draw(1,present=False)
                    if frame==0:pg.image.save(game.capture(),output/f'{name}.png')
                observations.append(dict(scene=name,new_texture_uploads=game.native_canvas.uploads-baseline))
            baseline=game.native_canvas.uploads
            with patch('pygame.image.load',side_effect=AssertionError('late image load')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')):
                for camera in (*range(0,round(end)+1,37),*range(round(end),0,-41)):
                    game.background(camera+.375)
            assert game.native_canvas.uploads==baseline,'Late texture upload during full pan'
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
                            pg.event.pump();camera=9500+3000*math.sin(math.tau*frame/360)
                            game.native_canvas.begin();game.new_york_art.background(game.canvas,camera,15)
                            writer.stdin.write(pg.image.tobytes(game.capture(),'RGB'))
                    writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                    if writer.returncode:raise RuntimeError(errors)
                finally:
                    if writer.poll() is None:writer.kill();writer.wait()
            assert game.native_canvas.uploads==baseline,'Late texture upload during window motion'
            assert geometry==[vars(p).copy() for p in game.platforms]
            assert progress==(game.score,game.lives,game.energy.value)
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                        frames=len(scenes)*30,scenes=observations,
                        window_motion_frames=360 if motion else 0,
                        geometry_unchanged=True,progress_unchanged=True,
                        scope='Rendering only, no combat simulation.')
            (output/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert game.native_canvas.gpu and all(not row['new_texture_uploads'] for row in observations)
        finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true');parser.add_argument('--video',action='store_true')
    parser.add_argument('--hall-only',action='store_true');parser.add_argument('--window-motion',action='store_true')
    parser.add_argument('--output',type=Path,default=ROOT/'output/art-deco-hall-15')
    args=parser.parse_args()
    if args.hall_only:preview_hall(args.output,args.window_motion)
    else:preview(args.native_check,args.video)
