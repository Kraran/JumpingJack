"""Exercise title-menu boss codes in the normal GPU game with private data."""
from pathlib import Path
import json,sys,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,STEP
from jumpingjack.savegame import capture,validate

ROOT=Path(__file__).resolve().parents[1]

def main():
    out=ROOT/'output/boss-codes';out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-boss-codes-') as directory:
        private=Path(directory)
        game=Game(False,fullscreen=False,settings_path=private/'settings.json',saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            rows=[]
            for code in ('BOS4','BOS5','BOS1','BOS2','BOS3'):
                game.enter_menu('title');before=capture(game)
                for c in code:game.menu_key(pg.key.key_code(c.lower()),c)
                if code in ('BOS1','BOS2','BOS3','BOS4'):
                    assert game.state=='play' and game.sobek is not None
                    assert game.cheats==[code];validate(capture(game))
                else:
                    assert game.state=='title' and capture(game)==before
                    assert code in game.menu.message
                game.draw(1,present=False)
                baseline=game.native_canvas.uploads
                for _ in range(120):
                    pg.event.pump()
                    if game.state=='play':game.update(STEP,0,False,False)
                    game.draw(1,present=False)
                pg.image.save(game.capture(),out/f'{code.lower()}.png')
                rows.append(dict(code=code,state=game.state,level=game.level_id,
                    boss=type(game.sobek).__name__ if game.sobek is not None else None,
                    new_texture_uploads=game.native_canvas.uploads-baseline))
            report=dict(renderer=game.presentation.renderer,gpu=game.native_canvas.gpu,codes=rows)
            (out/'gpu-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(json.dumps(report,indent=2),flush=True)
        finally:game.close()

if __name__=='__main__':main()
