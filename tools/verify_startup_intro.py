"""Native GPU loading/intro/menu audit with temporary user data."""
import argparse,json
from pathlib import Path
import sys
import tempfile
import time
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,ROOT
from jumpingjack.loading import LoadingScreen
from jumpingjack.startup_intro import StartupIntro
from jumpingjack.screenshots import Screenshots


def verify(output=None):
    output=Path(output) if output is not None else ROOT/'output'
    output.mkdir(parents=True,exist_ok=True)
    stages=[];original=LoadingScreen.show
    def loading(loader,canvas,screen,progress,label):
        original(loader,canvas,screen,progress,label)
        stages.append(label)
        if progress in (0,.33,1.):
            pg.image.save(canvas.capture(),output/f'startup-five-worlds-{round(progress*100)}.png')
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder)
        with patch.object(LoadingScreen,'show',loading):
            game=Game(False,fullscreen=False,settings_path=folder/'settings.json',
                saves_path=folder/'saves',highscores_path=folder/'scores.json')
        try:
            assert game.native_canvas.gpu,'Native GPU required'
            game.screenshots=Screenshots(folder/'captures')
            before=(game.state,game.hero.x,game.hero.y,game.elapsed,game.lives,game.score)
            shots={2:'atlas',9:'egypt',14:'jump',18:'title'};saved=[];capture_requested=False;decoded=[]
            uploads=game.native_canvas.uploads
            def observe(intro,elapsed):
                nonlocal capture_requested
                for instant,name in shots.items():
                    if elapsed>=instant and name not in saved:
                        pg.image.save(game.capture(),output/f'startup-intro-{name}.png');saved.append(name)
                        decoded.append({'name':name,'time':elapsed,'decoded_frame':intro.displayed})
                if elapsed>=3 and not capture_requested:
                    capture_requested=True
                    pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_F12))
            started=time.perf_counter();result=game.startup_intro.play(game,observe)
            runtime=time.perf_counter()-started
            assert result=='finished',result
            after=(game.state,game.hero.x,game.hero.y,game.elapsed,game.lives,game.score)
            assert before==after,(before,after)
            assert not game.attract.active and game.attract.idle==0
            assert game.startup_intro.texture_creations==1
            assert game.startup_intro.displayed>=490,game.startup_intro.displayed
            assert all(abs(item['time']-(item['decoded_frame']-1)/24)<.25 for item in decoded),decoded
            assert game.native_canvas.uploads-uploads<=1,'Unexpected video texture churn'
            game.draw();pg.image.save(game.capture(),output/'startup-intro-menu.png')
            for event in (pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(690,329)),
                          pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE)):
                intro=StartupIntro(ROOT/'assets/intro',game.native_canvas)
                pg.event.post(event);start=time.perf_counter()
                assert intro.play(game)=='skipped'
                assert time.perf_counter()-start<.5
                assert game.state=='title'
                assert not pg.event.get(pg.MOUSEBUTTONDOWN)
            report={'renderer':game.presentation.renderer,'gpu':True,'natural_end':result,
                    'runtime_seconds':round(runtime,3),'captures':saved,'decoded_frames':decoded,'loading_stages':stages,
                    'video_texture_creations':1,'simulation_unchanged':before==after,
                    'click_and_escape_skip':'passed, consumed, under 0.5 second',
                    'attract_idle_after_intro':0,'temporary_preferences_and_saves':True}
            (output/'startup-intro-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps(report,ensure_ascii=False,indent=2))
        finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path)
    verify(parser.parse_args().output)
