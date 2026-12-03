"""Native GPU close-up of rare sand lifts, with fixed and moving cameras."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game,Hero,VIEW_W
from jumpingjack.terrain import sand_height


def preview(interior=False):
    import imageio_ffmpeg
    writer=None;rows=[]
    with tempfile.TemporaryDirectory(prefix='jj-sand-gusts-') as directory:
        tmp=Path(directory)
        g=Game(False,fullscreen=False,settings_path=tmp/'settings.json',saves_path=tmp/'saves',highscores_path=tmp/'scores.json')
        try:
            g.new_game();g.start_level(2);g.state='play';g.sound_on=False
            gusts=g.desert_art.dune_drifts if interior else g.desert_art.sand_gusts
            stem='dune-drifts' if interior else 'sand-gusts'
            sites=[site for site in gusts.sites if site.x>4000 and sand_height(site.x)>490][:2]
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-vf','crop=1280:480:320:540,scale=1920:720','-c:v','libx264','-preset','veryfast',
                '-crf','18','-pix_fmt','yuv420p',str(ROOT/f'output/{stem}-demo.mp4')],
                stdin=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for index,site in enumerate(sites):
                g.hero=Hero(site.x-120,sand_height(site.x-120));g.hero.grounded=True
                g.cam=g.prev_cam=max(0,min(g.world_length-VIEW_W,site.x-640))
                g.draw(1,present=False);g.native_canvas.preload(list(g.native_canvas.primitives.values()))
                uploads=g.native_canvas.uploads
                for frame in range(240):
                    pg.event.pump()
                    camera=site.x-640+(frame*.28 if index else 0)
                    g.cam=g.prev_cam=camera
                    g.elapsed=g.previous_elapsed=site.start-.6+frame/60
                    g.draw(1,present=False)
                    if frame==round((.6+gusts.DURATION*.5)*60):pg.image.save(g.capture(),ROOT/f'output/{stem}-{index+1}.png')
                    writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
                rows.append(dict(x=site.x,new_texture_uploads=g.native_canvas.uploads-uploads))
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=480,sites=len(gusts.sites),
                        duration=gusts.DURATION,period_per_site=gusts.PERIOD,scenes=rows,
                        scope='Two scenery shots centered on naturally scheduled gusts; first fixed camera, second scrolling.')
            (ROOT/f'output/{stem}-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and len(rows)==2 and not any(row['new_texture_uploads'] for row in rows),report
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--interior',action='store_true')
    preview(parser.parse_args().interior)
