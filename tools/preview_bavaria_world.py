"""Controlled Acropolis/World 3 shots, isolated from player saves and scores."""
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
from jumpingjack.campaign import CONFIGS,TOWERS,TERRACED


def preview(native=False,video=False):
    output=ROOT/'output';writer=None;observations=[]
    with tempfile.TemporaryDirectory(prefix='jumpingjack-bavaria-') as directory:
        temporary=Path(directory)
        game=Game(not native,fullscreen=False,settings_path=temporary/'settings.json',
                  saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            if video:
                import imageio_ffmpeg
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                    str(output/'bavaria-world-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            scenes=((8,2150,'acropolis-portico'),(8,13100,'acropolis-terraces'),
                    (9,400,'forest'),(9,4200,'torrent'),(9,6500,'beech'),(10,13000,'gateway'),
                    (11,6700,'royal-halls'),(11,13000,'tower-door'),
                    (12,None,'tower-base'),(12,22,'tower-gallery'),(12,31,'tower-middle'),
                    (12,80,'tower-upper'),(12,91,'tower-summit'))
            for level,start,name in scenes:
                game.new_game();game.start_level(level);game.state='play';game.sound_on=False
                config=CONFIGS[level];tower=TOWERS.get(level);route=[];index=0;centering=True
                if tower:
                    route=tower.route_platforms(game.platforms)
                    point=tower.START if start is None else (route[start].x+route[start].w/2,route[start].y)
                    game.hero=Hero(*point);index=0 if start is None else start+1
                    game.cam_y=game.prev_cam_y=tower.camera_target(game.hero.y)
                else:
                    game.hero=Hero(start,config.floor_height(start))
                    game.cam=game.prev_cam=max(0,min(config.LENGTH-VIEW_W,start-480))
                    if level in TERRACED:game.cam_y=game.prev_cam_y=config.floor_height(start)-620
                game.hero.grounded=True;game.invuln=100
                game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                uploads=game.native_canvas.uploads
                for frame in range(180):
                    for event in pg.event.get():
                        if event.type==pg.QUIT or event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE:raise KeyboardInterrupt('Preview cancelled')
                    for _ in range(2):
                        hero=game.hero;axis=1;jump=False
                        if tower:
                            target=route[min(index,len(route)-1)]
                            source=tower.START[0] if index==0 else route[index-1].x+route[index-1].w/2
                            if centering:
                                error=source-(hero.x+hero.vx*abs(hero.vx)/4800)
                                axis=1 if error>2 else -1 if error<-2 else 0
                                if abs(hero.x-source)<4 and abs(hero.vx)<8 and hero.recovery<=0:
                                    centering=False;jump=True
                            if not centering:
                                error=target.x+target.w/2-(hero.x+hero.vx*abs(hero.vx)/3500)
                                axis=1 if error>2 else -1 if error<-2 else 0
                                if not jump and hero.grounded and abs(hero.y-target.y)<1:
                                    index+=1;centering=True
                        game.time+=STEP;game.update(STEP,axis,False,jump)
                    # Show a solid hero while retaining the preview's enemy protection.
                    protection=game.invuln;game.invuln=0
                    try:game.draw(.5,present=native)
                    finally:game.invuln=protection
                    if frame==100:pg.image.save(game.capture(),output/f'bavaria-{name}.png')
                    if writer:writer.stdin.write(pg.image.tobytes(game.capture(),'RGB'))
                observations.append(dict(level=level,scene=name,deaths=game.deaths,
                    new_texture_uploads=game.native_canvas.uploads-uploads,
                    camera=[round(game.cam,2),round(game.cam_y,2)],
                    hero=[round(game.hero.x,2),round(game.hero.y,2)]))
                print(observations[-1],flush=True)
            if writer:
                writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                        frames=180*len(scenes),resident_textures=len(game.native_canvas.textures),
                        scope='Controlled shots with real physics and enemy protection; not complete combat replays.',
                        levels=observations)
            (output/'bavaria-world-render-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            assert all(not scene['deaths'] and not scene['new_texture_uploads'] for scene in observations),report
            if native:assert game.native_canvas.gpu,'GPU renderer unavailable'
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            game.close()


def preview_forest(output,motion=False):
    """All authored banks, pits and bridge approaches, without a combat pilot."""
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    observations=[]
    with tempfile.TemporaryDirectory(prefix='jj-forest-09-') as directory:
        private=Path(directory)
        game=Game(False,fullscreen=False,settings_path=private/'settings.json',
                  saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            game.startup_intro.close(game.native_canvas)
            game.new_game();game.start_level(9);game.state='play';game.sound_on=False
            geometry=[vars(p).copy() for p in game.platforms]
            progress=(game.score,game.lives,game.energy.value)
            end=CONFIGS[9].LENGTH-VIEW_W
            views=[(0,'woodland'),(2400,'grove-edge'),(4155,'bridge-clearing'),
                   (6500,'limestone-transition'),(end,'heights'),
                   (3300,'bridge-left-approach'),(5010,'bridge-right-approach')]
            for name,x,_y,w,_h,numerator in game.bavaria_art.forest.landmarks:
                camera=max(0,min(end,(x+w/2-960)/(1.5*numerator/25)))
                views.append((camera,name))
            floors=[p for p in game.platforms if p.ground]
            for index,(a,b) in enumerate(zip(floors,floors[1:])):
                if b.x>a.x+a.w:
                    views.append((max(0,min(end,(a.x+a.w+b.x)/2-640)),f'pit-{index:02}'))
            for camera,name in views:
                support=min(floors,key=lambda p:abs(p.x+p.w/2-(camera+480)))
                x=max(support.x+40,min(support.x+support.w-40,camera+480))
                game.hero=Hero(x,support.y);game.hero.grounded=True
                game.cam=game.prev_cam=camera;game.previous_elapsed=game.elapsed=6
                game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                baseline=game.native_canvas.uploads
                for frame in range(20):
                    pg.event.pump();game.cam=game.prev_cam=min(end,camera+frame/6)
                    game.previous_elapsed=game.elapsed=6+frame/60
                    game.draw(1,present=False)
                    if frame==0:pg.image.save(game.capture(),output/f'{name}.png')
                observations.append(dict(scene=name,new_texture_uploads=game.native_canvas.uploads-baseline))
            baseline=game.native_canvas.uploads
            with patch('pygame.image.load',side_effect=AssertionError('late image load')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')):
                for camera in (*range(0,end+1,31),*range(end,0,-37)):
                    game.native_canvas.begin();game.bavaria_art.background(game.canvas,camera+.375,9)
            assert game.native_canvas.uploads==baseline,'Late texture upload during full pan'
            if motion:
                import imageio_ffmpeg
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                    str(output/'bridge-and-banks.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                try:
                    game.hero=Hero(4600,620);game.hero.grounded=True
                    for frame in range(360):
                        pg.event.pump();game.cam=game.prev_cam=4155+1200*math.sin(math.tau*frame/360)
                        game.previous_elapsed=game.elapsed=6+frame/60;game.draw(1,present=False)
                        writer.stdin.write(pg.image.tobytes(game.capture(),'RGB'))
                    writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                    if writer.returncode:raise RuntimeError(errors)
                finally:
                    if writer.poll() is None:writer.kill();writer.wait()
                assert game.native_canvas.uploads==baseline,'Late texture upload during bridge motion'
            assert geometry==[vars(p).copy() for p in game.platforms]
            assert progress==(game.score,game.lives,game.energy.value)
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                        frames=len(views)*20,scenes=observations,
                        geometry_unchanged=True,progress_unchanged=True,
                        bridge_motion_frames=360 if motion else 0,
                        scope='Rendering and camera motion only; no combat simulation.')
            (output/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and all(not row['new_texture_uploads'] for row in observations)
        finally:game.close()


def preview_scenery_motion(output,wind=False,lamps=False,birds=False,bird_parallax_check=False):
    """Native GPU scenery animation, with a matching close crop."""
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    import imageio_ffmpeg
    writers=[]
    with tempfile.TemporaryDirectory(prefix='jj-drain-water-') as directory:
        private=Path(directory)
        game=Game(False,fullscreen=False,settings_path=private/'settings.json',
                  saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            game.startup_intro.close(game.native_canvas)
            game.new_game();game.start_level(10);game.state='play';game.sound_on=False
            water=game.bavaria_art.castle_route.drain_water
            center=sum(x+w/2 for _atlas,x,_y,w,_h,_delay in water.outlets)/2
            camera=4400 if birds else 13120 if lamps else 0 if wind else max(0,(center-960)/.72)
            floor=560 if birds else 440 if lamps else 620
            game.hero=Hero(camera+480,floor);game.hero.grounded=True
            game.cam=game.prev_cam=camera;game.cam_y=game.prev_cam_y=floor-620
            if lamps:
                art=game.bavaria_art
                bounds=art.castle_route.lights.areas[0].unionall(art.castle_route.lights.areas)
                cx=round((art.gate_left-camera)*1.5)+bounds.centerx
                cy=round(620*1.5)-art.gateway.get_height()+8+bounds.centery
                light_crop=(max(0,min(960,cx-480)),max(0,min(480,cy-300)),960,600)
            geometry=[vars(p).copy() for p in game.platforms]
            progress=(game.score,game.lives,game.energy.value)
            game.draw(1,present=False)
            game.native_canvas.preload(list(game.native_canvas.primitives.values()))
            uploads=game.native_canvas.uploads
            prefix='sky-birds' if birds else 'gate-lights' if lamps else 'loose-leaves' if wind else 'drain-water'
            for name,size in ((f'{prefix}.mp4','1920x1080'),(f'{prefix}-closeup.mp4','960x600' if wind or lamps else '960x300')):
                writers.append(subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s',size,'-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(output/name)],
                    stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)))
            with patch('pygame.image.load',side_effect=AssertionError('late image load')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')),\
                 patch('pygame.Surface',side_effect=AssertionError('late surface')):
                for frame in range(1152 if wind else 960 if birds and bird_parallax_check else 480):
                    pg.event.pump()
                    if birds:
                        if bird_parallax_check:
                            # Separate camera and flight for the diagnostic.
                            game.cam=game.prev_cam=camera if frame<480 else camera+600*math.sin(math.tau*(frame-480)/480)
                            crop=(250 if frame<480 else 0,170,960,300)
                        else:
                            game.cam=game.prev_cam=camera+420*math.sin(math.tau*frame/480)
                            crop=(100,170,960,300)
                    elif lamps:
                        game.cam=game.prev_cam=camera
                        crop=light_crop
                    elif wind:
                        zone,local=divmod(frame,384)
                        game.cam=game.prev_cam=(0,4400,8800)[zone]
                        floor=CONFIGS[10].floor_height(game.cam+480)
                        game.cam_y=game.prev_cam_y=floor-620
                        game.hero=Hero(game.cam+480,floor);game.hero.grounded=True
                        crop=((100,270,960,600),(650,300,960,600),(700,200,960,600))[zone]
                    else:
                        game.cam=game.prev_cam=camera+120*math.sin(math.tau*frame/480)
                        crop=(480,690,960,300)
                    game.previous_elapsed=game.elapsed=8. if birds and bird_parallax_check and frame>=480 else frame/60
                    game.draw(1,present=False);shot=game.capture()
                    writers[0].stdin.write(pg.image.tobytes(shot,'RGB'))
                    writers[1].stdin.write(pg.image.tobytes(shot.subsurface(crop),'RGB'))
                    if wind and local in (0,96,192):pg.image.save(shot,output/f'leaves-{zone}-{local:03}.png')
                    elif birds and frame in (0,240,480,600,840):pg.image.save(shot,output/f'bird-{frame:03}.png')
                    elif not wind and not birds and frame in (0,24,48):pg.image.save(shot,output/f'{"light" if lamps else "water"}-{frame:03}.png')
            for writer in writers:
                writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                if writer.returncode:raise RuntimeError(errors)
            assert geometry==[vars(p).copy() for p in game.platforms]
            assert progress==(game.score,game.lives,game.energy.value)
            assert game.native_canvas.uploads==uploads,'Late texture upload'
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                frames=1152 if wind else 960 if birds and bird_parallax_check else 480,new_texture_uploads=game.native_canvas.uploads-uploads,
                camera=camera,outlets=len(water.outlets),geometry_unchanged=True,progress_unchanged=True,
                lamps=4 if lamps else 0,
                birds=5 if birds else 0,
                bird_parallax=game.bavaria_art.castle_route.birds.ratio if birds else None,
                bird_parallax_check=bool(birds and bird_parallax_check),
                scope='Scenery animation only, no combat simulation.')
            (output/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True);assert report['gpu']
        finally:
            for writer in writers:
                if writer.poll() is None:writer.kill();writer.wait()
            game.close()


def verify_approach_grounding(game,output):
    """Track opaque points under each structure as the background moves."""
    from jumpingjack.rendering import pixel
    route=game.bavaria_art.castle_route;rows=[]
    cameras={'retaining-wall':(1200,1240),'terrace-garden':(4400,4440),
             'service-courtyard':(8800,8840),'entrance':(12600,12640)}
    landmarks={name:(x,y,n) for name,x,y,_w,_h,n in route.landmarks}
    for name,pair in cameras.items():
        _image,profile,walkline,margin=route.supports[name]
        frames=[];origins=[]
        for camera in pair:
            vertical=CONFIGS[10].floor_height(camera+480)-620
            game.native_canvas.begin()
            game.bavaria_art.background(game.canvas,camera,10,vertical)
            frames.append(game.capture())
            if name=='entrance':
                origins.append((pixel((game.bavaria_art.gate_left-camera)*1.5)-route.gate_offset-margin,
                                pixel((440-vertical)*1.5)-route.entrance_top))
            else:
                x,y,n=landmarks[name]
                origins.append((x-margin-pixel(camera*1.5*n/25),y))
        checked=0;changed=0
        for x in range(0,len(profile),19):
            for y in (profile[x]+5,walkline-2,walkline+24):
                positions=[(left+x+margin,top+y) for left,top in origins]
                if all(0<=px<1920 and 0<=py<1080 for px,py in positions):
                    checked+=1
                    changed+=frames[0].get_at(positions[0])!=frames[1].get_at(positions[1])
        rows.append(dict(structure=name,tracked_points=checked,drifting_points=changed))
    (Path(output)/'grounded-motion.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
    assert all(row['tracked_points'] and not row['drifting_points'] for row in rows),rows
    return rows


def preview_approach(output,motion=False):
    """Inspect every authored stage, floor step and pit using the real GPU."""
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    observations=[]
    with tempfile.TemporaryDirectory(prefix='jj-approach-10-') as directory:
        private=Path(directory)
        game=Game(False,fullscreen=False,settings_path=private/'settings.json',
                  saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            game.startup_intro.close(game.native_canvas)
            game.new_game();game.start_level(10);game.state='play';game.sound_on=False
            geometry=[vars(p).copy() for p in game.platforms]
            before=ROOT/'output/castle-approach-10-baseline/geometry.json'
            if before.exists():assert geometry==json.loads(before.read_text(encoding='utf-8'))
            progress=(game.score,game.lives,game.energy.value)
            end=CONFIGS[10].LENGTH-VIEW_W
            views=[(0,'start'),(1200,'retaining-wall'),(4400,'terrace-garden'),
                   (8800,'service-courtyard'),(11300,'curtain-wall'),(end,'gateway')]
            views.extend((camera,f'late-join-{camera}') for camera in
                         (9600,10400,11200,12000,12600,13000))
            floors=[p for p in game.platforms if p.ground]
            for index,(a,b) in enumerate(zip(floors,floors[1:])):
                views.append((max(0,min(end,(a.x+a.w+b.x)/2-640)),f'pit-{index:02}'))
            for camera,name in views:
                support=min(floors,key=lambda p:abs(p.x+p.w/2-(camera+480)))
                x=max(support.x+40,min(support.x+support.w-40,camera+480))
                game.hero=Hero(x,support.y);game.hero.grounded=True
                game.cam=game.prev_cam=camera
                game.cam_y=game.prev_cam_y=CONFIGS[10].floor_height(x)-620
                game.previous_elapsed=game.elapsed=6
                game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                uploads=game.native_canvas.uploads
                for frame in range(20):
                    pg.event.pump();game.cam=game.prev_cam=min(end,camera+frame/6)
                    game.draw(1,present=False)
                    if frame==0:pg.image.save(game.capture(),output/f'{name}.png')
                observations.append(dict(scene=name,camera=camera,new_texture_uploads=game.native_canvas.uploads-uploads))
            uploads=game.native_canvas.uploads
            with patch('pygame.image.load',side_effect=AssertionError('late image load')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')),\
                 patch('pygame.transform.flip',side_effect=AssertionError('late flip')),\
                 patch('pygame.Surface',side_effect=AssertionError('late surface')):
                for camera in (*range(0,end+1,31),*range(end,0,-37)):
                    game.native_canvas.begin()
                    game.bavaria_art.background(game.canvas,camera+.375,10,CONFIGS[10].floor_height(camera+480)-620)
            assert game.native_canvas.uploads==uploads,'Late texture upload during full pan'
            verify_approach_grounding(game,output)
            if motion:
                import imageio_ffmpeg
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                    str(output/'approach-parallax.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                try:
                    for frame in range(1320):
                        pg.event.pump()
                        if frame<600:camera=end*(1-math.cos(math.tau*frame/600))/2
                        else:
                            zone,local=divmod(frame-600,240)
                            a,b=((8450,9150),(11300,12000),(12500,end))[zone]
                            camera=a+(b-a)*(1-math.cos(math.tau*local/240))/2
                        floor=CONFIGS[10].floor_height(camera+480)
                        game.hero=Hero(camera+480,floor);game.hero.grounded=True
                        game.cam=game.prev_cam=camera;game.cam_y=game.prev_cam_y=floor-620
                        game.draw(1,present=False)
                        writer.stdin.write(pg.image.tobytes(game.capture(),'RGB'))
                    writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                    if writer.returncode:raise RuntimeError(errors)
                finally:
                    if writer.poll() is None:writer.kill();writer.wait()
            assert game.native_canvas.uploads==uploads,'Late texture upload during motion'
            assert geometry==[vars(p).copy() for p in game.platforms]
            assert progress==(game.score,game.lives,game.energy.value)
            preservation=[]
            baseline=ROOT/'output/castle-approach-10-baseline'
            if (baseline/'scenes.json').exists():
                for scene in json.loads((baseline/'scenes.json').read_text(encoding='utf-8')):
                    level,camera,vertical=scene['level'],scene['camera'],scene['vertical']
                    game.new_game();game.start_level(level);game.state='play';game.sound_on=False
                    game.cam=game.prev_cam=camera;game.cam_y=game.prev_cam_y=vertical
                    game.elapsed=game.previous_elapsed=6
                    game.hero=Hero(camera+450,620 if level!=12 else vertical+620);game.hero.grounded=True
                    game.draw(1,present=False)
                    expected=pg.image.load(baseline/scene['file'])
                    same=pg.image.tobytes(expected,'RGB')==pg.image.tobytes(game.capture(),'RGB')
                    preservation.append(dict(**scene,pixel_identical=same))
                (output/'preservation.json').write_text(json.dumps(preservation,indent=2),encoding='utf-8')
                assert all(scene['pixel_identical'] for scene in preservation),preservation
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                frames=len(views)*20,motion_frames=1320 if motion else 0,scenes=observations,
                geometry_unchanged=True,progress_unchanged=True,
                scope='Scenery and camera inspection, not combat balancing.')
            (output/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and all(not row['new_texture_uploads'] for row in observations)
        finally:game.close()


def preview_acropolis_ascent(output):
    """Real physics/camera replay with protected enemies; geometry proof only."""
    output=Path(output);output.mkdir(parents=True,exist_ok=True);writer=None
    with tempfile.TemporaryDirectory(prefix='jj-acropolis-ascent-') as directory:
        root=Path(directory);game=Game(False,fullscreen=False,settings_path=root/'settings.json',
                                      saves_path=root/'saves',highscores_path=root/'scores.json')
        try:
            game.startup_intro.close(game.native_canvas);game.start_level(8);game.state='play'
            game.sound_on=False;game.invuln=999;game.energy.value=0
            game.hero=Hero(9820,150);game.hero.grounded=True
            game.cam=game.prev_cam=game.hero.x-512;game.cam_y=game.prev_cam_y=-180
            game.draw(1,present=False);uploads=game.native_canvas.uploads
            import imageio_ffmpeg
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                str(output/'ascent.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            frames=0;glide=False
            def tick(axis=0,pressed=False):
                nonlocal frames,glide
                game.update(STEP,axis,False,pressed);game.time+=STEP;frames+=1
                glide=glide or game.hero.floating
                assert game.state=='play' and not game.hero_death.active
                if frames%2==0:
                    pg.event.pump();game.draw(1,present=False)
                    writer.stdin.write(pg.image.tobytes(game.capture(),'RGB'))
            def until(predicate,axis=0,limit=240):
                for _ in range(limit):
                    if predicate():return
                    tick(axis)
                raise AssertionError('Ascent pilot did not reach the next step')
            def shot(name):
                game.draw(1,present=False);pg.image.save(game.capture(),output/f'{name}.png')
            with patch('pygame.image.load',side_effect=AssertionError('late ascent image')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late ascent scale')):
                shot('approach');until(lambda:game.hero.x>=9840,1)
                tick(1,True);until(lambda:game.hero.x>=10110,1)
                until(lambda:game.hero.grounded)
                for _ in range(40):tick()
                assert abs(game.hero.y-100)<1;shot('first-ledge')
                until(lambda:game.hero.x>=10208,1)
                tick(1,True);until(lambda:game.hero.x>=10460,1)
                until(lambda:game.hero.grounded)
                for _ in range(40):tick()
                assert abs(game.hero.y)<1;shot('upper-ledge')
                tick(0,True);minimum=game.hero.y-game.cam_y;outside=0
                for frame in range(120):
                    tick();minimum=min(minimum,game.hero.y-game.cam_y)
                    outside+=game.hero.y-game.cam_y < -8
                    if frame==59:shot('above-screen')
                assert minimum < -10 and outside>0 and not glide
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,frames=frames,
                        minimum_feet_screen=minimum,fully_above_screen_seconds=outside*STEP,
                        initial_energy=0,glide_used=glide,deaths=game.deaths,
                        new_texture_uploads=game.native_canvas.uploads-uploads,
                        scope='Protected enemy replay: real jumps and camera, not combat balancing. No secret destination yet.')
            (output/'verification.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
            assert report['gpu']
        finally:
            if writer is not None and writer.poll() is None:writer.kill();writer.wait()
            game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true')
    parser.add_argument('--video',action='store_true')
    parser.add_argument('--forest-only',action='store_true');parser.add_argument('--bridge-motion',action='store_true')
    parser.add_argument('--approach-only',action='store_true');parser.add_argument('--approach-motion',action='store_true')
    parser.add_argument('--drain-motion',action='store_true')
    parser.add_argument('--leaves-motion',action='store_true')
    parser.add_argument('--gate-lights-motion',action='store_true')
    parser.add_argument('--sky-birds-motion',action='store_true')
    parser.add_argument('--bird-parallax-check',action='store_true')
    parser.add_argument('--output',type=Path,default=ROOT/'output/forest-09')
    parser.add_argument('--acropolis-ascent',action='store_true')
    args=parser.parse_args()
    if args.acropolis_ascent:preview_acropolis_ascent(args.output)
    elif args.sky_birds_motion or args.bird_parallax_check:
        preview_scenery_motion(args.output,birds=True,bird_parallax_check=args.bird_parallax_check)
    elif args.gate_lights_motion:preview_scenery_motion(args.output,lamps=True)
    elif args.leaves_motion:preview_scenery_motion(args.output,wind=True)
    elif args.drain_motion:preview_scenery_motion(args.output)
    elif args.approach_only:preview_approach(args.output,args.approach_motion)
    elif args.forest_only:preview_forest(args.output,args.bridge_motion)
    else:preview(args.native_check,args.video)
