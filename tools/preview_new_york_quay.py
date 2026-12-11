"""Isolated level-13 footing, pit and parallax inspection on the real renderer."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP


def preview(native=False,output=None,scenery_only=False):
    custom=output is not None
    output=Path(output) if custom else ROOT/'output/level13-quay';output.mkdir(parents=True,exist_ok=True)
    observations=[]
    with tempfile.TemporaryDirectory(prefix='jumpingjack-quay-') as directory:
        temporary=Path(directory)
        game=Game(not native,fullscreen=False,settings_path=temporary/'settings.json',
                  saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            game.startup_intro.close(game.native_canvas)
            views=[(256,'quays'),(1200,'first-pit'),(3300,'second-pit'),
                   (5806,'middle'),(9000,'late-pit'),(11456,'bridge')]
            if scenery_only:
                from jumpingjack.campaign import CONFIGS
                end=CONFIGS[13].LENGTH-1280
                for name,x,_y,w,_h,ratio in game.new_york_art.quay_scenery.landmarks:
                    camera=round(max(0,min(end,(x+w/2-960)/(1.5*ratio))))
                    views.append((camera,name))
                floors=CONFIGS[13].FLOORS
                for index,(a,b) in enumerate(zip(floors,floors[1:])):
                    camera=round(max(0,min(end,(a[1]+b[0])/2-640)))
                    views.append((camera,f'pit-{index:02}'))
            for camera,name in views:
                game.new_game();game.start_level(13);game.state='play';game.sound_on=False
                floor=next(p for p in game.platforms if p.ground and p.x+p.w>camera+180 and p.x<camera+1100)
                x=max(floor.x+80,min(camera+512,floor.x+floor.w-100))
                game.hero=Hero(x,620);game.hero.grounded=True;game.invuln=100
                game.cam=game.prev_cam=camera
                geometry=[vars(p).copy() for p in game.platforms]
                progress=(game.score,game.lives,game.energy.value)
                game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                uploads=game.native_canvas.uploads
                for frame in range(1 if scenery_only else 90):
                    for event in pg.event.get():
                        if event.type==pg.QUIT or event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE:raise KeyboardInterrupt()
                    if not scenery_only:
                        for _ in range(2):game.time+=STEP;game.update(STEP,0,False,False)
                    game.cam=game.prev_cam=camera+frame*.25
                    protection=game.invuln;game.invuln=0
                    try:game.draw(.5,present=native)
                    finally:game.invuln=protection
                    if frame==0:pg.image.save(game.capture(),output/f'after-{name}.png')
                row=dict(scene=name,deaths=game.deaths,new_texture_uploads=game.native_canvas.uploads-uploads)
                if scenery_only:
                    assert geometry==[vars(p).copy() for p in game.platforms]
                    assert progress==(game.score,game.lives,game.energy.value)
                observations.append(row);print(row,flush=True)
            if scenery_only:
                uploads=game.native_canvas.uploads
                with patch('pygame.image.load',side_effect=AssertionError('late image load')),\
                     patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')):
                    for camera in (*range(0,11521,35),*range(11520,0,-41)):game.background(camera+.375)
                assert game.native_canvas.uploads==uploads,'Late texture upload during pan'
            # The visible foundation must move by exactly the foreground camera delta.
            floor=game.platforms[0];images=[]
            for camera in (100,110):
                game.native_canvas.begin();game.new_york_art.platform(game.canvas,floor,camera,13)
                images.append(game.capture())
            anchored=pg.image.tobytes(images[0].subsurface((15,930,1800,150)),'RGB')==pg.image.tobytes(images[1].subsurface((0,930,1800,150)),'RGB')
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,frames=len(views)*(1 if scenery_only else 90),
                        floor_phase_anchored=anchored,scenes=observations,
                        geometry_unchanged=True if scenery_only else None,
                        scope='Scenery only; no combat simulation.' if scenery_only else
                              'Controlled scenery inspection with real physics and enemy protection; unchanged geometry.')
            report_path=output/'verification.json' if custom else ROOT/'output/level13-quay-validation.json'
            report_path.write_text(json.dumps(report,indent=2),encoding='utf-8')
            assert anchored and all(not r['deaths'] and not r['new_texture_uploads'] for r in observations),report
            if native:assert game.native_canvas.gpu
        finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true')
    parser.add_argument('--output',type=Path);parser.add_argument('--scenery-only',action='store_true')
    args=parser.parse_args();preview(args.native_check,args.output,args.scenery_only)
