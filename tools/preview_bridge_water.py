"""Isolated GPU validation and close-up video of the animated alpine stream."""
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
from jumpingjack.bavaria_art import BavariaArt
from jumpingjack.main import level
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas
from jumpingjack.rendering import configure_display
from jumpingjack.pit_darkness import PitDarkness,pit_regions


def preview(video=False):
    os.environ.setdefault('SDL_RENDER_DRIVER','direct3d11')
    os.environ['SDL_RENDER_SCALE_QUALITY']='0'
    pg.init();pg.display.set_mode((1920,1080),pg.SCALED|pg.HIDDEN)
    window=Window.from_display_module();native=NativeCanvas(window);canvas=DesignCanvas(native);writer=None
    try:
        art=BavariaArt.load(ROOT/'assets');darkness=PitDarkness.load();platforms,_=level(9)
        if video:
            import imageio_ffmpeg
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-vf','crop=1280:320:320:760,scale=1920:480',
                '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
                str(ROOT/'output'/'bavaria-bridge-water-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        native.preload(art.images+darkness.images);uploads=native.uploads
        for frame in range(480):
            pg.event.pump();time=frame/60;camera=4200+max(0,frame-240)*.4
            native.begin();art.background(canvas,camera,9)
            for platform in platforms:
                art.platform(canvas,platform,camera,9)
                if platform.kind=='bavarian_bridge':art.water(canvas,platform,camera,time)
            darkness.draw(canvas,pit_regions(platforms,9),9,camera)
            if frame in (0,48):pg.image.save(native.capture(),ROOT/'output'/f'bavaria-bridge-water-{frame:03}.png')
            if writer:writer.stdin.write(pg.image.tobytes(native.capture(),'RGB'))
        if writer:
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
        report=dict(gpu=native.gpu,renderer=configure_display((1920,1080),window.id).renderer,
                    frames=480,new_texture_uploads=native.uploads-uploads,
                    atlas_size=list(art.bridge_water.atlas.get_size()),
                    scope='Bridge scenery only; fixed camera then scrolling, continuous interpolated water animation.')
        (ROOT/'output'/'bavaria-bridge-water-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        assert report['gpu'] and not report['new_texture_uploads'],report
        print(report,flush=True)
    finally:
        if writer and writer.poll() is None:writer.kill();writer.wait()
        native.release();pg.quit()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--video',action='store_true');args=parser.parse_args()
    preview(args.video)
