"""Native GPU head-follow preview with private game data; no combat claim."""
import sys,json,tempfile,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
ROOT=Path(__file__).resolve().parents[1]

def main():
    import pygame as pg
    import imageio_ffmpeg
    from jumpingjack.main import Game,Hero,STEP
    out=ROOT/'output/lohengrin/head-follow-v1';out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-lohengrin-head-') as directory:
        private=Path(directory)
        game=Game(False,fullscreen=False,settings_path=private/'settings.json',saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            game.new_game();game.start_level(12);game.state='play';game.enter_sobek();game.sound_on=False
            boss=game.sobek;boss.state='idle'
            game.draw(1,present=False);game.native_canvas.preload(list(game.native_canvas.primitives.values()))
            baseline=game.native_canvas.uploads;samples=[]
            target=out/'head-follow.mp4'
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
                '-s','960x540','-r','60','-i','-','-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(target)],
                stdin=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            sites=[('floor',300,650),('ledge-1',230,525),('ledge-2',180,385),('ledge-3',140,245),('behind',1100,650)]
            try:
                for guard in ('low','high'):
                    boss.guard=boss.guard_next=guard
                    for label,x,y in sites:
                        game.hero=Hero(x,y);game.hero.grounded=True
                        for frame in range(90):
                            pg.event.pump()
                            for _ in range(2):
                                game.time+=STEP;boss.clock+=STEP;boss.update_head(STEP,game.hero)
                            boss.state='summon' if guard=='high' else 'idle';boss.timer=frame/60
                            game.draw(1,present=False)
                            if frame==89:
                                pg.image.save(game.capture(),out/f'{guard}-{label}.png')
                                samples.append(dict(guard=guard,site=label,pitch=boss._head_pitch))
                            writer.stdin.write(pg.image.tobytes(pg.transform.smoothscale(game.capture(),(960,540)),'RGB'))
            finally:
                writer.stdin.close();errors=writer.stderr.read();code=writer.wait()
            if code:raise RuntimeError(errors.decode(errors='replace'))
            report=dict(renderer=game.presentation.renderer,gpu=game.native_canvas.gpu,frames=900,
                        new_texture_uploads=game.native_canvas.uploads-baseline,samples=samples,video=str(target),
                        scope='Controlled normal Game rendering, both guards and invocation; not combat balance.')
            (out/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
        finally:game.close()

if __name__=='__main__':main()
