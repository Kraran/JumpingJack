"""Capture the actual atlas transition, with isolated save/settings paths."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.world_journey import DURATION,ZOOM,INTRO,TRACE


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true');parser.add_argument('--video',action='store_true');parser.add_argument('--intro',action='store_true');args=parser.parse_args()
    with tempfile.TemporaryDirectory(dir=ROOT/'output',prefix='journey-preview-') as directory:
        path=Path(directory)
        game=Game(not args.gpu,fullscreen=False,settings_path=path/'settings.json',saves_path=path/'saves',highscores_path=path/'scores.json')
        try:
            game.set_language('fr');game.settings.music=False
            game.new_game();game.start_level(4);game.score=12340;game.lives=2;game.energy.value=41;game.elapsed=85
            game.state='win';game.continue_or_restart();assert game.state=='travel'
            if args.intro:game.start_players(1)
            duration=game.world_journey.duration
            prefix='egypt-intro' if args.intro else 'world-journey'
            board=pg.Surface((1920,360))
            for index,t in enumerate((.25,duration*.5,duration-.4)):
                game.world_journey.elapsed=t;game.draw(1,present=False);capture=game.capture()
                pg.image.save(capture,ROOT/f'output/{prefix}-{index+1}.png')
                board.blit(pg.transform.smoothscale(capture,(640,360)),(640*index,0))
            pg.image.save(board,ROOT/f'output/{prefix}-overview.png')
            before=game.native_canvas.uploads
            for index in range(61):
                game.world_journey.elapsed=duration*index/60;game.draw(1,present=False)
            assert game.native_canvas.uploads==before,(game.native_canvas.uploads,before)
            if args.video:
                binary=shutil.which('ffmpeg')
                if not binary:
                    import imageio_ffmpeg
                    binary=imageio_ffmpeg.get_ffmpeg_exe()
                with (ROOT/'output/world-journey-video.log').open('w') as log:
                    process=subprocess.Popen([binary,'-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r','30','-i','-',
                                              '-an','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p',
                                              str(ROOT/f'output/{prefix}-demo.mp4')],stdin=subprocess.PIPE,stdout=log,stderr=log)
                    for frame in range(round(duration*30)):
                        game.world_journey.elapsed=frame/30;game.draw(1,present=False)
                        process.stdin.write(pg.image.tobytes(pg.transform.smoothscale(game.capture(),(960,540)),'RGB'))
                    process.stdin.close()
                    if process.wait()!=0:raise RuntimeError('Encodage vidéo impossible')
            game.finish_world_journey()
            expected=(1,'play',0,3,60) if args.intro else (5,'play',12340,2,41)
            assert (game.level_id,game.state,game.score,game.lives,game.energy.value)==expected
            assert game.run_totals['elapsed']==(0 if args.intro else 85)
            report=dict(gpu=game.native_canvas.gpu,repeated_uploads=game.native_canvas.uploads-before,
                        level=game.level_id,score=game.score,lives=game.lives,energy=game.energy.value,stats_banked_once=True)
            (ROOT/f'output/{prefix}-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(json.dumps(report))
        finally:game.close()
