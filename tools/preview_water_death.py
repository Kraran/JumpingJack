"""Real GPU river entries, underwater crocodile ambush and last-life outcome."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))  # dossier du jeu
import json
from pathlib import Path
import subprocess
import tempfile
import argparse
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP


def preview(corpse=False):
    import imageio_ffmpeg
    output=ROOT/'output/dead-water-review' if corpse else ROOT/'output'
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        g=Game(False,fullscreen=False,settings_path=Path(folder)/'settings.json',saves_path=Path(folder)/'saves',
               highscores_path=Path(folder)/'scores.json')
        writer=None
        try:
            g.sound_on=False;g.gamepads.rumble_enabled=False
            g.startup_intro.close(g.native_canvas)
            events=[];original_sound=g.sound
            def hear(name,x=None):
                events.append((name,g.elapsed));return original_sound(name,x)
            g.sound=hear
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24',
                '-s','960x540','-r','60','-i','-','-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',
                str(output/'hero-water-death-demo.mp4')],stdin=subprocess.PIPE,stderr=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            sections=[];uploads=0
            for name,face,lives in (('right',1,3),('left',-1,3),('game-over',1,1)):
                g.new_game();g.start_level(2);g.state='play';g.lives=lives
                g.hero=Hero(1150.,580.);g.hero.vy=350.;g.hero.vx=face*160.;g.hero.face=face
                g.invuln=100;g.cam=g.prev_cam=650.
                events.clear();seen=set()
                if corpse:
                    g.invuln=0;g.hero=Hero(1150.,350.);g.hero.face=face
                    enemy=g.beetle_motions[0];enemy.x=enemy.px=1125.;enemy.y=enemy.py=323.
                    with patch.object(enemy,'update'):g.update(STEP,0,False,False)
                    assert g.hero_death.kind=='beetle' and g.hero_death.active
                for frame in range(310):
                    pg.event.pump();before=g.native_canvas.uploads
                    for _ in range(2):
                        if g.state=='play':g.update(STEP,0,False,False)
                        g.time+=STEP
                    active=g.hero_death.active;g.draw(1)
                    if active:uploads+=g.native_canvas.uploads-before
                    image=g.capture()
                    if corpse and name=='right' and g.hero_death.kind=='water_fall' and g.hero_death.active:
                        age=g.hero_death.elapsed
                        label='splash' if age<.1 else 'sinking' if .3<age<.4 else 'calm' if .85<age<.95 else None
                        if label and label not in seen:
                            seen.add(label);pg.image.save(image,output/f'hero-water-{label}.png')
                    if not corpse and name=='right' and frame in (20,55,95,150):
                        label={20:'splash',55:'ambush',95:'bite',150:'submerged'}[frame]
                        pg.image.save(image,output/f'hero-water-{label}.png')
                    if name=='game-over' and frame==200:pg.image.save(image,output/'hero-water-game-over.png')
                    writer.stdin.write(pg.image.tobytes(pg.transform.smoothscale(image,(960,540)),'RGB'))
                assert g.hero_death.kind==('water_fall' if corpse else 'water')
                if corpse:
                    assert g.deaths==1 and g.lives==lives-1
                    assert sum(event=='water_entry' for event,_ in events)==1
                    assert not any(event=='crocodile_death' for event,_ in events)
                sections.append(dict(cause=name,lives=g.lives,deaths=g.deaths,state=g.state,duration=g.hero_death.elapsed,
                                     sounds=events.copy()))
            writer.stdin.close();error=writer.stderr.read().decode();code=writer.wait();writer=None
            if code:raise RuntimeError(error)
            report=dict(gpu=g.native_canvas.gpu,new_death_texture_uploads=uploads,sections=sections)
            if corpse:assert uploads==0 and g.native_canvas.gpu
            (output/'hero-water-death-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(report)
        finally:
            if writer:writer.kill();writer.wait()
            g.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--corpse',action='store_true')
    preview(parser.parse_args().corpse)
