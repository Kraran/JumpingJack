"""Isolated level-14 footing, pit and parallax inspection on the real renderer."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
import subprocess
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP


def preview(native=False,label="after"):
    output=ROOT/'output/level14-ground';output.mkdir(exist_ok=True)
    observations=[]
    with tempfile.TemporaryDirectory(prefix='jumpingjack-street-ground-') as directory:
        temporary=Path(directory)
        game=Game(not native,fullscreen=False,settings_path=temporary/'settings.json',
                  saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            for camera,name in ((256,'shops'),(1100,'first-pit'),(4500,'maintenance'),
                                (6900,'viaduct'),(10300,'late-pit'),(13120,'last-block')):
                game.new_game();game.start_level(14);game.state='play';game.sound_on=False
                floor=next(p for p in game.platforms if p.ground and p.x+p.w>camera+180 and p.x<camera+1100)
                x=max(floor.x+80,min(camera+800,floor.x+floor.w-100))
                game.hero=Hero(x,620);game.hero.grounded=True;game.invuln=100
                game.cam=game.prev_cam=camera
                game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                uploads=game.native_canvas.uploads
                for frame in range(1 if label=="before" else 90):
                    for event in pg.event.get():
                        if event.type==pg.QUIT or event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE:raise KeyboardInterrupt()
                    for _ in range(2):game.time+=STEP;game.update(STEP,0,False,False)
                    game.cam=game.prev_cam=camera+frame*.25
                    protection=game.invuln;game.invuln=0
                    try:game.draw(.5,present=native)
                    finally:game.invuln=protection
                    if frame==0:pg.image.save(game.capture(),output/f'{label}-{name}.png')
                row=dict(scene=name,deaths=game.deaths,new_texture_uploads=game.native_canvas.uploads-uploads)
                observations.append(row);print(row,flush=True)
            # The visible foundation must move by exactly the foreground camera delta.
            floor=game.platforms[0];images=[]
            for camera in (100,110):
                game.native_canvas.begin();game.new_york_art.platform(game.canvas,floor,camera,14)
                images.append(game.capture())
            anchored=pg.image.tobytes(images[0].subsurface((15,930,1800,150)),'RGB')==pg.image.tobytes(images[1].subsurface((0,930,1800,150)),'RGB')
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,frames=6 if label=="before" else 540,
                        floor_phase_anchored=anchored,scenes=observations,
                        scope='Controlled scenery inspection with real physics and enemy protection; unchanged geometry.')
            (ROOT/'output/level14-ground-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            assert anchored and all(not r['deaths'] and not r['new_texture_uploads'] for r in observations),report
            if native:assert game.native_canvas.gpu
        finally:game.close()


def preview_authored(output,motion=False):
    """Inspect all authored blocks/pits and compare adjacent-level GPU pixels."""
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    baseline=ROOT/'output/street-14-baseline';observations=[];writer=None
    with tempfile.TemporaryDirectory(prefix='jj-street-authored-') as directory:
        temporary=Path(directory)
        game=Game(False,fullscreen=False,settings_path=temporary/'settings.json',
                  saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            game.startup_intro.close(game.native_canvas)
            game.start_level(14);game.state='play';game.sound_on=False
            geometry=[vars(p).copy() for p in game.platforms]
            if (baseline/'geometry.json').exists():
                assert geometry==json.loads((baseline/'geometry.json').read_text()),'Geometry changed'
            progress=(game.score,game.lives,game.energy.value)
            scenes=[(0,'shops'),(2300,'limestone-corner'),(4200,'maintenance'),
                    (8400,'courtyards'),(11300,'last-brick'),(13120,'art-deco-arrival')]
            floors=[p for p in game.platforms if p.ground and p.kind=='city_floor']
            for index,(a,b) in enumerate(zip(floors,floors[1:])):
                scenes.append((max(0,min(13120,(a.x+a.w+b.x)/2-640)),f'pit-{index:02}'))
            for camera,name in scenes:
                floor=min(floors,key=lambda p:abs(p.x+p.w/2-(camera+600)))
                x=max(floor.x+40,min(floor.x+floor.w-40,camera+600))
                game.hero=Hero(x,620);game.hero.grounded=True
                game.cam=game.prev_cam=camera;game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                uploads=game.native_canvas.uploads
                with patch('pygame.image.load',side_effect=AssertionError('late image')),\
                     patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')):
                    for frame in range(20):
                        pg.event.pump();game.cam=game.prev_cam=camera+min(4,frame/5)
                        game.elapsed=game.previous_elapsed=frame/60
                        game.draw(1,present=False)
                        if frame==0:pg.image.save(game.capture(),output/f'{name}.png')
                observations.append(dict(scene=name,new_texture_uploads=game.native_canvas.uploads-uploads))
            uploads=game.native_canvas.uploads
            with patch('pygame.image.load',side_effect=AssertionError('late image')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')):
                for camera in (*range(0,13121,37),*range(13120,-1,-41),13120):
                    game.native_canvas.begin();game.background(camera+.375)
            assert game.native_canvas.uploads==uploads
            assert geometry==[vars(p) for p in game.platforms]
            assert progress==(game.score,game.lives,game.energy.value)
            if motion:
                import imageio_ffmpeg
                import math
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                    str(output/'street-parallax.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                for anchor in (700,4200,8400,12600):
                    for frame in range(240):
                        pg.event.pump();camera=anchor+400*math.sin(math.tau*frame/240)
                        game.native_canvas.begin();game.new_york_art.background(game.canvas,camera,14,
                                                                               animation_time=frame/60)
                        writer.stdin.write(pg.image.tobytes(game.native_canvas.capture(),'RGB'))
                writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                if writer.returncode:raise RuntimeError(errors)
                assert game.native_canvas.uploads==uploads
            # Compare the same native backgrounds from before this integration.
            comparisons=[]
            for row in json.loads((baseline/'scenes.json').read_text()):
                if row['level']==14:continue
                level=row['level'];camera=row['camera']
                game.new_game();game.start_level(level);game.state='play'
                game.previous_elapsed=game.elapsed=0;game.render_alpha=1
                game.cam=game.prev_cam=camera if level!=16 else 0
                game.cam_y=game.prev_cam_y=camera if level==16 else 0
                game.native_canvas.begin();game.background(game.cam)
                image=game.native_canvas.capture();original=pg.image.load(baseline/row['file'])
                identical=pg.image.tobytes(image,'RGB')==pg.image.tobytes(original,'RGB')
                comparisons.append(dict(scene=row['file'],identical=identical));assert identical,row
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                        frames=len(scenes)*20,scenes=observations,motion_frames=960 if motion else 0,
                        adjacent_levels=comparisons,geometry_unchanged=True,progress_unchanged=True,
                        scope='Controlled scenery rendering only; no combat or balance claims.')
            (output/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and all(not row['new_texture_uploads'] for row in observations)
        finally:
            if writer is not None and writer.poll() is None:writer.kill();writer.wait()
            game.close()


def preview_lamps(output):
    """Record native lamp cycles and prove windows/walls remain pixel-stable."""
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    import imageio_ffmpeg
    writers=[]
    with tempfile.TemporaryDirectory(prefix='jj-street-lamps-') as directory:
        temporary=Path(directory)
        game=Game(False,fullscreen=False,settings_path=temporary/'settings.json',
                  saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            game.startup_intro.close(game.native_canvas);game.start_level(14);game.state='play'
            art=game.new_york_art;street=art.street_scenery
            geometry=[vars(p).copy() for p in game.platforms]
            progress=(game.score,game.lives,game.energy.value)
            for name,size in (('lamps',(1920,1080)),('lamps-closeup',(960,540))):
                writers.append(subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s',f'{size[0]}x{size[1]}','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
                    str(output/f'{name}.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)))
            uploads=game.native_canvas.uploads;observations=[]
            # Keep the existing smoke still during pixel comparisons so only
            # the requested lamp animation contributes to measured differences.
            smoke_draw=art.chimney_smoke.draw
            def static_smoke(native,camera,_time,left=0,right=1920):
                smoke_draw(native,camera,.5,left,right)
            with patch.object(art.chimney_smoke,'draw',side_effect=static_smoke),\
                 patch('pygame.image.load',side_effect=AssertionError('late image')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')):
                for camera,name,crop in ((0,'shops',(300,480,960,540)),
                                         (4200,'maintenance',(760,350,960,540)),
                                         (8400,'courtyards',(480,380,960,540)),
                                         (13120,'art-deco',(960,330,960,540))):
                    pictures=[]
                    for frame in range(288):
                        pg.event.pump();game.native_canvas.begin()
                        art.background(game.canvas,camera,14,animation_time=frame/60)
                        picture=game.native_canvas.capture()
                        writers[0].stdin.write(pg.image.tobytes(picture,'RGB'))
                        writers[1].stdin.write(pg.image.tobytes(picture.subsurface(crop),'RGB'))
                        if frame in (0,72,144):
                            pictures.append(picture.copy());pg.image.save(picture,output/f'{name}-{frame:03}.png')
                    changed=pg.image.tobytes(pictures[0],'RGB')!=pg.image.tobytes(pictures[1],'RGB')
                    rectangles=[];offset=round(camera*1.5*.48)
                    for _name,lights,x,y in street.lights:
                        rectangles.extend(area.move(x-offset,y) for area in lights.areas)
                    gate_left=round((14200-camera)*1.5)-art.gateway.get_width()//2
                    rectangles.extend(area.move(gate_left,930-art.gateway_threshold) for area in street.gateway_lights.areas)
                    for picture in pictures:
                        for area in rectangles:pg.draw.rect(picture,(0,0,0),area)
                    stable=all(pg.image.tobytes(pictures[0],'RGB')==pg.image.tobytes(p,'RGB') for p in pictures[1:])
                    observations.append(dict(scene=name,lamps_animated=changed,windows_and_walls_stable=stable))
                    assert changed and stable,observations[-1]
            for writer in writers:
                writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                if writer.returncode:raise RuntimeError(errors)
            assert game.native_canvas.uploads==uploads
            assert geometry==[vars(p) for p in game.platforms]
            assert progress==(game.score,game.lives,game.energy.value)
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                        frames=1152,new_texture_uploads=game.native_canvas.uploads-uploads,scenes=observations,
                        geometry_unchanged=True,progress_unchanged=True,
                        scope='Native background render; smoke clock fixed to isolate lamps; no combat simulation.')
            (output/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
        finally:
            for writer in writers:
                if writer.poll() is None:writer.kill();writer.wait()
            game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true')
    parser.add_argument("--label",choices=("before","after"),default="after")
    parser.add_argument('--authored',action='store_true');parser.add_argument('--output',type=Path,
                        default=ROOT/'output/street-14-final')
    parser.add_argument('--motion',action='store_true')
    parser.add_argument('--lamps-motion',action='store_true')
    args=parser.parse_args()
    if args.lamps_motion:preview_lamps(args.output)
    elif args.authored:preview_authored(args.output,args.motion)
    else:preview(args.native_check,args.label)
