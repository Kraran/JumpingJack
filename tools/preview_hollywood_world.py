"""Controlled Hollywood shots on the real renderer, separate from combat replays."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))  # dossier du jeu
import argparse
import json
import tempfile
import math
import subprocess
from unittest.mock import patch
from pathlib import Path
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP
from jumpingjack.campaign import PLAYABLE_LEVELS
from jumpingjack.hollywood_levels import LEVELS


def capture_finale(game,output,native=False):
    game.new_game();game.start_level(20);game.state='play';game.hero=Hero(14300,420);game.hero.grounded=True
    game.cam=game.prev_cam=LEVELS[20].LENGTH-1280;game.cam_y=game.prev_cam_y=-200
    game.update(STEP,0,False,False);assert game.state=='win'
    game.draw(1,present=native);pg.image.save(game.capture(),output/'hollywood-finale.png')


def preview(native=False,finale_only=False,supports=False):
    output=ROOT/'output';observations=[]
    with tempfile.TemporaryDirectory(prefix='jumpingjack-hollywood-preview-') as directory:
        temporary=Path(directory)
        game=Game(not native,fullscreen=False,settings_path=temporary/'settings.json',
                  saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            if finale_only:
                capture_finale(game,output,native);return
            scenes=((17,400,'boulevard'),(17,8500,'marquees'),(17,12150,'studio-gate'),
                    (18,400,'backlot'),(18,8200,'mediterranean'),(18,13400,'soundstage-gate'),
                    (19,400,'stage'),(19,6500,'rigging'),(19,12600,'service-exit'),
                    (20,400,'hills'),(20,8200,'sign'),(20,14000,'lookout'))
            if supports:
                scenes+=((17,1600,'foundation-boulevard'),(17,5430,'foundation-marquees'),
                         (18,3540,'foundation-backlot'),(19,7560,'foundation-stage'),
                         (20,1480,'foundation-hills'),(20,9480,'foundation-terraces'))
            for level,x,name in scenes:
                game.new_game();game.start_level(level);game.state='play';game.sound_on=False
                config=LEVELS[level];y=config.floor_height(x)
                game.hero=Hero(x,y);game.hero.grounded=True;game.invuln=100
                game.cam=game.prev_cam=max(0,min(config.LENGTH-1280,x-480))
                game.cam_y=game.prev_cam_y=y-620 if level==20 else 0
                game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                before=game.native_canvas.uploads
                for frame in range(120):
                    for event in pg.event.get():
                        if event.type==pg.QUIT or event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE:raise KeyboardInterrupt('Preview cancelled')
                    for _ in range(2):
                        game.time+=STEP;game.update(STEP,1 if frame<35 and not name.startswith('foundation-') else 0,False,False)
                    protection=game.invuln;game.invuln=0
                    try:game.draw(.5,present=native)
                    finally:game.invuln=protection
                    if frame==100:pg.image.save(game.capture(),output/f'hollywood-{name}.png')
                row=dict(level=level,scene=name,deaths=game.deaths,state=game.state,
                         new_texture_uploads=game.native_canvas.uploads-before)
                print(row,flush=True);observations.append(row)
            capture_finale(game,output,native)
            # Exercise the actual prebuilt New York→Hollywood route, without
            # changing the game's campaign bounds or bypassing its trigger.
            game.new_game();game.start_level(16);game.state='win';game.continue_or_restart()
            assert (game.world_journey.source,game.world_journey.target)==(3,4)
            for index,t in enumerate((.25,3.,6.1)):
                game.world_journey.elapsed=t;game.draw(1,present=False)
                pg.image.save(game.capture(),output/f'hollywood-atlas-{index+1}.png')
            game.finish_world_journey();assert (game.level_id,game.state)==(17,'play')
            returns=[]
            for level in (*PLAYABLE_LEVELS,17,20,1):
                game.new_game();game.start_level(level);game.state='play'
                before=game.native_canvas.uploads;game.draw(.5,present=False)
                returns.append(dict(level=level,new_texture_uploads=game.native_canvas.uploads-before))
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                        resident_textures=len(game.native_canvas.textures),total_uploads=game.native_canvas.uploads,
                        frames=120*len(scenes),levels=observations,campaign_returns=returns,
                        scope='Controlled real-game shots with enemy protection, not full traversals or combat validation.')
            (output/'hollywood-world-render-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            assert all(not row['deaths'] and row['state']=='play' and not row['new_texture_uploads'] for row in observations),report
            assert all(not row['new_texture_uploads'] for row in returns),returns
            if native:assert game.native_canvas.gpu,'GPU renderer unavailable'
        finally:game.close()


def preview_studios(output,motion=False):
    """All authored sets, pits and openings; rendering only, no protected pilot."""
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    observations=[]
    with tempfile.TemporaryDirectory(prefix='jj-studios-') as directory:
        private=Path(directory)
        game=Game(False,fullscreen=False,settings_path=private/'settings.json',
                  saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            game.startup_intro.close(game.native_canvas)
            for level in (18,19):
                game.new_game();game.start_level(level);game.state='play';game.sound_on=False
                game.previous_elapsed=game.elapsed=6
                end=LEVELS[level].LENGTH-1280
                geometry=[vars(p).copy() for p in game.platforms]
                progress=(game.score,game.lives,game.energy.value)
                views=[(0,'entrance'),(end,'exit')]
                for name,x,_y,w,_h,ratio in game.hollywood_art.studios.landmarks[level]:
                    camera=max(0,min(end,(x+w/2-960)/(1.5*ratio)))
                    views.append((camera,name))
                floors=[p for p in game.platforms if p.ground]
                for index,(a,b) in enumerate(zip(floors,floors[1:])):
                    if b.x>a.x+a.w:
                        views.append((max(0,min(end,(a.x+a.w+b.x)/2-640)),f'pit-{index:02}'))
                for camera,name in views:
                    support=min(floors,key=lambda p:abs(p.x+p.w/2-(camera+480)))
                    x=max(support.x+40,min(support.x+support.w-40,camera+480))
                    game.hero=Hero(x,support.y);game.hero.grounded=True
                    game.cam=game.prev_cam=camera
                    game.draw(1,present=False)
                    game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                    baseline=game.native_canvas.uploads
                    for frame in range(20):
                        pg.event.pump();game.cam=game.prev_cam=camera+min(3,frame/6)
                        game.draw(1,present=False)
                        if frame==0:pg.image.save(game.capture(),output/f'{level}-{name}.png')
                    observations.append(dict(level=level,scene=name,new_texture_uploads=game.native_canvas.uploads-baseline))
                baseline=game.native_canvas.uploads
                with patch('pygame.image.load',side_effect=AssertionError('late image load')),\
                     patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')):
                    for camera in (*range(0,end+1,37),*range(end,0,-41)):
                        game.native_canvas.begin();game.hollywood_art.background(game.canvas,camera+.375,level)
                assert game.native_canvas.uploads==baseline,'Late texture upload during full pan'
                assert geometry==[vars(p).copy() for p in game.platforms]
                assert progress==(game.score,game.lives,game.energy.value)
            if motion:
                import imageio_ffmpeg
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                    str(output/'opening-parallax.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                try:
                    for frame in range(360):
                        pg.event.pump();camera=10500+1500*math.sin(math.tau*frame/360)
                        game.native_canvas.begin();game.hollywood_art.background(game.canvas,camera,19)
                        writer.stdin.write(pg.image.tobytes(game.capture(),'RGB'))
                    writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                    if writer.returncode:raise RuntimeError(errors)
                finally:
                    if writer.poll() is None:writer.kill();writer.wait()
                assert game.native_canvas.uploads==baseline,'Late texture upload during opening motion'
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                        frames=len(observations)*20,scenes=observations,
                        geometry_unchanged=True,progress_unchanged=True,
                        opening_motion_frames=360 if motion else 0,
                        scope='Scenery and geometry preservation only; no combat simulation.')
            (output/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and all(not row['new_texture_uploads'] for row in observations)
        finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true')
    parser.add_argument('--finale-only',action='store_true');parser.add_argument('--supports',action='store_true')
    parser.add_argument('--studios-only',action='store_true');parser.add_argument('--opening-motion',action='store_true')
    parser.add_argument('--output',type=Path,default=ROOT/'output/studios-18-19')
    args=parser.parse_args()
    if args.studios_only:preview_studios(args.output,args.opening_motion)
    else:preview(args.native_check,args.finale_only,args.supports)
