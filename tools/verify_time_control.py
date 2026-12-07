"""Exercise temporal controls on real GPU rendering, with private disposable data."""
import argparse
import json
from pathlib import Path
import statistics
import sys
import tempfile
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true')
    parser.add_argument('--retrobat',action='store_true')
    parser.add_argument('--output',type=Path,default=Path('build/time-control-verification'))
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    import pygame as pg
    from jumpingjack.main import Game,STEP
    from jumpingjack.gamepad import PadSnapshot
    from jumpingjack.savegame import capture,validate
    from jumpingjack.time_control import SAMPLE_TIME
    with tempfile.TemporaryDirectory(prefix='jj-time-controls-') as temporary:
        root=Path(temporary)
        game=Game(not args.gpu,fullscreen=False,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
        try:
            if args.retrobat:
                from jumpingjack.input_bindings import Bindings,retrobat
                game.bindings=Bindings(retrobat());game.gamepads.bindings=game.bindings
                game.settings.controls=game.bindings.document();game.menu.prepare(game)
            game.set_language('fr');game.new_game();game.state='play';game.invuln=100
            for _ in range(90):
                pg.event.pump();game.time+=1/60
                game.advance_simulation(1/60,axis=1,activity=True)
            ahead=game.hero.x;game.pad=PadSnapshot(time_direction=-1)
            for _ in range(20):
                pg.event.pump();game.advance_simulation(1/60)
                game.draw(alpha=1,present=False)
            assert game.hero.x<ahead and game.time_assisted
            game.invuln=0.;game.draw(alpha=1,present=False)
            pg.image.save(game.capture(),args.output/'rewind.png')
            game.handle_pad(PadSnapshot(time_direction=1,jump_pressed=True,jump_held=True))
            start=game.elapsed
            for _ in range(10):game.advance_simulation(1/60,held=True)
            assert abs(game.elapsed-start-.5)<STEP
            game.draw(alpha=1,present=False);pg.image.save(game.capture(),args.output/'fast-forward.png')
            game.pad=PadSnapshot();game.advance_simulation(STEP)
            assert game.timeline.mode==0 and game.time_assisted
            assisted_save=validate(capture(game))['time_assisted']
            assert assisted_save
            game.start_level(20);game.state='play';game.enter_sobek();game.invuln=100
            for _ in range(120):game.update(STEP,0,False,False)
            game.pad=PadSnapshot(time_direction=-1);game.advance_simulation(.1)
            game.invuln=0.
            game.draw(alpha=1,present=False);pg.image.save(game.capture(),args.output/'boss-rewind.png')
            game.pad=PadSnapshot();game.timeline.set_mode(game,0)
            game.enter_menu('controls');game.draw(present=False)
            pg.image.save(game.capture(),args.output/'controls.png')
            if args.retrobat:
                from jumpingjack.input_bindings import GROUPS
                for tab in range(len(GROUPS)):
                    game.menu.controls.tab=tab;game.menu.controls.selected=len(GROUPS)
                    game.draw(present=False);pg.image.save(game.capture(),args.output/f'controls-{tab}.png')
                game.menu.controls.mode='retrobat';game.menu.controls.prepare(game)
                game.draw(present=False);pg.image.save(game.capture(),args.output/'profile-confirmation.png')
                game.menu.controls.mode=None;game.menu.controls.prepare(game)
                game.new_game();game.state='play';game.pending_world_intro=False
                assert game.system_key(pg.K_F2) and game.saves.read(game.settings.quick_slot).status=='ready'
                game.score=999;game.system_key(pg.K_F4)
                assert game.state=='load_confirm'
                game.draw(present=False);pg.image.save(game.capture(),args.output/'load-confirmation.png')
                game.menu.selected['load_confirm']=0;game.menu_action('activate')
                assert game.state=='play' and game.score==0
                game.handle_pad(PadSnapshot(actions_pressed=frozenset({'quit'}),actions_held=frozenset({'quit'})))
                game.update_menu_hold(.4,{})
                game.draw(present=False);pg.image.save(game.capture(),args.output/'quit-hold.png')
                assert not game.quit_requested
            samples=[]
            for level in (1,12,16,20):
                game.start_level(level);game.state='play'
                if level>1:game.enter_sobek()
                times=[]
                for _ in range(100):
                    before=time.perf_counter();game.timeline.record(game,SAMPLE_TIME);times.append(time.perf_counter()-before)
                samples.append(dict(level=level,mean_ms=statistics.mean(times)*1000,max_ms=max(times)*1000))
            report=dict(ok=True,gpu=game.native_canvas.gpu,rewind_seconds=15,fast_forward=3,retrobat=args.retrobat,
                        snapshot_cost=samples,saved_assistance=assisted_save)
            (args.output/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(json.dumps(report,indent=2))
        finally:game.close()


if __name__=='__main__':main()
