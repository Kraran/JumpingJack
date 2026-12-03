"""Capture all four deity props and check stable native GPU scrolling."""
import argparse
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game,Hero


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true');args=parser.parse_args()
    game=Game(not args.gpu,fullscreen=False)
    try:
        names=('athena','zeus','poseidon','apollo');captures=[]
        for level,camera,name in ((5,1500,'athena'),(5,6000,'zeus'),(5,10500,'poseidon'),(6,9100,'apollo')):
            game.start_level(level);game.state='play';game.sound_on=False;game.settings.show_fps=False;game.show_fps=False
            game.cam=game.prev_cam=float(camera);game.hero=Hero(camera+500,620)
            game.draw(1,present=False);capture=game.capture();captures.append(capture)
            pg.image.save(capture,ROOT/f'output/greek-statue-{name}-in-game.png')
        before=game.native_canvas.uploads
        for level,camera in ((5,1500),(5,6000),(5,10500),(6,9100)):
            game.start_level(level);game.state='play';game.cam=game.prev_cam=float(camera);game.hero=Hero(camera+500,620)
            game.draw(1,present=False)
        assert game.native_canvas.uploads==before
        assert pg.image.tobytes(game.capture(),'RGB')==pg.image.tobytes(captures[-1],'RGB')
        board=pg.Surface((1920,1080))
        for index,capture in enumerate(captures):
            board.blit(pg.transform.smoothscale(capture,(960,540)),((index%2)*960,(index//2)*540))
        pg.image.save(board,ROOT/'output/greek-statue-variants-in-game.png')
        report={'gpu':game.native_canvas.gpu,'deities':list(names),'trees':3,'combinations':12,
                'scroll_uploads':game.native_canvas.uploads-before,'return_scroll_identical':True}
        (ROOT/'output/greek-statue-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps(report))
    finally:game.close()
