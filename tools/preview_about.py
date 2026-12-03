"""Preview the author page without opening its links or touching user data."""
import argparse
from pathlib import Path
import sys
import tempfile
import json
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.loading import LoadingScreen


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true')
    parser.add_argument('--stem',default='about');args=parser.parse_args()
    with tempfile.TemporaryDirectory(dir=ROOT/'output',prefix='about-preview-') as directory:
        path=Path(directory)
        original=LoadingScreen.show
        def observe(loader,canvas,screen,progress,label):
            original(loader,canvas,screen,progress,label)
            if loader.enabled and progress==0:
                pg.image.save(canvas.capture(),ROOT/'output'/f'{args.stem}-loading.png')
        with patch.object(LoadingScreen,'show',observe):
            game=Game(not args.gpu,fullscreen=False,settings_path=path/'settings.json',saves_path=path/'saves',highscores_path=path/'scores.json')
        try:
            game.set_language('fr');game.enter_menu('about');game.menu.selected['about']=0
            game.draw(1,present=False);pg.image.save(game.capture(),ROOT/'output'/f'{args.stem}-menu.png')
            before=game.native_canvas.uploads
            for selected in (1,2,0,2):
                game.menu.selected['about']=selected;game.draw(1,present=False)
            assert game.native_canvas.uploads==before
            game.enter_menu('title');game.menu.selected['title']=5;game.draw(1,present=False)
            pg.image.save(game.capture(),ROOT/'output'/f'{args.stem}-title.png')
            game.enter_menu('bezels');game.draw(1,present=False)
            pg.image.save(game.capture(),ROOT/'output'/f'{args.stem}-bezels.png')
            print(json.dumps(dict(gpu=game.native_canvas.gpu,repeated_uploads=game.native_canvas.uploads-before)))
        finally:game.close()
