"""Native secret-level captures; protected rendering is not a combat test."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT
from jumpingjack import secret_cave_level as cave


def preview_entry(output):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-secret-entry-') as directory:
        root=Path(directory);g=Game(False,fullscreen=False,settings_path=root/'settings.json',
                                  saves_path=root/'saves',highscores_path=root/'scores.json')
        try:
            g.startup_intro.close(g.native_canvas);g.start_level(3);g.state='play'
            g.cam=g.prev_cam=2980;g.hero=Hero(3400,620);g.hero.grounded=True
            g.draw(1,present=False)
            lit=pg.surfarray.array3d(g.capture()).astype('int16')
            with patch.object(g.secret_entry_art,'glow'):
                g.draw(1,present=False)
                unlit=pg.surfarray.array3d(g.capture()).astype('int16')
            difference=abs(lit-unlit);light_delta=int(difference.max())
            assert 0<light_delta<50
            uploads=g.native_canvas.uploads
            with patch('pygame.image.load',side_effect=AssertionError('entry late image')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('entry late scale')):
                for frame in range(96):
                    pg.event.pump();g.elapsed=g.previous_elapsed=frame/24;g.draw(1,present=False)
                    if frame in (0,24,48,72):pg.image.save(g.capture(),output/f'glow-{frame}.png')
                g.hero=Hero(3620,625);g.hero.vy=220;g.hero.grounded=False
                sounds=[];original_sound=g.sound
                g.sound=lambda name,*args:sounds.append(name)
                lives,deaths=g.lives,g.deaths
                g.update(1/120,0,False,False)
                assert g.hero_death.kind=='secret_pit'
                for frame in range(120):
                    pg.event.pump();g.update(1/120,0,False,False);g.draw(1,present=False)
                    if frame in (7,17,35):pg.image.save(g.capture(),output/f'descent-{frame}.png')
                    if g.in_secret_cave:break
                assert g.in_secret_cave and (lives,deaths)==(g.lives,g.deaths) and 'pit_death' not in sounds
                g.sound=original_sound;g.leave_secret_cave();g.cam=g.prev_cam=2980
                g.draw(1,present=False);pg.image.save(g.capture(),output/'sealed.png')
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,
                        texture_uploads=g.native_canvas.uploads-uploads,silent_descent=True,
                        light_max_channel_difference=light_delta,
                        lives_preserved=True,sealed=g.secret_entry_sealed,
                        scope='Real GPU entry/return rendering, not a combat balance test.')
            (output/'verification.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
            assert report['gpu'] and report['texture_uploads']==0
        finally:g.close()


def verify_cornices(game):
    from unittest.mock import Mock
    from jumpingjack.rendering import pixel
    art=game.secret_cave_art;styles=('dry','wet','buried');report=[]
    assert sorted((p.x,p.y,p.w) for p in game.platforms if p.kind=='cave_ledge')==sorted(cave.LEDGES)
    for (style,width),image in sorted(art.ledges.items()):
        anchor=art.ledge_offsets[(style,width)];walking=round(width*1.5)
        assert image.get_height()==78
        assert all(image.get_at((x,0)).a==(255 if anchor<=x<anchor+walking else 0)
                   for x in range(image.get_width()))
        report.append(dict(style=style,width=width,walking_pixels=walking,top_y=0,
                           slab_and_rock_one_image=True))
    for p in game.platforms:
        if p.kind!='cave_ledge':continue
        expected=next(style for style,(_name,a,b) in zip(styles,cave.SECTIONS) if a<=p.x<b)
        key=art.ledge_keys[int(p.x)];assert key==(expected,p.w)
        for camera in (p.x-200.125,p.x-180.625):
            native=Mock();art.platform(native,p,camera);args=native.blit.call_args.args
            assert args[0] is art.ledges[key]
            assert args[1]==(pixel((p.x-camera)*1.5)-art.ledge_offsets[key],pixel(p.y*1.5))
    return report


def preview(output,motion=False,arrival=False,sanctuary=False,waterfall=False,lake=False,cornices=False):
    output=Path(output);output.mkdir(parents=True,exist_ok=True);writer=None
    with tempfile.TemporaryDirectory(prefix='jj-secret-preview-') as directory:
        root=Path(directory);game=Game(False,fullscreen=False,settings_path=root/'settings.json',
                                      saves_path=root/'saves',highscores_path=root/'scores.json')
        try:
            game.startup_intro.close(game.native_canvas);game.start_level(3);game.state='play'
            game.draw(1,present=False)
            uploads=game.native_canvas.uploads
            game.enter_secret_cave();game.invuln=0
            with patch('pygame.image.load',side_effect=AssertionError('entry image load')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('entry scale')):
                game.draw(1,present=False)
            entry_uploads=game.native_canvas.uploads-uploads
            cornice_report=verify_cornices(game) if cornices else None
            lake_report=None
            if lake:
                import numpy as np
                water=game.secret_cave_art.lake;uploads=game.native_canvas.uploads;samples=[]
                with patch('pygame.image.load',side_effect=AssertionError('lake late image')),\
                     patch('pygame.transform.smoothscale',side_effect=AssertionError('lake late scale')):
                    for moment in (0.,1.6,3.2,water.PERIOD):
                        game.native_canvas.begin();game.secret_cave_art.background(game.native_canvas,5000,moment)
                        samples.append(pg.surfarray.array3d(game.capture()).copy())
                        pg.image.save(game.capture(),output/f'lake-{moment}.png')
                    game.elapsed=1.5;game.previous_elapsed=1.3;game.render_alpha=.5
                    for state in ('play','pause'):
                        game.state=state
                        with patch.object(water,'draw',wraps=water.draw) as draw:
                            game.background(5000);assert abs(draw.call_args.args[2]-1.4)<1e-8
                    game.state='play'
                changed=np.any(samples[0]!=samples[1],axis=2)
                allowed=pg.Surface((1920,1080),pg.SRCALPHA)
                allowed.blit(water.mask,(water.x-round(5000*1.5*.24),water.y))
                outside=int(np.count_nonzero(changed & (pg.surfarray.array_alpha(allowed)==0)))
                count=int(np.count_nonzero(changed))
                assert count>5000 and outside==0 and np.array_equal(samples[0],samples[-1])
                assert game.native_canvas.uploads==uploads
                lake_report=dict(changed_pixels=count,changed_outside_water=outside,loop_exact=True,
                                 pause_clock_correct=True,new_texture_uploads=0)
            waterfall_report=None
            if waterfall:
                import numpy as np
                from jumpingjack.secret_cave_water import PERIOD
                samples=[];uploads=game.native_canvas.uploads
                with patch('pygame.image.load',side_effect=AssertionError('waterfall late image')),\
                     patch('pygame.transform.smoothscale',side_effect=AssertionError('waterfall late scale')):
                    for moment in (0.,.4,.8,PERIOD):
                        game.native_canvas.begin();game.secret_cave_art.background(game.native_canvas,5000,moment)
                        samples.append(pg.surfarray.array3d(game.capture()).copy())
                        pg.image.save(game.capture(),output/f'waterfall-{moment}.png')
                    game.elapsed=1.5;game.previous_elapsed=1.3;game.render_alpha=.5
                    for state in ('play','pause'):
                        game.state=state
                        with patch.object(game.secret_cave_art.waterfall,'draw',wraps=game.secret_cave_art.waterfall.draw) as draw:
                            game.background(5000)
                            assert abs(draw.call_args.args[2]-1.4)<1e-8
                    game.state='play'
                changed=int(np.count_nonzero(np.any(samples[0]!=samples[1],axis=2)))
                assert changed>100 and np.array_equal(samples[0],samples[-1])
                assert game.native_canvas.uploads==uploads
                waterfall_report=dict(changed_pixels=changed,loop_exact=True,pause_clock_correct=True,
                                      new_texture_uploads=0)
            light_report=None
            if sanctuary:
                import numpy as np
                samples=[];uploads=game.native_canvas.uploads
                with patch('pygame.image.load',side_effect=AssertionError('sanctuary late image')),\
                     patch('pygame.transform.smoothscale',side_effect=AssertionError('sanctuary late scale')):
                    for moment in (0.,2.,4.,0.):
                        game.native_canvas.begin();game.secret_cave_art.background(game.native_canvas,11920,moment)
                        samples.append(pg.surfarray.array3d(game.capture()).copy())
                        if len(samples)<=3:pg.image.save(game.capture(),output/f'sanctuary-light-{int(moment)}.png')
                changed=int(np.count_nonzero(np.any(samples[0]!=samples[1],axis=2)))
                assert changed>500 and np.array_equal(samples[0],samples[-1])
                assert game.native_canvas.uploads==uploads
                light_report=dict(changed_pixels=changed,clock_reversible=True,new_texture_uploads=0)
            arrival_report=None
            if arrival:
                lives=game.lives
                for frame in range(150):
                    pg.event.pump();game.update(1/120,0,False,False);game.draw(1,present=False)
                    if frame in (12,30,50,80,120):
                        pg.image.save(game.capture(),output/f'arrival-{frame}.png')
                assert game.hero.grounded and game.lives==lives
                samples=[]
                uploads=game.native_canvas.uploads
                with patch('pygame.image.load',side_effect=AssertionError('sunlight late image')),\
                     patch('pygame.transform.smoothscale',side_effect=AssertionError('sunlight late scale')):
                    for moment in (0.,2.,4.,0.):
                        game.native_canvas.begin();game.secret_cave_art.background(game.native_canvas,0,moment)
                        samples.append(pg.surfarray.array3d(game.capture()).copy())
                        if len(samples)<=3:pg.image.save(game.capture(),output/f'sunlight-{int(moment)}.png')
                import numpy as np
                changed=int(np.count_nonzero(np.any(samples[0]!=samples[1],axis=2)))
                assert changed>500 and np.array_equal(samples[0],samples[-1])
                assert game.native_canvas.uploads==uploads
                arrival_report=dict(landed=True,lives_preserved=True,light_changed_pixels=changed,
                                    light_clock_reversible=True,new_texture_uploads=0)
            geometry=[vars(p).copy() for p in game.platforms]
            progress=(game.score,game.lives,game.energy.value)
            scenes=[(0,'A-entrance',160,620),(2000,'A-medallion',2820,190),
                    (4300,'B-lake',4800,620),(6500,'B-medallion',7380,190),
                    (8900,'C-sanctuary',9600,620),(10950,'C-medallion',11750,190),
                    (11920,'C-exit',12960,620)]
            if waterfall or lake:scenes.append((5000,'B-waterfall',5550,620))
            for index,(a,b) in enumerate(zip(cave.FLOORS,cave.FLOORS[1:])):
                scenes.append((max(0,(a[1]+b[0])/2-640),f'pit-{index}',a[1]-80,620))
            observations=[]
            for camera,name,x,y in scenes:
                game.cam=game.prev_cam=camera;game.hero=Hero(x,y);game.hero.grounded=True
                game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                uploads=game.native_canvas.uploads
                with patch('pygame.image.load',side_effect=AssertionError('late image')),\
                     patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')):
                    for frame in range(20):
                        pg.event.pump();game.cam=game.prev_cam=camera+min(3,frame/6)
                        game.previous_elapsed=game.elapsed=frame/60;game.draw(1,present=False)
                        if frame==0:pg.image.save(game.capture(),output/f'{name}.png')
                observations.append(dict(scene=name,new_texture_uploads=game.native_canvas.uploads-uploads))
            uploads=game.native_canvas.uploads
            with patch('pygame.image.load',side_effect=AssertionError('late image')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')):
                for camera in (*range(0,11921,33),*range(11920,-1,-39)):
                    game.native_canvas.begin();game.secret_cave_art.background(game.native_canvas,camera+.375)
                    for platform in game.platforms:game.secret_cave_art.platform(game.native_canvas,platform,camera+.375)
            assert game.native_canvas.uploads==uploads
            if motion:
                import imageio_ffmpeg
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                    str(output/'cave-parallax.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                import math
                for anchor in ((2000,6500,10950) if cornices else (800,4800,10000)):
                    for frame in range(240):
                        pg.event.pump();camera=anchor+500*math.sin(math.tau*frame/240)
                        game.cam=game.prev_cam=camera;game.hero=Hero(camera+520,620);game.hero.grounded=True
                        game.elapsed=game.previous_elapsed=frame/60;game.draw(1,present=False)
                        writer.stdin.write(pg.image.tobytes(game.capture(),'RGB'))
                writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                if writer.returncode:raise RuntimeError(errors)
                assert game.native_canvas.uploads==uploads
            assert geometry==[vars(p) for p in game.platforms] and progress==(game.score,game.lives,game.energy.value)
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                        views=observations,frames=len(scenes)*20,motion_frames=720 if motion else 0,
                        first_entry_texture_uploads=entry_uploads,
                        arrival=arrival_report,
                        sanctuary_sunlight=light_report,
                        waterfall=waterfall_report,
                        lake=lake_report,
                        cornices=cornice_report,sweep_frames=len(range(0,11921,33))+len(range(11920,-1,-39)),
                        geometry_unchanged=True,progress_unchanged=True,
                        scope='Controlled renderer captures; no combat simulation or balance claim.')
            (output/'verification.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
            assert report['gpu'] and entry_uploads==0 and all(not row['new_texture_uploads'] for row in observations)
        finally:
            if writer is not None and writer.poll() is None:writer.kill();writer.wait()
            game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'output/secret-cave-03/review')
    parser.add_argument('--motion',action='store_true');parser.add_argument('--entry',action='store_true')
    parser.add_argument('--arrival',action='store_true')
    parser.add_argument('--sanctuary',action='store_true')
    parser.add_argument('--waterfall',action='store_true')
    parser.add_argument('--lake',action='store_true')
    parser.add_argument('--cornices',action='store_true')
    args=parser.parse_args()
    preview_entry(args.output) if args.entry else preview(args.output,args.motion,args.arrival,args.sanctuary,args.waterfall,args.lake,args.cornices)
