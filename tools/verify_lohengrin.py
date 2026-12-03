"""Private physical audit, unprotected pilot and native Swan Knight captures."""
from pathlib import Path
import argparse,json,sys,tempfile,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
ROOT=Path(__file__).resolve().parents[1]

def gpu(game,out):
    import pygame as pg
    import imageio_ffmpeg
    from jumpingjack.main import Hero,STEP
    game.new_game();game.start_level(12);game.state='play';game.enter_sobek();game.sound_on=False
    boss=game.sobek
    game.draw(1,present=False);game.native_canvas.preload(list(game.native_canvas.primitives.values()));baseline=game.native_canvas.uploads
    for frame in range(720):
        pg.event.pump();game.time+=STEP;boss.clock+=STEP;boss.hp=12
        boss.guard=boss.guard_next='high' if frame//120%2 else 'low';boss.guard_warning=0.
        boss.state='idle';boss.timer=0.
        if 240<=frame<360:
            boss.guard='low';boss.guard_next='high';boss.guard_warning=.3-(frame-240)/120*.3
        elif 360<=frame<600:
            boss.state='summon';boss.timer=(frame%120)/60
        elif frame>=600:
            boss.state='defeat';boss.hp=0;boss.timer=(frame-600)/120*3
        game.draw(1,present=False)
        if frame in (0,120,300,450,570,660):pg.image.save(game.capture(),out/f'pose-{frame:03}.png')
    pose_uploads=game.native_canvas.uploads-baseline
    game.new_game();game.start_level(12);game.state='play';game.enter_sobek();game.sound_on=False
    game.cheats=['INVI'];game.invuln=0
    target=out/'lohengrin-invocations-v1.mp4'
    writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
        '-s','960x540','-r','60','-i','-','-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(target)],
        stdin=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    game.draw(1,present=False);baseline=game.native_canvas.uploads;captured=set()
    try:
        for frame in range(1800):
            pg.event.pump()
            if frame in (600,1080,1500):
                x,y={600:(230,525),1080:(180,385),1500:(140,245)}[frame]
                game.hero=Hero(x,y);game.hero.grounded=True
            for _ in range(2):game.time+=STEP;game.update(STEP,0,False,False)
            boss=game.sobek
            game.draw(1,present=False)
            if boss.state=='summon' and boss.timer>1.5 and boss.pending_kind not in captured:
                pg.image.save(game.capture(),out/f'invoke-{boss.pending_kind}.png');captured.add(boss.pending_kind)
            if boss.vulture is not None and boss.minion is not None and 'both' not in captured:
                pg.image.save(game.capture(),out/'both-minions.png');captured.add('both')
            if boss.vulture is not None and boss.vulture.state=='dive' and 'dive' not in captured:
                pg.image.save(game.capture(),out/'vulture-dive.png');captured.add('dive')
            writer.stdin.write(pg.image.tobytes(pg.transform.smoothscale(game.capture(),(960,540)),'RGB'))
    finally:
        writer.stdin.close();errors=writer.stderr.read();code=writer.wait()
    if code:raise RuntimeError(errors.decode(errors='replace'))
    return dict(renderer=game.presentation.renderer,gpu=game.native_canvas.gpu,pose_frames=720,pose_new_texture_uploads=pose_uploads,
                video_frames=1800,video_new_texture_uploads=game.native_canvas.uploads-baseline,captures=sorted(captured),video=str(target),
                scope='Controlled protected render demonstration; not combat balance.')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true');parser.add_argument('--combat',action='store_true')
    args=parser.parse_args()
    if not args.gpu:
        import os
        os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
    from jumpingjack.main import Game
    from verify_sobek import geometry,combat
    out=ROOT/'output/lohengrin';out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-lohengrin-') as directory:
        private=Path(directory)
        game=Game(not args.gpu,fullscreen=False,settings_path=private/'settings.json',saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            report=gpu(game,out) if args.gpu else dict(geometry=geometry())
            if args.combat:report['combat']=[combat(game,cycle,12) for cycle in (1,2,3)]
            path=out/('gpu-validation.json' if args.gpu else 'gameplay-validation.json')
            path.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2),flush=True)
        finally:game.close()

if __name__=='__main__':main()
