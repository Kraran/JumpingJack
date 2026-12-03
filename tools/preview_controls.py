"""Preview the real controls editor with private preferences and GPU verification."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true');args=parser.parse_args()
    out=ROOT/'output/configurable-controls';out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-controls-preview-') as temporary:
        p=Path(temporary);g=Game(not args.gpu,fullscreen=False,settings_path=p/'settings',saves_path=p/'saves',highscores_path=p/'scores')
        try:
            g.set_language('fr');g.enter_menu('controls');e=g.menu.controls
            def capture(name):
                g.draw(present=False);pg.image.save(g.capture(),out/f'{name}.png')
            for tab,name in enumerate(('game','menus','shortcuts')):
                e.tab=tab;e.cell=(0,0);e.selected=3;capture(name)
            e.tab=0;e.cell=(6,0);e.selected=15;e.begin(g);capture('capture-key')
            e.accept(g,pg.K_SPACE);capture('conflict');e.action(g,'back')
            e.cell=(6,1);e.begin(g);capture('capture-pad');e.action(g,'back')
            e.mode='reset';e.dialog_choice=1;e.prepare(g);capture('reset');e.action(g,'back')
            e.cell=(6,0);e.begin(g);e.accept(g,pg.K_j);capture('custom')
            before=g.native_canvas.uploads
            for _ in range(10):
                for tab in range(3):
                    e.tab=tab
                    for column in range(2):e.selected=3+column;g.draw(present=False)
            delta=g.native_canvas.uploads-before;assert delta==0,delta
            result={'gpu':g.native_canvas.gpu,'repeated_uploads':delta,'actions':len(g.bindings.data['keyboard']),'persisted':g.settings.controls['keyboard']['fire']==[pg.K_j]}
            (out/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result),flush=True)
        finally:g.close()
