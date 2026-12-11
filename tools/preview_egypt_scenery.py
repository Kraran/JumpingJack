"""Real Egyptian scenery pans, with isolated player data and no combat claim."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,WORLD,VIEW_W
from jumpingjack.campaign import CONFIGS


def preview(gpu=False,level_id=1,output=None):
    length=WORLD if level_id==1 else CONFIGS[level_id].LENGTH
    output=(Path(output) if output is not None else
            ROOT/('output/egypt-01-review' if level_id==1 else 'output/temple-03-review'))
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-egypt-scenery-') as folder:
        folder=Path(folder)
        game=Game(not gpu,fullscreen=False,settings_path=folder/'settings.json',
                  saves_path=folder/'saves',highscores_path=folder/'scores.json')
        try:
            if gpu:assert game.native_canvas.gpu
            game.startup_intro.close(game.native_canvas)
            game.new_game();game.start_level(level_id);game.state='play';game.time=3.
            geometry=[(p.x,p.y,p.w,p.h,p.kind,p.spiked) for p in game.platforms]
            progress=(game.elapsed,game.score,game.lives,game.energy.value)
            # Explicitly warm the diagnostics' chosen, normal render pose.
            game.draw(1,present=False)
            uploads=game.native_canvas.uploads
            cameras=((0,800,2300,3600,4500,5600,6500,7500,length-VIEW_W) if level_id==1
                     else (0,1500,3500,5000,7000,9000,10500,12000,length-VIEW_W))
            with patch('pygame.image.load',side_effect=AssertionError('late image load')),\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')),\
                 patch('pygame.font.SysFont',side_effect=AssertionError('late font')):
                for camera in cameras:
                    game.cam=game.prev_cam=camera
                    floors=[p for p in game.platforms if p.ground and p.x<camera+1100 and p.x+p.w>camera+100]
                    support=min(floors,key=lambda p:abs(p.x+p.w/2-(camera+480)))
                    x=max(support.x+40,min(support.x+support.w-40,camera+480))
                    game.hero=Hero(x,support.y);game.hero.grounded=True
                    game.draw(1,present=gpu)
                    pg.image.save(game.capture(),output/f'camera-{round(camera):04}.png')
                # Check the whole scroll and its reverse, including subpixel rounding.
                for camera in (*range(0,length-VIEW_W,17),*range(length-VIEW_W,0,-23)):
                    game.background(camera+.375)
            assert game.native_canvas.uploads==uploads,'Unexpected texture upload during scenery pan'
            assert geometry==[(p.x,p.y,p.w,p.h,p.kind,p.spiked) for p in game.platforms]
            assert progress==(game.elapsed,game.score,game.lives,game.energy.value)
            landmarks=game.egypt_scenery.landmarks if level_id==1 else game.temple_art.scenery.rooms
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,level=level_id,cameras=cameras,
                        landmarks=landmarks,new_texture_uploads=0,geometry_unchanged=True,
                        progress_unchanged=True,temporary_user_data=True,scope='Scenery and rendering only; no combat-balance claim')
            (output/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(json.dumps(report),flush=True)
        finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true')
    parser.add_argument('--level',type=int,choices=(1,3),default=1)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args();preview(args.gpu,args.level,args.output)
