"""Native GPU audit of long boss flights and real collision explosions."""
from pathlib import Path
import json,sys,tempfile,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
import imageio_ffmpeg
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.sobek import Fireball

ROOT=Path(__file__).resolve().parents[1]

def main():
    out=ROOT/'output/boss-fireballs';out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-fireballs-') as directory:
        private=Path(directory)
        game=Game(False,fullscreen=False,settings_path=private/'settings.json',saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            target=out/'long-flights-and-impacts-v1.mp4'
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo',
                '-pix_fmt','rgb24','-s','960x540','-r','60','-i','-','-an','-c:v','libx264',
                '-crf','18','-pix_fmt','yuv420p',str(target)],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            records=[];uploads=[]
            try:
                for case in ('real-ares-far-ledge','far-left-wall','far-right-wall'):
                    game.new_game();game.start_level(8);game.state='play';game.enter_sobek();game.sound_on=False
                    boss=game.sobek
                    if case=='real-ares-far-ledge':
                        boss.state='volley';boss.target=[260.,358.];boss.update(STEP,Hero(260,385),1)
                        tracked=boss.bolts[0]
                    else:
                        tracked=Fireball(1040. if case=='far-left-wall' else 80.,300.,-340. if case=='far-left-wall' else 340.,0.)
                        boss.bolts=[tracked]
                    boss.state='idle';boss.guard=boss.guard_next='low';boss.guard_warning=0.;boss.guard_timer=6.
                    game.hero=Hero(600,650);game.hero.grounded=True
                    game.draw(1,present=False);baseline=game.native_canvas.uploads
                    impact_age=None;impact_xy=None;shot=False
                    for _frame in range(240):
                        pg.event.pump()
                        for _ in range(2):
                            boss.timer=0.;game.update(STEP,0,False,False)
                            if not tracked.alive and impact_age is None:
                                assert boss.impacts,'Fireball vanished without a collision explosion'
                                impact_age=tracked.age;impact_xy=(tracked.x,tracked.y)
                        game.draw(1,present=False)
                        writer.stdin.write(pg.image.tobytes(pg.transform.smoothscale(game.capture(),(960,540)),'RGB'))
                        if boss.impacts and boss.impacts[-1][2]>=.14 and not shot:
                            pg.image.save(game.capture(),out/f'{case}-explosion.png');shot=True
                    assert impact_age is not None and impact_age>2.5 and shot
                    uploads.append(game.native_canvas.uploads-baseline)
                    records.append(dict(case=case,impact_age=impact_age,impact=impact_xy,explosion_captured=shot))
            finally:
                writer.stdin.close();errors=writer.stderr.read();code=writer.wait()
            if code:raise RuntimeError(errors.decode(errors='replace'))
            report=dict(renderer=game.presentation.renderer,gpu=game.native_canvas.gpu,frames=720,
                        new_texture_uploads=uploads,flights=records,video=str(target),
                        scope='Controlled normal-game projectile flights and collisions, not combat balance.')
            (out/'gpu-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(json.dumps(report,indent=2),flush=True)
        finally:game.close()

if __name__=='__main__':main()
