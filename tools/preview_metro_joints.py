"""Inspect the level-14 viaduct's panel seams on the actual GPU renderer."""
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from pygame._sdl2.video import Window
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas
from jumpingjack.new_york_art import NewYorkArt


def preview():
    import imageio_ffmpeg
    root=Path(__file__).resolve().parents[1];output=root/'output/metro-joints';output.mkdir(exist_ok=True)
    pg.init();pg.display.set_mode((1920,1080),pg.SCALED|pg.HIDDEN)
    native=NativeCanvas(Window.from_display_module());canvas=DesignCanvas(native);writer=None
    try:
        art=NewYorkArt.load(root/'assets');native.preload(art.images);baseline=native.uploads
        for camera,name in ((7000,'first-panel'),(12500,'second-panel')):
            native.begin();art.background(canvas,camera,14,animation_time=.8)
            pg.image.save(native.capture(),output/f'{name}.png')
        writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
            '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
            '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
            str(output/'metro-joints.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        for frame in range(360):
            pg.event.pump();base=6500 if frame<180 else 11900
            camera=base+(frame%180)*1000/179
            native.begin();art.background(canvas,camera,14,animation_time=frame/60)
            writer.stdin.write(pg.image.tobytes(native.capture(),'RGB'))
        writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
        if writer.returncode:raise RuntimeError(errors)
        report=dict(gpu=native.gpu,frames=360,new_texture_uploads=native.uploads-baseline,
                    span_width=980,span_step=960,panel_width=2880,
                    scope='Controlled background scrolling at the two visible level-14 panel joins.')
        (root/'output/metro-joints-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(report,flush=True)
        assert report['gpu'] and not report['new_texture_uploads'],report
    finally:
        if writer and writer.poll() is None:writer.kill();writer.wait()
        native.release();pg.quit()


if __name__=='__main__':preview()
