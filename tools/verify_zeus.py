"""Secret boss checks: real entry, separate combat pilot and GPU previews."""
import argparse,json,sys,tempfile,subprocess
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP
from tools.verify_sobek import geometry,combat


def setup(g):
    g.rng.seed(17)
    g.enter_secret_olympus();g.enter_secret_zeus()


def preview(output):
    import imageio_ffmpeg
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-zeus-gpu-') as directory:
        root=Path(directory);g=Game(False,fullscreen=False,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
        writer=None
        try:
            g.startup_intro.close(g.native_canvas);g.new_game();g.start_level(8);g.state='play';g.sound_on=False
            g.enter_secret_olympus();g.hero=Hero(11870,190);g.hero.grounded=True
            g.cam=g.prev_cam=11358.;g.energy.value=0;g.invuln=99
            g.draw(1,present=False);pg.image.save(g.capture(),output/'entry-platform.png')
            uploads=g.native_canvas.uploads;entry_frames=0
            for tick in range(100):
                g.time+=STEP;g.update(STEP,0,False,tick==0);entry_frames+=1
                if g.in_secret_zeus:break
            assert g.in_secret_zeus
            g.draw(1,present=False);entry_uploads=g.native_canvas.uploads-uploads
            pg.image.save(g.capture(),output/'arrival.png')
            for guard in ('low','high'):
                g.sobek.state='idle';g.sobek.guard=g.sobek.guard_next=guard;g.sobek.guard_warning=0
                g.hero=Hero(330,525);g.hero.grounded=True;g.invuln=99;g.time=0
                g.draw(1,present=False);pg.image.save(g.capture(),output/f'guard-{guard}.png')
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo',
                '-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-an','-c:v','libx264',
                '-preset','veryfast','-crf','20','-pix_fmt','yuv420p',str(output/'zeus-demo.mp4')],
                stdin=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            g.native_canvas.preload(list(g.native_canvas.primitives.values()));uploads=g.native_canvas.uploads
            with patch('pygame.image.load',side_effect=AssertionError('late image')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')):
                for stage in ('guard-up','guard-down','lightning','summon','defeat'):
                    b=g.sobek;b.guard='high' if stage=='guard-down' else 'low';b.guard_next=b.guard
                    b.guard_warning=0.;b.guard_timer=6.;b.timer=0.;b.bolts.clear();b.minion=None
                    if stage.startswith('guard-'):
                        b.state='idle';b.guard_next='low' if stage=='guard-down' else 'high';b.guard_warning=.3
                    else:b.state={'lightning':'aim','summon':'summon','defeat':'defeat'}[stage]
                    if stage=='summon':b.spawn_x=1120
                    if stage=='defeat':b.hp=0
                    for frame in range(150):
                        pg.event.pump();g.time+=1/60;g.invuln=99
                        for _ in range(2):g.update(STEP,0,False,False)
                        g.draw(1,present=False)
                        if frame in (20,70,120):pg.image.save(g.capture(),output/f'{stage}-{frame:03}.png')
                        writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
                lives=g.lives
                for _ in range(100):
                    g.update(STEP,0,False,False)
                    if not g.in_secret_zeus:break
                assert g.in_secret_olympus and g.sobek is None and g.lives==lives+1
                g.draw(1,present=False);pg.image.save(g.capture(),output/'return-plus-one-life.png')
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,entry_frames=entry_frames,
                        entry_texture_uploads=entry_uploads,animation_frames=750,
                        animation_texture_uploads=g.native_canvas.uploads-uploads,life_awarded_once=True,
                        returned_to_olympus=True,scope='Protected controlled GPU preview, not combat balance.')
            (output/'verification.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
            assert report['gpu'] and entry_uploads==0 and report['animation_texture_uploads']==0
        finally:
            if writer is not None and writer.poll() is None:writer.kill();writer.wait()
            g.close()


def pilot(output):
    with tempfile.TemporaryDirectory(prefix='jj-zeus-combat-') as directory:
        root=Path(directory);g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
        try:
            results=[]
            for cycle in (1,2,3):
                r=combat(g,cycle,8,setup=setup,finished=lambda game:not game.in_secret_zeus)
                r['returned_to_olympus']=g.in_secret_olympus and not g.in_secret_zeus
                results.append(r);print(r,flush=True)
            (output/'combat.json').write_text(json.dumps(results,indent=2))
            assert all(r['returned_to_olympus'] for r in results)
        finally:g.close()


def preview_head(output):
    """Controlled head/guard GPU review, with private player files."""
    import imageio_ffmpeg
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-zeus-head-') as directory:
        root=Path(directory);g=Game(False,fullscreen=False,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
        writer=None
        try:
            g.startup_intro.close(g.native_canvas);g.new_game();g.start_level(8);g.state='play'
            setup(g);g.sound_on=False;boss=g.sobek;boss.state='idle';samples=[];frames=0
            g.draw(1,present=False);g.native_canvas.preload(list(g.native_canvas.primitives.values()))
            baseline=g.native_canvas.uploads
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo',
                '-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-an','-vf','scale=960:540',
                '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',str(output/'head-follow.mp4')],
                stdin=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            def frame():
                nonlocal frames
                pg.event.pump()
                for _ in range(2):g.time+=STEP;boss.clock+=STEP;boss.update_head(STEP,g.hero)
                g.draw(1,present=False);writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'));frames+=1
            with patch('pygame.image.load',side_effect=AssertionError('late image')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')),\
                 patch('pygame.transform.rotate',side_effect=AssertionError('late rotation')):
                for guard in ('low','high'):
                    boss.guard=boss.guard_next=guard;boss.guard_warning=0
                    for label,x,y in (('floor',300,650),('ledge-1',230,525),('ledge-2',180,385),
                                      ('ledge-3',140,245),('behind',1100,650)):
                        g.hero=Hero(x,y);g.hero.grounded=True
                        for _ in range(90):frame()
                        pg.image.save(g.capture(),output/f'{guard}-{label}.png')
                        samples.append(dict(guard=guard,site=label,pitch=boss._head_pitch))
                g.hero=Hero(300,650);g.hero.grounded=True
                for guard in ('low','high'):
                    boss.guard=guard;boss.guard_next='high' if guard=='low' else 'low'
                    for tick in range(90):
                        boss.guard_warning=max(0.,.3-tick/60)
                        if tick>=18:boss.guard=boss.guard_next
                        frame()
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=frames,
                        new_texture_uploads=g.native_canvas.uploads-baseline,samples=samples,
                        scope='Controlled head and guard preview, not combat balance.')
            assert report['gpu'] and report['new_texture_uploads']==0
            assert all(sample['pitch']<.01 for sample in samples if sample['site']=='behind')
            (output/'verification.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
        finally:
            if writer is not None and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true');parser.add_argument('--combat',action='store_true');parser.add_argument('--head',action='store_true')
    args=parser.parse_args();output=ROOT/'output/zeus';output.mkdir(exist_ok=True)
    (output/'geometry.json').write_text(json.dumps(geometry(),indent=2))
    if args.gpu:preview(output/'gpu')
    if args.combat:pilot(output)
    if args.head:preview_head(output/'head-follow')
