"""Independent geometry/combat audits and native M-16 visual demonstration."""
import sys,os,json,tempfile,argparse,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
ROOT=Path(__file__).resolve().parents[1]

def gpu(game,out):
    import pygame as pg
    import imageio_ffmpeg
    from jumpingjack.main import Hero,STEP
    from jumpingjack.m16 import LASER_DURATION
    game.new_game();game.start_level(16);game.state='play';game.enter_sobek();game.sound_on=False
    boss=game.sobek;game.draw(1,present=False)
    game.native_canvas.preload(list(game.native_canvas.primitives.values()));baseline=game.native_canvas.uploads
    for frame in range(600):
        pg.event.pump();boss.clock+=STEP;boss.hp=12;boss.state='idle';boss.guard_warning=0.
        boss.guard=boss.guard_next='high' if frame//120%2 else 'low';boss.timer=0.
        if 240<=frame<360:
            boss.guard='low';boss.guard_next='high';boss.guard_warning=.3-(frame-240)/120*.3
        elif 360<=frame<480:boss.state='summon';boss.timer=(frame-360)/120*1.8
        elif frame>=480:boss.state='volley';boss.timer=(frame-480)/120*LASER_DURATION;boss.target=[100+(frame-480)*3.,600.]
        game.draw(1,present=False)
        if frame in (0,120,300,450,500):pg.image.save(game.capture(),out/f'pose-{frame:03}.png')
    pose_uploads=game.native_canvas.uploads-baseline
    game.new_game();game.start_level(16);game.state='play';game.enter_sobek();game.sound_on=False;game.cheats=['INVI'];game.invuln=0
    game.draw(1,present=False);baseline=game.native_canvas.uploads;captured=set();peak=0;worst=0.
    import time
    target=out/'m16-combat-v1.mp4'
    writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
      '-s','960x540','-r','60','-i','-','-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(target)],
      stdin=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    try:
        for frame in range(1800):
            pg.event.pump()
            if frame in (600,1080,1500):
                game.hero=Hero(*{600:(230,525),1080:(180,385),1500:(140,245)}[frame]);game.hero.grounded=True
            start=time.perf_counter()
            for _ in range(2):game.time+=STEP;game.update(STEP,0,False,False)
            worst=max(worst,time.perf_counter()-start)
            boss=game.sobek;peak=max(peak,sum(g is not None and g.alive for g in boss.gyros));game.draw(1,present=False)
            for label,condition in (('synthesis',boss.state=='summon' and boss.timer>1.3),('laser',boss.state=='volley')):
                if condition and label not in captured:pg.image.save(game.capture(),out/f'{label}.png');captured.add(label)
            writer.stdin.write(pg.image.tobytes(pg.transform.smoothscale(game.capture(),(960,540)),'RGB'))
    finally:writer.stdin.close();errors=writer.stderr.read();code=writer.wait()
    if code:raise RuntimeError(errors.decode(errors='replace'))
    video_uploads=game.native_canvas.uploads-baseline
    # Actual running actors, protection only for this rendering/performance check.
    for _ in range(120*60):
        game.time+=STEP;game.update(STEP,0,False,False)
        peak=max(peak,sum(g is not None and g.alive for g in game.sobek.gyros))
        if peak==8:break
    game.draw(1,present=False);pg.image.save(game.capture(),out/'eight-gyrospheres.png')
    update_times=[]
    for _ in range(600):
        start=time.perf_counter();game.time+=STEP;game.update(STEP,0,False,False);update_times.append((time.perf_counter()-start)*1000)
    update_times.sort()
    return dict(renderer=game.presentation.renderer,gpu=game.native_canvas.gpu,pose_frames=600,
      pose_new_texture_uploads=pose_uploads,video_frames=1800,video_new_texture_uploads=video_uploads,
      peak_gyros=peak,worst_pair_update_ms=round(worst*1000,3),captures=sorted(captured),video=str(target),
      eight_gyros_update_ms=dict(mean=round(sum(update_times)/len(update_times),3),p95=round(update_times[569],3),maximum=round(max(update_times),3)),
      scope='INVI and controlled hero placement for visual/performance verification only; not combat balance.')

def main():
    p=argparse.ArgumentParser();p.add_argument('--gpu',action='store_true');p.add_argument('--combat',action='store_true');args=p.parse_args()
    if not args.gpu:os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
    from jumpingjack.main import Game
    from verify_sobek import geometry,combat
    out=ROOT/'output/m16';out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-m16-verify-') as directory:
        private=Path(directory);game=Game(not args.gpu,fullscreen=False,settings_path=private/'settings',saves_path=private/'saves',highscores_path=private/'scores')
        try:
            report=gpu(game,out) if args.gpu else dict(geometry=geometry())
            if args.combat:report['combat']=[combat(game,cycle,16) for cycle in (1,2,3)]
            (out/('gpu-validation.json' if args.gpu else 'gameplay-validation.json')).write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2),flush=True)
        finally:game.close()

if __name__=='__main__':main()
