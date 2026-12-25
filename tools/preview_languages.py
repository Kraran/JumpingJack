"""Native language menu/HUD review with temporary preferences and saves."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))  # dossier du jeu
import argparse
import json
import tempfile
from pathlib import Path
import pygame as pg
from jumpingjack.main import Game,ROOT
from jumpingjack.menu import row
from jumpingjack.localization import CODES,LANGUAGES
from jumpingjack.savegame import capture


def preview(native=False):
    with tempfile.TemporaryDirectory() as directory:
        game=Game(not native,fullscreen=False,settings_path=Path(directory)/'settings.json',saves_path=Path(directory)/'saves')
        try:
            game.start_level(3);game.lives=2;game.medallions.collect(1);game.taken={0,2,5};game.saves.write(0,capture(game))
            records=[]
            for code,name in LANGUAGES:
                game.enter_menu('settings');game.set_language(code);game.menu.selected['settings']=row('settings','language')
                before=game.native_canvas.uploads;game.draw(1)
                if code in ('en','ru'):pg.image.save(game.capture(),ROOT/'output'/f'language-settings-{code}.png')
                game.enter_menu('languages');game.menu.selected['languages']=CODES.index(code);game.draw(1)
                if code in ('fr','ru'):pg.image.save(game.capture(),ROOT/'output'/f'languages-{code}.png')
                game.enter_menu('load');game.draw(1)
                if code=='ru':pg.image.save(game.capture(),ROOT/'output'/'language-saves-ru.png')
                game.state='play';game.draw(1)
                if code=='ru':pg.image.save(game.capture(),ROOT/'output'/'language-game-ru.png')
                records.append({'language':code,'native_name':name,'new_texture_uploads':game.native_canvas.uploads-before})
            (ROOT/'output'/'languages-validation.json').write_text(json.dumps({'gpu':game.native_canvas.gpu,
                'renderer':game.presentation.renderer,'languages':records,'lives':game.lives,'elapsed':game.elapsed,
                'scope':'All languages: settings, native flags/names, saved summaries and temple HUD; temporary files only.'},ensure_ascii=False,indent=2),encoding='utf-8')
        finally:game.close()


def release_ui(native=False,output=None):
    output=output or ROOT/'output/release-0.9.0/ui'
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-release-ui-') as directory:
        path=Path(directory)
        game=Game(not native,fullscreen=False,settings_path=path/'settings',saves_path=path/'saves',highscores_path=path/'scores')
        try:
            board=pg.Surface((1920,864));records=[]
            for index,(code,name) in enumerate(LANGUAGES):
                game.set_language(code);game.enter_menu('controls')
                editor=game.menu.controls;editor.tab=0;editor.selected=3
                game.draw(present=False);capture=game.capture()
                board.blit(pg.transform.smoothscale(capture,(384,216)),(index%5*384,index//5*216))
                if code in ('fr','en','de','fi','ru','sr'):pg.image.save(capture,output/f'controls-{code}.png')
                for tab in range(5):
                    game.enter_menu('help');game.menu.help_tab=tab;game.menu.selected['help']=tab;game.draw(present=False)
                    if code in ('fr','en','de','fi','ru','sr') and tab in (2,3):pg.image.save(game.capture(),output/f'help-{tab}-{code}.png')
                game.enter_menu('about');game.draw(present=False)
                if code in ('fr','ru'):pg.image.save(game.capture(),output/f'about-{code}.png')
                before=game.native_canvas.uploads
                for page in ('controls','help','about'):
                    game.enter_menu(page);game.draw(present=False);game.draw(present=False)
                delta=game.native_canvas.uploads-before
                assert delta==0,(code,delta)
                records.append(dict(language=code,native_name=name,repeated_uploads=delta))
            pg.image.save(board,output/'twenty-languages.png')
            from jumpingjack.version import VERSION
            report=dict(version=VERSION,gpu=game.native_canvas.gpu,languages=records,scope='Help, boss/score thumbnails, bindings editor and credits; temporary user data only.')
            (output/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps(report,ensure_ascii=False),flush=True)
        finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true')
    parser.add_argument('--release-ui',action='store_true');parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.release_ui:release_ui(args.native_check,args.output)
    else:preview(args.native_check)
