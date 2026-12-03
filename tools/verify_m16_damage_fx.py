"""Controlled native damage comparison and actual final-hit explosion preview."""
import sys,tempfile,json,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
ROOT=Path(__file__).resolve().parents[1]

def main():
    import pygame as pg
    import imageio_ffmpeg
    from jumpingjack.main import Game,Hero,STEP
    out=ROOT/'output/m16/damage-explosion-v1';out.mkdir(exist_ok=True)
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory(prefix='jj-m16-fx-') as directory:
        private=Path(directory)
        g=Game(False,fullscreen=False,settings_path=private/'settings',saves_path=private/'saves',highscores_path=private/'scores')
        try:
            g.new_game();g.start_level(16);g.state='play';g.enter_sobek();g.sound_on=False
            g.hero=Hero(260,385);g.hero.grounded=True;boss=g.sobek;boss.state='idle';boss.guard_timer=6
            g.draw(1,present=False);g.native_canvas.preload(list(g.native_canvas.primitives.values()));baseline=g.native_canvas.uploads
            silent=out/'damage-and-explosion-silent.mp4';path=out/'damage-and-explosion-v4.mp4'
            writer=subprocess.Popen([ffmpeg,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r','60','-i','-',
                '-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(silent)],stdin=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            captures=set();uploads=0
            try:
                for frame in range(672):
                    pg.event.pump()
                    if frame<480:boss.hp=4-frame//120;boss.clock+=1/60
                    else:
                        if frame==480:
                            boss.hp=1;boss.phase=2;boss.guard=boss.guard_next='low';boss.state='idle';boss.guard_timer=6
                            g.solar.elapsed=.16;g.solar.powered=True
                        for _ in range(2):g.time+=STEP;g.update(STEP,0,False,False)
                    g.draw(1,present=False)
                    if frame<480 and boss.damage_arc_frame() is not None and boss.hp not in captures:
                        pg.image.save(g.capture(),out/f'arcs-{boss.hp}hp.png');captures.add(boss.hp)
                    if frame in (485,497,515,545,600,650):pg.image.save(g.capture(),out/f'explosion-{frame-480:03}.png')
                    if frame==650:uploads=g.native_canvas.uploads-baseline
                    writer.stdin.write(pg.image.tobytes(pg.transform.smoothscale(g.capture(),(960,540)),'RGB'))
            finally:writer.stdin.close();code=writer.wait()
            if code:raise RuntimeError('Export vidéo impossible')
            subprocess.run([ffmpeg,'-y','-loglevel','error','-i',str(silent),'-i',str(ROOT/'assets/audio/m16-explosion-v1.wav'),
                '-filter_complex','[1:a]adelay=8000|8000,apad=whole_dur=11.2[a]','-map','0:v','-map','[a]','-t','11.2',
                '-c:v','copy','-c:a','aac',str(path)],check=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            report=dict(renderer=g.presentation.renderer,gpu=g.native_canvas.gpu,frames=672,effect_new_texture_uploads=uploads,
                        hp_samples=sorted(captures),state=g.state,video=str(path),
                        scope='Controlled HP/clock display then actual lethal solar hit; same explosion audio mixed at impact for preview, not loopback recording.')
            (out/'gpu-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
        finally:g.close()

if __name__=='__main__':main()
