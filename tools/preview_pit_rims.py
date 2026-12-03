"""Native GPU inspection of chipped pit faces in all three playable worlds."""
import argparse
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game,Hero,VIEW_W


def preview(video=False):
    writer=None;observations=[]
    with tempfile.TemporaryDirectory(prefix='jumpingjack-pit-rims-') as directory:
        temporary=Path(directory)
        game=Game(False,fullscreen=False,settings_path=temporary/'settings.json',
                  saves_path=temporary/'saves',highscores_path=temporary/'scores.json')
        try:
            if video:
                import imageio_ffmpeg
                writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                    '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                    '-an','-vf','crop=1280:320:320:760,scale=1920:480',
                    '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
                    str(ROOT/'output'/'pit-rims-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                    creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for stage,index in ((1,0),(3,0),(5,0),(8,5),(9,1),(10,1),(11,0)):
                game.new_game();game.start_level(stage);game.state='play';game.sound_on=False
                left,right=game.pit_regions[index]
                edge=next(edge for edge in game.pit_rims.edges[stage] if edge.x==left and edge.direction==1)
                game.hero=Hero(left-180,edge.y);game.hero.grounded=True;game.invuln=100
                camera=max(0,min(game.world_length-VIEW_W,left-640))
                game.cam=game.prev_cam=camera
                if stage in (8,10):game.cam_y=game.prev_cam_y=edge.y-620
                game.draw(1,present=False)
                game.native_canvas.preload(list(game.native_canvas.primitives.values()))
                uploads=game.native_canvas.uploads
                for frame in range(120):
                    for event in pg.event.get():
                        if event.type==pg.QUIT or event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE:raise KeyboardInterrupt('Preview cancelled')
                    game.cam=game.prev_cam=max(0,min(game.world_length-VIEW_W,camera+40*math.sin(frame*math.tau/120)))
                    game.elapsed=game.previous_elapsed=frame/60
                    game.draw(1,present=True)
                    if frame==60:
                        pg.image.save(game.capture(),ROOT/'output'/f'pit-rims-level{stage:02}-gpu-after.png')
                        with patch.object(game.pit_rims,'draw'):
                            game.draw(1,present=False)
                            pg.image.save(game.capture(),ROOT/'output'/f'pit-rims-level{stage:02}-gpu-before.png')
                        game.draw(1,present=False)
                    if writer:writer.stdin.write(pg.image.tobytes(game.capture(),'RGB'))
                observations.append(dict(level=stage,pit=[left,right],new_texture_uploads=game.native_canvas.uploads-uploads))
                print(observations[-1],flush=True)
            if writer:
                writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
                if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,frames=840,
                        atlas_size=list(game.pit_rims.atlas.get_size()),
                        decorated_edges={stage:len(edges) for stage,edges in game.pit_rims.edges.items()},levels=observations,
                        scope='Scenery inspection with camera motion; collision geometry is unchanged.')
            (ROOT/'output'/'pit-rims-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            assert report['gpu'] and all(not row['new_texture_uploads'] for row in observations),report
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--video',action='store_true');args=parser.parse_args()
    preview(args.video)
