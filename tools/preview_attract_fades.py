"""Capture real GPU attract transitions with private data and no frame readback in play."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.attract import FADE_TIME,SEQUENCE_FADE_TIME


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true');args=parser.parse_args()
    out=ROOT/'output/attract-fades';out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-attract-fades-') as temporary:
        path=Path(temporary)
        game=Game(not args.gpu,fullscreen=False,settings_path=path/'settings',saves_path=path/'saves',highscores_path=path/'scores')
        try:
            game.set_language('fr');game.enter_menu('title');game.menu.selected['title']=4
            mode=game.attract;mode.start(fade=True);mode.show_selection(('boss',16))
            board=pg.Surface((1920,1080));report=[]
            for row,kind in enumerate(('entry','sequence','exit')):
                if kind=='sequence':mode.change_sequence()
                elif kind=='exit':mode.wake(fade=True)
                duration=SEQUENCE_FADE_TIME if kind=='sequence' else FADE_TIME
                for col in range(5):
                    if col:
                        for _ in range(6):
                            game.time+=duration/12;mode.update(duration/12)
                    game.draw(present=False)
                    capture=game.capture();pg.image.save(capture,out/f'{kind}-{col}.png')
                    board.blit(pg.transform.smoothscale(capture,(384,216)),(col*384,row*216))
                    mean=pg.transform.average_color(capture)[:3]
                    report.append(dict(kind=kind,frame=col,transition=mode.transition,opacity=mode.opacity,music_gain=game.menu_music.mix_gain,
                                       sfx_gain=game.spatial_audio.gain,mean=mean))
                    if col==2:assert mean==(0,0,0),report[-1]
            assert not mode.active
            assert game.menu.selected['title']==4
            mode.start(fade=True);game.draw(present=False);before=game.native_canvas.uploads
            for _ in range(48):mode.update(1/60);game.draw(present=False)
            uploads=game.native_canvas.uploads-before
            assert uploads==0,uploads
            result=dict(gpu=game.native_canvas.gpu,repeated_uploads=uploads,menu_selection_preserved=True,frames=report)
            pg.image.save(board,out/'transitions.png')
            (out/'validation.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
            print(json.dumps(result),flush=True)
        finally:game.close()
