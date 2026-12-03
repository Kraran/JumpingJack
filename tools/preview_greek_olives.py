"""Capture the three native scenery tiles and verify a stable return scroll."""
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
        game.start_level(5);game.state='play';game.sound_on=False
        captures=[]
        for index,camera in enumerate((0,4500,9000)):
            game.cam=game.prev_cam=float(camera);game.hero=Hero(camera+220,620)
            game.draw(1,present=False)
            capture=game.capture();captures.append(capture)
            pg.image.save(capture,ROOT/f'output/greek-olive-{index+1}-in-game.png')
        before=game.native_canvas.uploads
        for camera in (8950,8800,4500,0,4500,9000):
            game.cam=game.prev_cam=float(camera);game.hero=Hero(camera+220,620)
            game.draw(1,present=False)
        assert game.native_canvas.uploads==before
        assert pg.image.tobytes(game.capture(),'RGB')==pg.image.tobytes(captures[-1],'RGB')
        report={'renderer':game.native_canvas.gpu,'variants':3,'scroll_uploads':game.native_canvas.uploads-before,
                'return_scroll_identical':True,'sizes':[list(im.get_size()) for im in captures]}
        (ROOT/'output/greek-olive-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps(report))
    finally:game.close()
