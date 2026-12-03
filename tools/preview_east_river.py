"""Hidden-window GPU check and short video of level-13 water and fixed masonry."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from pygame._sdl2.video import Window
from jumpingjack.new_york_art import NewYorkArt
from jumpingjack.main import level
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas
from jumpingjack.rendering import configure_display
from jumpingjack.pit_darkness import PitDarkness,pit_regions
from jumpingjack.pit_rims import PitRims


def preview(video=False):
    os.environ.setdefault('SDL_RENDER_DRIVER','direct3d11')
    os.environ['SDL_RENDER_SCALE_QUALITY']='0'
    pg.init();pg.display.set_mode((1920,1080),pg.SCALED|pg.HIDDEN)
    window=Window.from_display_module();native=NativeCanvas(window);canvas=DesignCanvas(native);writer=None
    try:
        art=NewYorkArt.load(ROOT/'assets');darkness=PitDarkness.load();rims=PitRims.load(ROOT/'assets',level)
        platforms,_=level(13)
        if video:
            import imageio_ffmpeg
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-vf','crop=1920:420:0:660',
                '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
                str(ROOT/'output/east-river-water-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        native.preload(art.images+darkness.images+rims.images);uploads=native.uploads
        frames=[]
        for frame in range(480):
            for event in pg.event.get():
                if event.type==pg.QUIT or event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE:raise KeyboardInterrupt()
            camera=256 if frame<240 else 11456
            time=frame/60
            native.begin();art.background(canvas,camera,13,animation_time=time)
            for platform in platforms:art.platform(canvas,platform,camera,13)
            darkness.draw(canvas,pit_regions(platforms,13),13,camera);rims.draw(canvas,13,camera)
            if frame in (0,48,240,288):
                im=native.capture();pg.image.save(im,ROOT/f'output/east-river-water-{frame:03}.png')
                frames.append(im)
            if writer:writer.stdin.write(pg.image.tobytes(native.capture(),'RGB'))
        if writer:
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
        # Gameplay quay and bridge foundations must not inherit the water's motion.
        stable_ground=all(pg.image.tobytes(a.subsurface((0,930,1920,150)),'RGB')==
                          pg.image.tobytes(b.subsurface((0,930,1920,150)),'RGB')
                          for a,b in ((frames[0],frames[1]),(frames[2],frames[3])))
        moving=all(pg.image.tobytes(a,'RGB')!=pg.image.tobytes(b,'RGB') for a,b in ((frames[0],frames[1]),(frames[2],frames[3])))
        report=dict(gpu=native.gpu,renderer=configure_display((1920,1080),window.id).renderer,
                    frames=480,new_texture_uploads=native.uploads-uploads,atlas_size=list(art.river.atlas.get_size()),
                    ground_stable=stable_ground,water_moves=moving,
                    scope='Scenery only; two fixed cameras, protected bridge pier, preloaded interpolated reflections.')
        (ROOT/'output/east-river-water-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        assert report['gpu'] and not report['new_texture_uploads'] and stable_ground and moving,report
        print(report,flush=True)
    finally:
        if writer and writer.poll() is None:writer.kill();writer.wait()
        native.release();pg.quit()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--video',action='store_true')
    preview(parser.parse_args().video)
