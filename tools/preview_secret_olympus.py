"""Real GPU Olympus views and parallax sweep; this is not a combat pilot."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP


def verify_water(g,output):
    import numpy as np
    water=g.secret_olympus_art.water;camera=5000;offset=round(camera*1.5*.48)
    report={};uploads=g.native_canvas.uploads
    for name,patches in (('waterfall',water.waterfalls),('pool',(water.pool,))):
        samples=[];allowed=pg.Surface((1920,1080),pg.SRCALPHA)
        for item in patches:allowed.blit(item.mask,(item.x-offset,item.y))
        with patch.object(water,'draw'),patch.object(g.secret_olympus_art.braziers,'draw'):
            g.native_canvas.begin();g.secret_olympus_art.background(g.native_canvas,camera,0)
            background=pg.surfarray.array3d(g.capture()).copy()
        for moment in (0.,.4,.8,6.4):
            g.native_canvas.begin()
            with patch.object(water,'draw'),patch.object(g.secret_olympus_art.braziers,'draw'):
                g.secret_olympus_art.background(g.native_canvas,camera,moment)
            for item in patches:item.draw(g.native_canvas,offset,moment)
            sample=pg.surfarray.array3d(g.capture()).copy();samples.append(sample)
            pg.image.save(g.capture(),output/f'{name}-{moment}.png')
            changed=np.any(sample!=background,axis=2)
            assert not np.any(changed & (pg.surfarray.array_alpha(allowed)==0)),name
        count=int(np.count_nonzero(np.any(samples[0]!=samples[1],axis=2)))
        assert count>100 and np.array_equal(samples[0],samples[-1]),(name,count)
        report[name]=dict(changed_pixels=count,loop_exact=True,outside_water=0)
    # Same interpolated level clock in play, pause and after a rewind.
    g.elapsed=1.5;g.previous_elapsed=1.3;g.render_alpha=.5
    for state in ('play','pause'):
        g.state=state
        with patch.object(water,'draw',wraps=water.draw) as draw:
            g.background(camera);assert abs(draw.call_args.args[2]-1.4)<1e-8
    g.state='play'
    assert g.native_canvas.uploads==uploads
    report.update(pause_clock_correct=True,new_texture_uploads=0)
    fire=g.secret_olympus_art.braziers;allowed=pg.Surface((1920,1080),pg.SRCALPHA)
    for x,y in fire.positions:pg.draw.rect(allowed,(255,255,255),(x-offset,y,*fire.size))
    samples=[]
    for moment in (0.,.4,.8,6.4):
        g.native_canvas.begin()
        with patch.object(fire,'draw'):g.secret_olympus_art.background(g.native_canvas,camera,0.)
        background=pg.surfarray.array3d(g.capture()).copy()
        fire.draw(g.native_canvas,camera,moment)
        sample=pg.surfarray.array3d(g.capture()).copy();samples.append(sample)
        changed=np.any(sample!=background,axis=2)
        assert not np.any(changed & (pg.surfarray.array_alpha(allowed)==0))
        pg.image.save(g.capture(),output/f'braziers-{moment}.png')
    count=int(np.count_nonzero(np.any(samples[0]!=samples[1],axis=2)))
    assert count>100 and np.array_equal(samples[0],samples[-1]),count
    g.elapsed=1.5;g.previous_elapsed=1.3;g.render_alpha=.5
    for state in ('play','pause'):
        g.state=state
        with patch.object(fire,'draw',wraps=fire.draw) as draw:
            g.background(camera);assert abs(draw.call_args.args[2]-1.4)<1e-8
    g.state='play'
    report['braziers']=dict(changed_pixels=count,loop_exact=True,outside_fire=0,pause_clock_correct=True)
    assert g.native_canvas.uploads==uploads
    return report


def verify_balconies(g):
    from jumpingjack.secret_olympus_level import LEDGES
    from jumpingjack.rendering import pixel
    from unittest.mock import Mock
    art=g.secret_olympus_art;report=[]
    actual=sorted((p.x,p.y,p.w) for p in g.platforms if not p.ground)
    assert actual==sorted(LEDGES),'Walking geometry changed'
    for width in sorted(art.ledges):
        image=art.ledges[width];anchor=art.ledge_offsets[width];walk_width=round(width*1.5)
        # An exact opaque top, no implicit walkable decorative side overhang.
        assert all(image.get_at((x,0)).a==(255 if anchor<=x<anchor+walk_width else 0)
                   for x in range(image.get_width()))
        platform=next(p for p in g.platforms if not p.ground and p.w==width)
        positions=[]
        for camera in (platform.x-200.125,platform.x-180.625):
            native=Mock();art.platform(native,platform,camera)
            args=native.blit.call_args.args
            assert args[0] is image and args[1]==(pixel((platform.x-camera)*1.5)-anchor,pixel(platform.y*1.5))
            positions.append(args[1][0])
        report.append(dict(width=width,walking_pixels=walk_width,top_y=0,
                           slab_and_rock_one_image=True,camera_positions=positions))
    return report


def preview(output,motion=False,banks=False,water=False,balconies=False):
    output=Path(output);output.mkdir(parents=True,exist_ok=True);writer=None
    with tempfile.TemporaryDirectory(prefix='jj-olympus-gpu-') as directory:
        root=Path(directory);g=Game(False,fullscreen=False,settings_path=root/'settings.json',
                                  saves_path=root/'saves',highscores_path=root/'scores.json')
        try:
            g.startup_intro.close(g.native_canvas);g.start_level(8);g.state='play';g.sound_on=False
            g.cam_y=g.prev_cam_y=-180;g.cam=g.prev_cam=10000
            g.hero=Hero(10550,0);g.hero.grounded=True
            g.draw(1,present=False);uploads=g.native_canvas.uploads
            for tick in range(90):
                g.update(STEP,0,False,tick==0)
                if g.in_secret_olympus:break
            assert g.in_secret_olympus
            with patch('pygame.image.load',side_effect=AssertionError('late image')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')):
                g.draw(1,present=False)
            entry_uploads=g.native_canvas.uploads-uploads
            pg.image.save(g.capture(),output/'arrival.png')
            water_report=verify_water(g,output) if water else None
            balcony_report=verify_balconies(g) if balconies else None
            scenes=(('A-cloud-stairways',100,650,620),('A-medallion',2250,2820,190),
                    ('B-gardens',4650,5560,620),('B-colonnade',6500,7050,350),
                    ('C-palace',10400,11200,490),('C-final-terrace',11900,12500,620))
            if balconies:scenes+=(('C-last-high-platform',11200,11870,190),)
            if banks:
                from jumpingjack.secret_olympus_level import FLOORS
                scenes=tuple((f'gap-{index+1:02}',end-500,end-160,620)
                             for index,(_start,end) in enumerate(FLOORS[:-1]))
            for name,camera,x,y in scenes:
                g.cam=g.prev_cam=camera;g.hero=Hero(x,y);g.hero.grounded=True
                g.elapsed=g.previous_elapsed=2.;g.draw(1,present=False)
                pg.image.save(g.capture(),output/f'{name}.png')
            # Warm primitive caches used by this controlled scene once, then
            # forbid image decoding and scaling throughout the scrolling pass.
            g.native_canvas.preload(list(g.native_canvas.primitives.values()))
            uploads=g.native_canvas.uploads
            with patch('pygame.image.load',side_effect=AssertionError('late image')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')):
                for camera in range(0,11921,19):
                    pg.event.pump();g.native_canvas.begin()
                    g.secret_olympus_art.background(g.native_canvas,camera+.375)
                    for platform in g.platforms:g.secret_olympus_art.platform(g.native_canvas,platform,camera+.375)
                if motion:
                    import imageio_ffmpeg
                    writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                        '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                        '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                        str(output/'olympus-parallax.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                    for anchor in ((5000,) if water else (2250,6500,11200) if balconies else (400,4900,10600)):
                        for frame in range(384 if water else 180):
                            pg.event.pump();camera=anchor+frame*3
                            if water:camera=anchor
                            g.cam=g.prev_cam=camera;g.hero=Hero(camera+520,620);g.hero.grounded=True
                            g.elapsed=g.previous_elapsed=frame/60;g.draw(1,present=False)
                            writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
                    writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                    if writer.returncode:raise RuntimeError(errors)
            extra=g.native_canvas.uploads-uploads
            g.leave_secret_excursion();g.draw(1,present=False);pg.image.save(g.capture(),output/'return-08.png')
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,entry_uploads=entry_uploads,
                        sweep_frames=len(range(0,11921,19)),motion_frames=(384 if water else 540) if motion else 0,
                        sweep_uploads=extra,sky_ratio=.065,architecture_with_rock_ratio=.48,gameplay_ratio=1.,
                        water=water_report,balconies=balcony_report,
                        views=[s[0] for s in scenes],scope='Controlled GPU views and scrolling; not combat balance.')
            (output/'verification.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
            assert report['gpu'] and entry_uploads==0 and extra==0
        finally:
            if writer is not None and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'output/secret-olympus-08/gpu')
    parser.add_argument('--motion',action='store_true');parser.add_argument('--banks',action='store_true')
    parser.add_argument('--water',action='store_true')
    parser.add_argument('--balconies',action='store_true')
    args=parser.parse_args();preview(args.output,args.motion,args.banks,args.water,args.balconies)
