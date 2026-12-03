"""Controlled GPU preview of the three approved carved-oak platform styles."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game,Hero,STEP,VIEW_W
from jumpingjack.campaign import TOWERS,TERRACED,CONFIGS
from jumpingjack.bavaria_art import OAK_STYLE_BY_LEVEL


def preview(native=False,video=False):
    writer=None;observations=[]
    with tempfile.TemporaryDirectory(prefix='jumpingjack-oak-') as directory:
        temporary=Path(directory)
        game=Game(not native,fullscreen=False,settings_path=temporary/'settings.json',
                  saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            if video:
                import imageio_ffmpeg
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                    str(ROOT/'output'/'bavaria-oak-platforms-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for level in (9,10,11,12):
                game.new_game();game.start_level(level);game.state='play';game.sound_on=False
                support=(TOWERS[12].route_platforms(game.platforms)[31] if level==12 else
                         next(p for p in game.platforms if not p.ground and p.w==(360 if level==11 else 300)))
                game.hero=Hero(support.x+support.w/2,support.y);game.hero.grounded=True;game.invuln=100
                camera=max(0,min(game.world_length-VIEW_W,game.hero.x-512))
                camera_y=TOWERS[12].camera_target(game.hero.y) if level==12 else (
                         CONFIGS[level].floor_height(game.hero.x)-620 if level in TERRACED else 0.)
                game.cam=game.prev_cam=camera;game.cam_y=game.prev_cam_y=camera_y
                game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                uploads=game.native_canvas.uploads
                for frame in range(120):
                    for event in pg.event.get():
                        if event.type==pg.QUIT or event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE:raise KeyboardInterrupt('Preview cancelled')
                    for _ in range(2):game.time+=STEP;game.update(STEP,0,False,False)
                    pan=60*math.sin(frame*2*math.pi/120)
                    game.cam=game.prev_cam=max(0,min(game.world_length-VIEW_W,camera+(pan if level!=12 else 0)))
                    game.cam_y=game.prev_cam_y=max(0,camera_y+pan) if level==12 else camera_y
                    protection=game.invuln;game.invuln=0
                    try:game.draw(1,present=native)
                    finally:game.invuln=protection
                    if frame==60:pg.image.save(game.capture(),ROOT/'output'/f'bavaria-oak-level{level:02}.png')
                    if writer:writer.stdin.write(pg.image.tobytes(game.capture(),'RGB'))
                bank=game.bavaria_art.oak_platforms[OAK_STYLE_BY_LEVEL[level]]
                assert all(bank.areas[width].size==(round(width*1.5),48) for width in (120,180,240,300,360))
                observations.append(dict(level=level,style=OAK_STYLE_BY_LEVEL[level],deaths=game.deaths,
                    new_texture_uploads=game.native_canvas.uploads-uploads,
                    atlas_size=list(bank.atlas.get_size()),widths=sorted(bank.areas)))
                print(observations[-1],flush=True)
            if writer:
                writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                        frames=480,resident_textures=len(game.native_canvas.textures),levels=observations,
                        scope='Protected stationary hero with camera motion; validates platform art, not combat.')
            (ROOT/'output'/'bavaria-oak-platforms-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            assert all(not row['deaths'] and not row['new_texture_uploads'] for row in observations),report
            if native:assert game.native_canvas.gpu
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true')
    parser.add_argument('--video',action='store_true');args=parser.parse_args()
    preview(args.native_check,args.video)
