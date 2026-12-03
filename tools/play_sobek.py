"""Direct unprotected playtest; current settings, saves and High Scores stay private."""
import argparse
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jumpingjack.main import Game


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--cycle',type=int,default=1)
    parser.add_argument('--level',type=int,choices=(4,8,12,16,20),default=4)
    args=parser.parse_args()
    if args.cycle<1:parser.error('Le cycle doit être positif.')
    with tempfile.TemporaryDirectory(prefix='jj-sobek-play-') as directory:
        private=Path(directory)
        game=Game(False,fullscreen=False,settings_path=private/'settings.json',saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            game.new_game();game.start_level(args.level);game.cycle=args.cycle
            game.state='play';game.enter_sobek();game.run()
        finally:game.close()


if __name__=='__main__':main()
