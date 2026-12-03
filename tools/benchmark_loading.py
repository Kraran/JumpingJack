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


def benchmark(output,fullscreen=False):
    stages=[];bezels=[];stage=Game.loading_stage;present=NativeCanvas.present
    start=time.perf_counter()
    def loading(game,progress,label):
        stages.append(dict(seconds=round(time.perf_counter()-start,3),progress=progress,label=label,
                           bezel=game.native_canvas.bezel_theme,state=getattr(game,'state',None)))
        return stage(game,progress,label)
    def showing(canvas,screen,capture=False):
        bezels.append(canvas.bezel_theme)
        return present(canvas,screen,capture=capture)
    with tempfile.TemporaryDirectory(prefix='jj-loading-benchmark-') as directory:
        tmp=Path(directory)
        with patch.object(Game,'loading_stage',loading),patch.object(NativeCanvas,'present',showing):
            game=Game(False,fullscreen=fullscreen,settings_path=tmp/'settings.json',saves_path=tmp/'saves',highscores_path=tmp/'scores.json')
            elapsed=time.perf_counter()-start
            try:
                game.draw(1,present=True)
                report=dict(seconds=elapsed,stages=stages,presented_bezels=bezels,fullscreen=fullscreen,
                            gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                            state=game.state,elapsed=game.elapsed,hero=[game.hero.x,game.hero.y])
                output.write_text(json.dumps(report,indent=2),encoding='utf-8')
                print(dict(seconds=round(elapsed,3),gpu=report['gpu'],bezel_themes=sorted(set(bezels)),fullscreen=fullscreen),flush=True)
                assert game.state=='title' and game.elapsed==0 and all(theme=='solar' for theme in bezels),report
            finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('output',type=Path);parser.add_argument('--fullscreen',action='store_true')
    args=parser.parse_args();benchmark(args.output,args.fullscreen)
