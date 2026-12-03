"""Inspect actual GPU shadow pixels and capture platform edges across worlds."""
import json
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,STEP,VIEW_W
from jumpingjack.campaign import TOWERS,TERRACED,CONFIGS
from jumpingjack.gpu_render import DesignCanvas,SCALE
from jumpingjack.rendering import pixel


def verify():
    root=Path(__file__).resolve().parents[1];results=[]
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder)
        game=Game(False,fullscreen=False,settings_path=folder/'settings.json',
                  saves_path=folder/'saves',highscores_path=folder/'scores.json')
        try:
            game.startup_intro.close(game.native_canvas)
            assert game.native_canvas.gpu
            for level in (1,5,9,13,16,17,20):
                game.start_level(level);game.state='play'
                support=next(p for p in game.platforms if not p.ground and not p.spiked and p.w>=120)
                for side in ('left','right'):
                    x=support.x+(2 if side=='left' else support.w-2)
                    hero=Hero(x,support.y);hero.grounded=True
                    hero.update(STEP,0,False,False,game.collision_platforms())
                    assert hero.grounded and abs(hero.y-support.y)<.01
                    game.hero=hero;game.hero_animation.reset()
                    camera=hero.x-640
                    native=game.native_canvas;native.begin();uploads=native.uploads
                    # Isolate the real contact pass so scenery/boots cannot hide overhang pixels.
                    game.hero_shadow.draw(DesignCanvas(native),game.collision_platforms(),hero.x,hero.y,640,350)
                    image=native.capture()
                    supports=[(pixel((p.x-camera)*SCALE),pixel((p.x+p.w-camera)*SCALE))
                              for p in game.collision_platforms() if abs(p.y-hero.y)<=2]
                    for column in range(936,984):
                        if any(a<=column<b for a,b in supports):continue
                        for row in range(522,531):
                            assert image.get_at((column,row))[:3]==(10,17,22),(level,side,column,row)
                    assert native.uploads==uploads,'Shadow texture was not preloaded'
                    game.cam=game.prev_cam=max(0,min(game.world_length-VIEW_W,hero.x-600))
                    camera_y=(TOWERS[level].camera_target(hero.y) if level in TOWERS else
                              CONFIGS[level].floor_height(hero.x)-620 if level in TERRACED else 0.)
                    game.cam_y=game.prev_cam_y=camera_y
                    game.draw(1,present=False)
                    pg.image.save(game.capture(),root/'output'/f'contact-shadow-level-{level:02}-{side}.png')
                    results.append({'level':level,'side':side,'outside_support_pixels':0,'late_shadow_uploads':0})
            report={'renderer':game.presentation.renderer,'gpu':True,'cases':results,
                    'physics':'Each hero settled onto the actual platform with Hero.update',
                    'scope':'Contact-shadow geometry and rendering; no combat-balance claim',
                    'user_data':'Temporary settings, saves and high scores'}
            (root/'output'/'contact-shadow-validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
            print(json.dumps(report,indent=2))
        finally:game.close()


if __name__=='__main__':verify()
