"""Capture actual startup stages; never sleeps to fake loading progress."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))  # dossier du jeu
import argparse
import json
import tempfile
from pathlib import Path
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,ROOT
from jumpingjack.loading import LoadingScreen


def preview(native=False,fullscreen=False,stem='loading'):
    stages=[];original=LoadingScreen.show
    def observe(loader,canvas,screen,progress,label):
        original(loader,canvas,screen,progress,label)
        stages.append({'progress':loader.progress,'label':label})
        if loader.enabled:
            if progress in (0,.40,.86,1.):
                name={0:'opening',.40:'hero',.86:'textures',1.:'ready'}[progress]
                image=canvas.present(screen,capture=True)
                pg.image.save(image,ROOT/'output'/f'{stem}-{name}.png')
    with tempfile.TemporaryDirectory() as directory:
        with patch.object(LoadingScreen,'show',observe):
            game=Game(not native,fullscreen=fullscreen,settings_path=Path(directory)/'settings.json',saves_path=Path(directory)/'saves',highscores_path=Path(directory)/'scores.json')
        try:
            game.draw(1);pg.image.save(game.native_canvas.present(game.screen,capture=True),ROOT/'output'/f'{stem}-menu.png')
            (ROOT/'output'/f'{stem}-validation.json').write_text(json.dumps({'gpu':game.native_canvas.gpu,
                'renderer':game.presentation.renderer,'stages':stages,'state_after_loading':game.state,
                'elapsed':game.elapsed,'loading_active':game.loading.active,
                'scope':'Actual startup stages and native GPU presentation, without artificial delay.'},ensure_ascii=False,indent=2),encoding='utf-8')
        finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true')
    parser.add_argument('--fullscreen',action='store_true');parser.add_argument('--stem',default='loading')
    args=parser.parse_args();preview(args.native_check,args.fullscreen,args.stem)
