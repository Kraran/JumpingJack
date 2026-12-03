"""Verify integrated Ares using the normal Game, with private runtime data."""
from pathlib import Path
import argparse,json,shutil,sys,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.ares import Ares
import verify_sobek

ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output-dir',type=Path,default=ROOT/'output/ares/integrated-v1')
    parser.add_argument('--report',type=Path,default=ROOT/'output/ares-integrated-gpu-validation.json')
    args=parser.parse_args()
    out=args.output_dir;out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-ares-integrated-') as directory:
        private=Path(directory);(private/'output').mkdir();verify_sobek.ROOT=private
        game=Game(False,fullscreen=False,settings_path=private/'settings.json',saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            report=verify_sobek.gpu(game,8,True,True)
            assert type(game) is Game and type(game.sobek) is Ares
            for path in (private/'output/ares').iterdir():
                if path.is_file():shutil.copy2(path,out/path.name)
            report['sword_video']=str(out/Path(report['sword_video']).name)
            game.new_game();game.start_level(8);game.state='play';game.enter_sobek()
            game.sound_on=False;boss=game.sobek;boss.state='idle';boss.guard=boss.guard_next='high'
            baseline=game.native_canvas.uploads
            import pygame as pg
            samples=[]
            for label,x,y in [('floor',180,650),('ledge-1',230,525),('ledge-2',180,385),('ledge-3',140,245),('behind',1100,650)]:
                game.hero=Hero(x,y);game.hero.grounded=True
                for _ in range(120):
                    pg.event.pump();boss.update_head(STEP,game.hero);game.draw(1,present=False)
                pg.image.save(game.capture(),out/f'head-{label}.png')
                samples.append(dict(site=label,pitch=boss._head_pitch))
            report.update(head_frames=600,head_new_texture_uploads=game.native_canvas.uploads-baseline,
                          head_samples=samples,game_class=type(game).__name__,boss_class=type(boss).__name__,
                          scope='Normal Game: native poses, guard transitions, flame/projectile video and head follow. Controlled capture, not combat balance.')
            args.report.write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(json.dumps(report,indent=2),flush=True)
        finally:game.close()

if __name__=='__main__':main()
