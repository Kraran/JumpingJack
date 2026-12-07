"""Measure real startup stages and every presented bezel without player files."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
import time
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from jumpingjack.main import Game
from jumpingjack.gpu_render import NativeCanvas


def benchmark(output,fullscreen=False,captures=None):
    import pygame as pg
    stages=[];bezels=[];reads=[];stage=Game.loading_stage;present=NativeCanvas.present;load=pg.image.load
    start=time.perf_counter()
    def loading(game,progress,label):
        stages.append(dict(seconds=round(time.perf_counter()-start,3),progress=progress,label=label,
                           bezel=game.native_canvas.bezel_theme,state=getattr(game,'state',None)))
        return stage(game,progress,label)
    def showing(canvas,screen,capture=False):
        bezels.append(canvas.bezel_theme)
        return present(canvas,screen,capture=capture)
    def reading(path,*args,**kwargs):
        before=time.perf_counter();image=load(path,*args,**kwargs)
        reads.append(dict(path=str(path),seconds=time.perf_counter()-before,size=list(image.get_size())))
        return image
    with tempfile.TemporaryDirectory(prefix='jj-loading-benchmark-') as directory:
        tmp=Path(directory)
        with patch.object(Game,'loading_stage',loading),patch.object(NativeCanvas,'present',showing),patch.object(pg.image,'load',reading):
            game=Game(False,fullscreen=fullscreen,settings_path=tmp/'settings.json',saves_path=tmp/'saves',highscores_path=tmp/'scores.json')
            elapsed=time.perf_counter()-start
            try:
                game.draw(1,present=True)
                report=dict(seconds=elapsed,stages=stages,presented_bezels=bezels,fullscreen=fullscreen,
                            image_reads=reads,
                            gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                            state=game.state,elapsed=game.elapsed,hero=[game.hero.x,game.hero.y])
                output.write_text(json.dumps(report,indent=2),encoding='utf-8')
                print(dict(seconds=round(elapsed,3),gpu=report['gpu'],bezel_themes=sorted(set(bezels)),fullscreen=fullscreen),flush=True)
                assert game.state=='title' and game.elapsed==0 and all(theme=='solar' for theme in bezels),report
                if captures is not None:
                    import pygame as pg
                    captures.mkdir(parents=True,exist_ok=True)
                    pg.image.save(game.capture(),captures/'menu.png')
                    for level in (1,5,9,13,17):
                        game.new_game();game.start_level(level);game.state='play';game.time=1.
                        game.draw(1,present=False);pg.image.save(game.capture(),captures/f'level-{level:02}.png')
                    for level in (4,8,12,16,20):
                        game.new_game();game.start_level(level);game.state='play';game.enter_sobek();game.time=1.
                        game.sobek.state='idle';game.sobek.timer=1.;game.invuln=0
                        game.draw(1,present=False);pg.image.save(game.capture(),captures/f'boss-{level:02}.png')
            finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('output',type=Path);parser.add_argument('--fullscreen',action='store_true')
    parser.add_argument('--profile',type=Path);parser.add_argument('--captures',type=Path)
    parser.add_argument('--no-prefetch',action='store_true');parser.add_argument('--write-image-plan',action='store_true')
    args=parser.parse_args();args.output.parent.mkdir(parents=True,exist_ok=True)
    if args.write_image_plan and not args.no_prefetch:parser.error('--write-image-plan requires --no-prefetch')
    if args.no_prefetch:
        import os
        os.environ['JJ_IMAGE_PREFETCH']='0'
    if args.profile:
        import cProfile
        profiler=cProfile.Profile();profiler.enable()
        try:benchmark(args.output,args.fullscreen,args.captures)
        finally:profiler.disable();profiler.dump_stats(str(args.profile))
    else:benchmark(args.output,args.fullscreen,args.captures)
    if args.write_image_plan:
        root=(ROOT/'assets').resolve();names=[]
        for row in json.loads(args.output.read_text(encoding='utf-8'))['image_reads']:
            path=Path(row['path']).resolve()
            if path.is_relative_to(root):
                name=path.relative_to(root).as_posix()
                if name not in names:names.append(name)
        (root/'startup-images.json').write_text(json.dumps(names,indent=2)+'\n',encoding='utf-8')
