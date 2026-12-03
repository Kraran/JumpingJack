"""Real GPU frames, independent physics audit and unprotected combat pilot."""
import sys,os,json,tempfile,argparse,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))

def gpu(game,out,flames_only=False,chest_only=False,dais_only=False,high_flame=False):
    import pygame as pg
    import imageio_ffmpeg
    from jumpingjack.main import Hero,STEP
    from jumpingjack.pyroclaste import FLAME_WARNING,FLAME_DURATION
    game.new_game();game.start_level(20);game.state='play';game.enter_sobek();game.sound_on=False;game.cheats=['INVI'];game.invuln=0
    b=game.sobek;game.draw(1,present=False)
    game.native_canvas.preload(list(game.native_canvas.primitives.values()));baseline=game.native_canvas.uploads
    video=out/('flames-v4.mp4' if flames_only else 'pyroclaste-gpu-v1.mp4');writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r','60','-i','-','-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(video)],stdin=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    snapshots={0:'low',90:'high',210:'morph',300:'aim',390:'flame',510:'scorpions',650:'inferno'}
    if flames_only:snapshots={0:'front',90:'flame-1',180:'flame-2',270:'flame-3'}
    if chest_only:snapshots={0:'guard-low',90:'guard-moving',180:'guard-high'}
    if dais_only:snapshots={0:'left-outside',90:'left-supported',180:'right-supported',270:'right-outside'}
    if high_flame:snapshots={30:'high-up',102:'high-mid-up',174:'high-level',246:'high-mid-down',318:'high-down'}
    total=360 if flames_only or chest_only or dais_only or high_flame else 900
    try:
        for i in range(total):
            pg.event.pump();b.clock+=1/60;b.state='idle';b.guard=b.guard_next='low';b.guard_warning=0;b.timer=0;b.head_pitch=0
            if high_flame:
                b.state='volley';b.timer=1.;b.guard=b.guard_next='high';b.head_pitch=(-36,-18,0,18,36)[min(4,i//72)]
                game.hero=Hero(220,525);game.hero.grounded=True
            elif dais_only:
                sites=(700.,750.,1180.,1205.)
                game.hero=Hero(sites[min(3,i//90)],550);game.hero.grounded=True
                for _ in range(60):game.hero.update(STEP,0,False,False,game.collision_platforms(),allow_glide=False)
            elif chest_only:
                b.state='aim';b.timer=1.6
                if i>=120:b.guard=b.guard_next='high'
                elif i>=60:b.guard_next='high';b.guard_warning=.3-(i-60)/60*.3
            elif flames_only:
                b.state='volley';b.timer=min(1.35,.2+i/60);b.head_pitch=24
                game.hero=Hero(220,525);game.hero.grounded=True
            elif 90<=i<180:b.guard=b.guard_next='high'
            elif 180<=i<270:
                t=(i-180)/89;b.guard_next='high';b.guard_warning=.3-t*.3 if t<1 else .000001
            elif 270<=i<420:
                b.state='aim' if i<360 else 'volley';b.timer=(i-270)/90*FLAME_WARNING if i<360 else (i-360)/60*FLAME_DURATION
                b.head_pitch=24*min(1,(i-270)/75)
                game.hero=Hero(220,525);game.hero.grounded=True
            elif 420<=i<570:
                if b.scorpions[0] is None:
                    b.spawn_x=900;b.scorpions[0]=b.create_scorpion(0);b.spawn_x=1130;b.scorpions[1]=b.create_scorpion(1)
                b.state='summon';b.timer=(i-420)/75*2
                b.update_scorpions(1/60,game.hero,game.collision_platforms(),False)
            elif i>=570:b.hp=0;b.scorpions=[None,None];b.scorpion_bolts=[];b.state='defeat';b.timer=(i-570)/60
            game.draw(1,present=False)
            if i in snapshots:pg.image.save(game.capture(),out/f'{snapshots[i]}.png')
            writer.stdin.write(pg.image.tobytes(pg.transform.smoothscale(game.capture(),(960,540)),'RGB'))
    finally:writer.stdin.close();errors=writer.stderr.read();code=writer.wait()
    if code:raise RuntimeError(errors.decode(errors='replace'))
    return dict(renderer=game.presentation.renderer,gpu=game.native_canvas.gpu,frames=total,new_texture_uploads=game.native_canvas.uploads-baseline,video=str(video),scope='Controlled placements / INVI: visual and rendering verification only, not combat balance.')

def main():
    p=argparse.ArgumentParser();p.add_argument('--gpu',action='store_true');p.add_argument('--combat',action='store_true');p.add_argument('--flames-only',action='store_true');p.add_argument('--chest-only',action='store_true');p.add_argument('--dais-only',action='store_true');p.add_argument('--high-flame',action='store_true');p.add_argument('--output',type=Path);args=p.parse_args()
    if not args.gpu:os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
    from jumpingjack.main import Game
    from verify_sobek import geometry,combat
    out=args.output or ROOT/'output/pyroclaste/whole-poses-v3';out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-pyro-verify-') as d:
        private=Path(d);game=Game(not args.gpu,fullscreen=False,settings_path=private/'settings',saves_path=private/'saves',highscores_path=private/'scores')
        try:
            from jumpingjack.pyroclaste import Pyroclaste
            report=gpu(game,out,args.flames_only,args.chest_only,args.dais_only,args.high_flame) if args.gpu else dict(geometry=geometry(Pyroclaste.arena_platforms))
            if args.combat:
                report['seed']=20201202;report['combat']=[]
                for cycle in (1,2,3):
                    game.rng.seed(report['seed']);report['combat'].append(combat(game,cycle,20))
            (out/('gpu-validation.json' if args.gpu else 'gameplay-validation.json')).write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2),flush=True)
        finally:game.close()

if __name__=='__main__':main()
