"""Hidden-window GPU check and close-up of the level-13 bridge flag."""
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
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas
from jumpingjack.new_york_art import NewYorkArt
from jumpingjack.rendering import configure_display,pixel


def preview(video=False):
    os.environ.setdefault('SDL_RENDER_DRIVER','direct3d11')
    os.environ['SDL_RENDER_SCALE_QUALITY']='0'
    pg.init();pg.display.set_mode((1920,1080),pg.SCALED|pg.HIDDEN)
    window=Window.from_display_module();native=NativeCanvas(window);canvas=DesignCanvas(native);writer=None
    try:
        art=NewYorkArt.load(ROOT/'assets');camera=11456;flag=art.flag
        if video:
            import imageio_ffmpeg
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-vf','crop=360:240:1480:20,scale=1440:960',
                '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
                str(ROOT/'output/bridge-flag-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        native.preload(art.images);uploads=native.uploads;samples=[]
        left=flag.LEFT-400-pixel(camera*.12)
        for frame in range(360):
            for event in pg.event.get():
                if event.type==pg.QUIT or event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE:raise KeyboardInterrupt()
            native.begin();art.background(canvas,camera,13,animation_time=frame/60)
            if frame in (0,48,96):
                im=native.capture();samples.append(im)
                pg.image.save(im,ROOT/f'output/bridge-flag-{frame:03}.png')
                detail=im.subsurface((left,flag.TOP,flag.WIDTH,flag.HEIGHT))
                pg.image.save(pg.transform.scale(detail,(520,420)),ROOT/f'output/bridge-flag-detail-{frame:03}.png')
            if writer:writer.stdin.write(pg.image.tobytes(native.capture(),'RGB'))
        if writer:
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
        def pixels(im,rect):return pg.image.tobytes(im.subsurface(rect),'RGB')
        pole=(left+24,flag.TOP,10,flag.HEIGHT)
        bridge=(1250,150,650,400)
        cloth=(left+34,flag.TOP,flag.WIDTH-34,flag.HEIGHT)
        pole_stable=all(pixels(im,pole)==pixels(samples[0],pole) for im in samples[1:])
        bridge_stable=all(pixels(im,bridge)==pixels(samples[0],bridge) for im in samples[1:])
        moving=all(pixels(im,cloth)!=pixels(samples[0],cloth) for im in samples[1:])
        report=dict(gpu=native.gpu,renderer=configure_display((1920,1080),window.id).renderer,
                    frames=360,new_texture_uploads=native.uploads-uploads,atlas_size=list(flag.atlas.get_size()),
                    pole_stable=pole_stable,bridge_stable=bridge_stable,cloth_moves=moving,
                    scope='Scenery only; preloaded flag folds and fixed pole, level clock used by the game.')
        (ROOT/'output/bridge-flag-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        assert report['gpu'] and not report['new_texture_uploads'] and pole_stable and bridge_stable and moving,report
        print(report,flush=True)
    finally:
        if writer and writer.poll() is None:writer.kill();writer.wait()
        native.release();pg.quit()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--video',action='store_true')
    preview(parser.parse_args().video)
