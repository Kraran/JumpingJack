"""Capture the real Help menus with private user data and verify GPU uploads."""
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
    parser=argparse.ArgumentParser()
    parser.add_argument('--gpu',action='store_true')
    parser.add_argument('--output',type=Path,default=ROOT/'output/help-menu')
    args=parser.parse_args()
    out=args.output;out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-help-') as temporary:
        path=Path(temporary)
        game=Game(not args.gpu,fullscreen=False,settings_path=path/'settings',saves_path=path/'saves',highscores_path=path/'scores')
        try:
            game.set_language('fr');game.enter_menu('title')
            game.draw(1,present=False);pg.image.save(game.capture(),out/'title.png')
            game.menu.selected['title']=4;game.menu_action('activate')
            board=pg.Surface((1920,1080))
            for tab in range(5):
                game.menu.help_tab=tab;game.menu.selected['help']=tab
                game.draw(1,present=False)
                capture=game.capture();pg.image.save(capture,out/f'help-{tab+1}.png')
                board.blit(pg.transform.smoothscale(capture,(640,360)),(tab%3*640,tab//3*360))
            before=game.native_canvas.uploads
            for _ in range(10):
                for tab in range(5):
                    game.menu.help_tab=tab;game.menu.selected['help']=tab;game.draw(1,present=False)
            delta=game.native_canvas.uploads-before
            pg.image.save(board,out/'overview.png')
            result={'gpu':game.native_canvas.gpu,'repeated_uploads':delta,'panels':len(game.menu.help.panels),'thumbnails':len(game.menu.help.icons),'bosses':len(game.menu.help.boss_icons)}
            (out/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
            print(json.dumps(result),flush=True)
            assert delta==0
        finally:game.close()
