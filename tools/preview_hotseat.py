"""Render local multiplayer screens using isolated sample runs."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true');args=parser.parse_args()
    with tempfile.TemporaryDirectory(dir=ROOT/'output',prefix='hotseat-preview-') as directory:
        path=Path(directory)
        game=Game(not args.gpu,fullscreen=False,settings_path=path/'settings.json',saves_path=path/'saves',highscores_path=path/'scores.json')
        try:
            game.set_language('fr');game.start_players(2)
            captures=[]
            for page in ('players','handoff','play'):
                game.enter_menu(page) if page!='play' else game.resume_from_menu()
                game.draw(1,present=False);captures.append(game.capture())
            game.score=1200;game.lives=2;game.deaths=1;game.finish_death()
            assert game.hotseat.active==1 and game.score==0
            game.resume_from_menu();game.draw(1,present=False);captures.append(game.capture())
            before=game.native_canvas.uploads
            for _ in range(3):game.draw(1,present=False)
            assert game.native_canvas.uploads==before
            board=pg.Surface((1920,1080))
            for index,capture in enumerate(captures):
                board.blit(pg.transform.smoothscale(capture,(960,540)),(index%2*960,index//2*540))
            pg.image.save(board,ROOT/'output/hotseat-overview.png')
            print(json.dumps(dict(gpu=game.native_canvas.gpu,independent_runs=True,repeated_uploads=game.native_canvas.uploads-before)))
        finally:game.close()
