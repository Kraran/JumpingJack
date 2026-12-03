"""Native before/after views of actual blade platforms in levels 13–16."""
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT


def preview():
    import imageio_ffmpeg
    output=ROOT/'output/city-spikes';output.mkdir(exist_ok=True)
    writer=None;scenes=[]
    with tempfile.TemporaryDirectory(prefix='jj-city-spikes-') as directory:
        private=Path(directory)
        g=Game(False,fullscreen=False,settings_path=private/'settings.json',
               saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
                '-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-',
                '-an','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',
                str(output/'city-spikes.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for number in range(13,17):
                g.start_level(number);g.state='play';g.sound_on=False;g.invuln=0
                hazard=next(p for p in g.platforms if p.spiked)
                g.hero=Hero(hazard.x+hazard.w/2,hazard.y);g.hero.grounded=True
                camera=hazard.y-280 if number==16 else hazard.x-440
                def position(value):
                    if number==16:g.cam_y=g.prev_cam_y=value
                    else:g.cam=g.prev_cam=value
                position(camera)
                city=g.new_york_art.platforms
                def previous(canvas,p,cam):
                    canvas.native.blit(city.atlas,canvas.rect((p.x-cam,p.y,p.w,32)),city.areas[p.kind,p.w])
                    if p.spiked:g.spike_sprites.draw(canvas,p,cam)
                with patch.object(city,'draw',side_effect=previous):
                    g.draw(1,present=False);pg.image.save(g.capture(),output/f'level-{number}-before.png')
                g.draw(1,present=False);pg.image.save(g.capture(),output/f'level-{number}-after.png')
                g.native_canvas.preload(list(g.native_canvas.primitives.values()));baseline=g.native_canvas.uploads
                for frame in range(90):
                    pg.event.pump();position(camera+40*math.sin(frame*math.tau/90))
                    g.draw(1,present=False);writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
                scenes.append(dict(level=number,style=hazard.kind,width=hazard.w,
                    attachment_native_y=city.attachments[hazard.kind,hazard.w],
                    new_texture_uploads=g.native_canvas.uploads-baseline))
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,frames=360,scenes=scenes,
                        scope='Controlled camera views of real hazards; no combat replay.')
            (ROOT/'output/city-spikes-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report,flush=True)
            assert report['gpu'] and not any(s['new_texture_uploads'] for s in scenes),report
        finally:
            if writer and writer.poll() is None:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':preview()
