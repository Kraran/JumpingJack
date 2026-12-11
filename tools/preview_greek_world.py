"""Campaign footage for all four Greek levels, with native GPU validation."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))  # dossier du jeu
import argparse
import json
import subprocess
import tempfile
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP,VIEW_W
from jumpingjack.greece_levels import LEVELS
from jumpingjack.gpu_render import SCALE


def preview(native=False,video=False):
    output=ROOT/'output';output.mkdir(exist_ok=True)
    writer=None
    with tempfile.TemporaryDirectory(prefix='jumpingjack-world2-') as directory:
        temporary=Path(directory)
        game=Game(not native,fullscreen=False,settings_path=temporary/'settings.json',saves_path=temporary/'saves',
                  highscores_path=temporary/'scores.json')
        try:
            if video:
                import imageio_ffmpeg
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                    str(output/'greece-world-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            observations=[]
            for level_id,start in ((5,600),(6,7000),(7,6250),(8,13000)):
                config=LEVELS[level_id];game.start_level(level_id);game.state='play';game.sound_on=False
                game.hero=Hero(start,config.floor_height(start));game.hero.grounded=True
                game.cam=game.prev_cam=max(0,min(config.LENGTH-VIEW_W,start-480))
                if level_id==8:game.cam_y=game.prev_cam_y=config.floor_height(start)-620
                game.invuln=100
                game.draw(1,present=False)
                # Include shadow rounding variants before measuring texture uploads.
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                uploads=game.native_canvas.uploads
                for frame in range(180):
                    for event in pg.event.get():
                        if event.type==pg.QUIT:raise KeyboardInterrupt('Preview cancelled')
                    for _ in range(2):
                        h=game.hero
                        support=next((p for p in game.platforms if p.ground and p.kind!='greek_ceiling'
                                      and abs(h.y-p.y)<1 and p.x<=h.x<=p.x+p.w),None)
                        jump=bool(h.grounded and support and h.x>support.x+support.w-65)
                        game.time+=STEP;game.update(STEP,1,False,jump)
                    protection=game.invuln;game.invuln=0
                    try:game.draw(.5,present=native)
                    finally:game.invuln=protection
                    if frame==100:pg.image.save(game.capture(),output/f'greece-level{level_id:02}.png')
                    if writer:writer.stdin.write(pg.image.tobytes(game.capture(),'RGB'))
                new_uploads=game.native_canvas.uploads-uploads
                observations.append({'level':level_id,'title':config.TITLE,'platforms':len(game.platforms),
                    'crystals':len(game.gems),'deaths':game.deaths,'new_texture_uploads':new_uploads})
            if writer:
                writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                if writer.returncode:raise RuntimeError(errors)
            report={'gpu':game.native_canvas.gpu,'renderer':game.presentation.renderer,'frames':720,
                    'resident_textures':len(game.native_canvas.textures),
                    'scope':'Controlled gameplay shots with enemy protection; not a full combat replay.',
                    'levels':observations}
            (output/'greece-world-render-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps(report,ensure_ascii=False,indent=2))
            assert all(not o['deaths'] and not o['new_texture_uploads'] for o in observations),report
            if native:assert game.native_canvas.gpu,'GPU renderer unavailable'
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            game.close()


def scenery_preview(native=False,output=None,levels=(5,6,8)):
    """Static real-game captures and full pans, independent of combat balance."""
    output=Path(output) if output else ROOT/'output/greek-outdoors-review'
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-greek-scenery-') as directory:
        folder=Path(directory)
        game=Game(not native,fullscreen=False,settings_path=folder/'settings.json',
                  saves_path=folder/'saves',highscores_path=folder/'scores.json')
        try:
            if native:assert game.native_canvas.gpu
            game.startup_intro.close(game.native_canvas)
            game.new_game();reports=[]
            for level in levels:
                game.start_level(level);game.state='play';game.time=3.
                config=LEVELS[level];end=config.LENGTH-VIEW_W
                geometry=[(p.x,p.y,p.w,p.h,p.kind,p.spiked) for p in game.platforms]
                progress=(game.elapsed,game.score,game.lives,game.energy.value)
                game.draw(1,present=False);uploads=game.native_canvas.uploads
                cameras=tuple(round(end*f/8) for f in range(9))
                # Also frame every pit, rather than relying on evenly spaced
                # views to expose all scenery supports and terrain seams.
                if level in (5,6,7,8):
                    floors=sorted((p for p in game.platforms if p.ground and p.kind!='greek_ceiling'),key=lambda p:p.x)
                    pits=[(a.x+a.w,b.x) for a,b in zip(floors,floors[1:]) if b.x>a.x+a.w]
                    cameras=tuple(sorted(set(cameras)|{round(max(0,min(end,(a+b)/2-VIEW_W/2))) for a,b in pits}))
                if level==8:cameras=tuple(sorted(set(cameras)|{end-720,end-320}))
                if level==7:
                    layer=game.greece_art.variants[7][1]
                    joints={round((x-960)/(SCALE*layer.numerator/layer.denominator))
                            for _,x in game.greece_art.gallery_scenery.rooms[1:]}
                    cameras=tuple(sorted(set(cameras)|joints))
                with patch('pygame.image.load',side_effect=AssertionError('late image load')),\
                     patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')),\
                     patch('pygame.font.SysFont',side_effect=AssertionError('late font')):
                    for camera in cameras:
                        game.cam=game.prev_cam=camera
                        floors=[p for p in game.platforms if p.ground and p.kind!='greek_ceiling'
                                and p.x<camera+1100 and p.x+p.w>camera+100]
                        support=min(floors,key=lambda p:abs(p.x+p.w/2-(camera+480)))
                        x=max(support.x+40,min(support.x+support.w-40,camera+480))
                        game.hero=Hero(x,support.y);game.hero.grounded=True
                        game.cam_y=game.prev_cam_y=(support.y-620 if level==8 else 0)
                        game.draw(1,present=native)
                        pg.image.save(game.capture(),output/f'level-{level:02}-camera-{camera:05}.png')
                    if level==8:
                        for index,support in enumerate(p for p in game.platforms if not p.ground and p.x>=12900):
                            x=support.x+support.w/2
                            game.hero=Hero(x,support.y);game.hero.grounded=True
                            game.cam=game.prev_cam=max(0,min(end,x-480))
                            game.cam_y=game.prev_cam_y=config.floor_height(x)-620
                            game.draw(1,present=native)
                            pg.image.save(game.capture(),output/f'level-08-final-platform-{index}.png')
                    for camera in (*range(0,end,17),*range(end,0,-23)):
                        game.background(camera+.375)
                assert game.native_canvas.uploads==uploads,'Unexpected texture upload during pan'
                assert geometry==[(p.x,p.y,p.w,p.h,p.kind,p.spiked) for p in game.platforms]
                assert progress==(game.elapsed,game.score,game.lives,game.energy.value)
                landmarks=(game.greece_art.gallery_scenery.rooms if level==7 else game.greece_art.scenery.landmarks[level])
                reports.append(dict(level=level,cameras=cameras,landmarks=landmarks,
                                    new_texture_uploads=0,geometry_unchanged=True,progress_unchanged=True))
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                        temporary_user_data=True,levels=reports,scope='Scenery only; no combat-balance claim')
            (output/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(json.dumps(report),flush=True)
        finally:game.close()


def sea_preview(native=False,output=None,sunlight=False):
    """Record one complete water loop without simulating or saving a game."""
    from jumpingjack.greek_sea import TOP,HEIGHT,PERIOD
    if sunlight:
        from jumpingjack.gallery_sunlight import PERIOD
        TOP,HEIGHT=140,800
    level,camera=(7,13120) if sunlight else (5,4300)
    import imageio_ffmpeg
    output=Path(output) if output else ROOT/'output/greek-sea-review'
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-greek-sea-') as directory:
        folder=Path(directory);writer=None
        game=Game(not native,fullscreen=False,settings_path=folder/'settings.json',
                  saves_path=folder/'saves',highscores_path=folder/'scores.json')
        try:
            if native:assert game.native_canvas.gpu
            game.startup_intro.close(game.native_canvas)
            game.new_game();game.start_level(level);game.state='play'
            game.cam=game.prev_cam=float(camera);game.hero=Hero(camera+480,620);game.hero.grounded=True
            game.draw(1,present=False);uploads=game.native_canvas.uploads
            if native and not sunlight:assert game.native_canvas.texture(game.greece_art.sea.atlas).blend_mode==pg.BLENDMODE_BLEND
            rng=game.rng.getstate();geometry=[vars(p).copy() for p in game.platforms]
            frames=round(PERIOD*60)
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                str(output/('sunlight-loop.mp4' if sunlight else 'sea-loop.mp4'))],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            with patch('pygame.image.load',side_effect=AssertionError('late image load')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')),\
                 patch('pygame.transform.scale',side_effect=AssertionError('late scale')):
                views=[]
                for time in (0,1.17,PERIOD):
                    game.native_canvas.begin()
                    game.greece_art.background(game.canvas,camera,level,time=time)
                    views.append(game.capture())
                assert pg.image.tobytes(views[0],'RGB')==pg.image.tobytes(views[2],'RGB')
                assert pg.image.tobytes(views[0],'RGB')!=pg.image.tobytes(views[1],'RGB')
                for area in ((0,0,1920,TOP),(0,TOP+HEIGHT,1920,1080-TOP-HEIGHT)):
                    assert pg.image.tobytes(views[0].subsurface(area),'RGB')==pg.image.tobytes(views[1].subsurface(area),'RGB')
                for frame in range(frames):
                    for event in pg.event.get():
                        if event.type==pg.QUIT:raise KeyboardInterrupt('Preview cancelled')
                    game.elapsed=game.previous_elapsed=frame/60
                    game.time=frame/60;game.draw(1,present=native)
                    capture=game.capture();writer.stdin.write(pg.image.tobytes(capture,'RGB'))
                    if frame in (0,70):pg.image.save(capture,output/f'frame-{frame:03}.png')
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            assert game.native_canvas.uploads==uploads
            assert rng==game.rng.getstate() and geometry==[vars(p).copy() for p in game.platforms]
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                        frames=frames,period=PERIOD,new_texture_uploads=0,animated_region_only_changes=True,
                        effect='gallery sunlight' if sunlight else 'sea',
                        seamless_loop=True,geometry_unchanged=True,temporary_user_data=True,
                        scope='Rendering only; no combat simulation')
            (output/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(json.dumps(report),flush=True)
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true')
    parser.add_argument('--video',action='store_true')
    parser.add_argument('--scenery-only',action='store_true');parser.add_argument('--output',type=Path)
    parser.add_argument('--level',type=int,choices=(5,6,7,8))
    parser.add_argument('--sea-motion',action='store_true')
    parser.add_argument('--sunlight-motion',action='store_true')
    args=parser.parse_args()
    if args.sunlight_motion:sea_preview(args.native_check,args.output,True)
    elif args.sea_motion:sea_preview(args.native_check,args.output)
    elif args.scenery_only:scenery_preview(args.native_check,args.output,(args.level,) if args.level else (5,6,8))
    else:preview(args.native_check,args.video)
