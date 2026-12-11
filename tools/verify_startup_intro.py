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


def verify_story(output=None):
    """Check both approved paintings, real input and all six help tabs on the GPU."""
    from jumpingjack.localization import CODES
    from jumpingjack.game_help import TABS
    output=Path(output) if output is not None else ROOT/'output/origin-story-review'
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-story-review-') as folder:
        folder=Path(folder)
        game=Game(False,fullscreen=False,settings_path=folder/'settings.json',
                  saves_path=folder/'saves',highscores_path=folder/'scores.json')
        try:
            assert game.native_canvas.gpu,'Native GPU required'
            game.startup_intro.close(game.native_canvas)
            game.screenshots=Screenshots(folder/'captures')
            before=(game.state,game.time,game.elapsed,game.hero.x,game.hero.y,game.lives,game.energy.value,game.score)
            frames=[]
            def observe(art):
                frames.append(1)
                if len(frames)==1:
                    pg.image.save(game.capture(),output/'introduction-fr.png')
                    pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_F12))
                else:pg.event.post(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(690,329)))
            pg.event.clear();uploads=game.native_canvas.uploads
            assert game.story_art.play(game,observe)=='skipped'
            # PNG encoding is asynchronous; wait before inspecting the file.
            game.screenshots.close()
            assert game.native_canvas.uploads==uploads
            assert before==(game.state,game.time,game.elapsed,game.hero.x,game.hero.y,game.lives,game.energy.value,game.score)
            assert len(list((folder/'captures').glob('*.png')))==1
            assert not pg.event.get(pg.MOUSEBUTTONDOWN)
            with patch.object(game,'close'):game.run(frames=1)
            assert game.state=='title'
            game.menu.selected['title']=4;game.menu_action('activate');assert game.state=='help'
            assert game.menu.help_tab==0
            game.draw();pg.image.save(game.capture(),output/'journal-fr.png')
            languages=[]
            for language in CODES:
                game.set_language(language)
                uploads=game.native_canvas.uploads
                with patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')),\
                     patch('pygame.image.load',side_effect=AssertionError('late image')),\
                     patch.object(game,'font',side_effect=AssertionError('late font')):
                    game.native_canvas.begin();game.story_art.draw(game)
                    if language in ('en','ru'):pg.image.save(game.native_canvas.capture(),output/f'introduction-{language}.png')
                    for tab in range(len(TABS)):
                        game.menu.help_tab=tab;game.menu.selected['help']=tab;game.draw(present=False)
                    if language in ('en','ru'):
                        game.menu.help_tab=0;game.menu.selected['help']=0;game.draw(present=False)
                        pg.image.save(game.native_canvas.capture(),output/f'journal-{language}.png')
                assert game.native_canvas.uploads==uploads,(language,'late texture upload')
                languages.append(dict(language=language,checked_lines=len(game.story_art.bounds),new_texture_uploads=0))
            report=dict(renderer=game.presentation.renderer,gpu=True,help_tabs=len(TABS),languages=languages,
                        story_click_consumed=True,f12_capture=True,simulation_unchanged=True,temporary_user_data=True)
            (output/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps(report,ensure_ascii=False),flush=True)
        finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path)
    parser.add_argument('--story-only',action='store_true')
    args=parser.parse_args()
    if args.story_only:verify_story(args.output)
    else:verify(args.output)
