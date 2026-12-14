"""Native multi-world scenery review; controlled captures are not combat tests."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT

LEVELS=(5,6,8,9,17,18,20)


def preview(output,verify=False):
    output=Path(output);output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-world-birds-') as directory:
        root=Path(directory);game=Game(False,fullscreen=False,settings_path=root/'settings.json',
                                      saves_path=root/'saves',highscores_path=root/'scores.json')
        try:
            game.startup_intro.close(game.native_canvas);observations=[]
            for level in LEVELS:
                game.start_level(level);game.state='play';game.invuln=0
                art=game.greece_art if level<9 else game.bavaria_art if level==9 else game.hollywood_art
                birds=art.sky_birds[level] if verify else None
                geometry=[vars(p).copy() for p in game.platforms]
                floors=[p for p in game.platforms if p.ground and p.y>=0]
                end=game.world_length-1280
                for position,fraction in (('start',0),('middle',.45),('end',.88)):
                    camera=round(end*fraction);game.cam=game.prev_cam=camera
                    support=min(floors,key=lambda p:abs(p.x+p.w/2-(camera+500)))
                    x=max(support.x+30,min(support.x+support.w-30,camera+500))
                    y=support.height_at(x) if hasattr(support,'height_at') else support.y
                    game.hero=Hero(x,y);game.hero.grounded=True
                    game.elapsed=game.previous_elapsed=8.;game.draw(1,present=False)
                    pg.image.save(game.capture(),output/f'{level:02}-{position}.png')
                    row=dict(level=level,position=position,camera=camera)
                    if verify:
                        import numpy as np
                        lit=pg.surfarray.array3d(game.capture()).copy()
                        with patch.object(birds,'draw'):
                            game.draw(1,present=False);plain=game.capture()
                        unlit=pg.surfarray.array3d(plain)
                        baseline=pg.image.load(ROOT/f'output/distant-birds/before/{level:02}-{position}.png')
                        assert np.array_equal(unlit,pg.surfarray.array3d(baseline)),(level,position,'baseline changed')
                        changed=np.any(lit!=unlit,axis=2)
                        allowed=pg.Surface((1920,1080),pg.SRCALPHA)
                        for bx,by,_pose,_size in birds.sample(camera*1.5,8):
                            pg.draw.rect(allowed,(255,255,255,255),(bx,by,24,16))
                        outside=int(np.count_nonzero(changed & (pg.surfarray.array_alpha(allowed)==0)))
                        assert outside==0
                        row.update(visible_bird_pixels=int(np.count_nonzero(changed)),changed_outside_birds=outside,
                                   baseline_unchanged=True)
                        uploads=game.native_canvas.uploads
                        with patch('pygame.image.load',side_effect=AssertionError('late image')),\
                             patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')):
                            for frame in range(24):
                                pg.event.pump();game.cam=game.prev_cam=camera+frame/8
                                game.elapsed=game.previous_elapsed=8+frame/60;game.draw(1,present=False)
                        row['new_texture_uploads']=game.native_canvas.uploads-uploads
                        assert row['new_texture_uploads']==0
                    observations.append(row)
                assert geometry==[vars(p) for p in game.platforms]
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,views=observations,
                        scope='Controlled renderer captures; no combat or balance claim.')
            (output/'verification.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
            assert report['gpu']
            if verify:
                assert all(sum(r['visible_bird_pixels'] for r in observations if r['level']==level)>0 for level in LEVELS)
        finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--verify',action='store_true');args=parser.parse_args()
    preview(args.output,args.verify)
