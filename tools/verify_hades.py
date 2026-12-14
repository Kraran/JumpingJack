"""Separate protected GPU scenery review and live-enemy horizontal pilots."""
import argparse,json,sys,tempfile,subprocess
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game,Hero,ROOT,STEP
from jumpingjack.hades_levels import LEVELS


def enter(game,stage=1):
    game.new_game();game.start_level(8);game.state='play';game.sound_on=False
    game.enter_secret_olympus();game.enter_hades()
    if stage!=1:
        game.secret_hades['stage']=stage;game.reset(preserve_energy=True);game.state='play'


def preview(output):
    import imageio_ffmpeg
    from jumpingjack.savegame import capture,validate
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-hades-gpu-') as directory:
        root=Path(directory);g=Game(False,fullscreen=False,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json');writer=None
        try:
            g.startup_intro.close(g.native_canvas);enter(g);g.invuln=99
            for _ in range(120):g.update(STEP,0,False,False)
            g.draw(1,present=False);g.native_canvas.preload(list(g.native_canvas.primitives.values()))
            reports=[]
            writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error','-f','rawvideo',
                '-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-an','-vf','scale=960:540',
                '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',str(output/'hades-parallax.mp4')],
                stdin=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            for stage,config in LEVELS.items():
                if stage!=1:
                    g.complete_hades_stage();validate(capture(g));g.continue_hades()
                g.invuln=0;g.hero=Hero(*config.START);g.hero.grounded=True
                if stage==4:
                    samples=[('base',0,config.HEIGHT-720,*config.START)]
                    p=config.LEDGES[22];samples.append(('middle',0,config.camera_target(p[1]),p[0]+p[2]/2,p[1]))
                    samples.append(('summit',0,0,*config.SUMMIT))
                else:
                    samples=[('start',0,0,360,620),('medallion',config.MEDALLION[0]-850,0,config.MEDALLION[0],220),
                             ('exit',config.LENGTH-1280,0,config.LENGTH-90,620)]
                    samples += [(f'pit-{i+1}',a[1]-500,0,a[1]-100,620) for i,(a,b) in enumerate(zip(config.FLOORS,config.FLOORS[1:]))]
                for name,camera,vertical,x,y in samples:
                    g.cam=g.prev_cam=camera;g.cam_y=g.prev_cam_y=vertical
                    g.hero=Hero(x,y);g.hero.grounded=True;g.draw(1,present=False)
                    pg.image.save(g.capture(),output/f'H{stage}-{name}.png')
                g.native_canvas.preload(list(g.native_canvas.primitives.values()));uploads=g.native_canvas.uploads
                with patch('pygame.image.load',side_effect=AssertionError('late image')),\
                     patch('pygame.transform.smoothscale',side_effect=AssertionError('late resize')),\
                     patch('pygame.transform.rotate',side_effect=AssertionError('late rotation')):
                    for frame in range(180):
                        pg.event.pump();g.elapsed=g.previous_elapsed=frame/60
                        if stage==4:
                            g.cam_y=g.prev_cam_y=(config.HEIGHT-720)*(1-frame/179)
                        else:g.cam=g.prev_cam=(config.LENGTH-1280)*frame/179
                        g.draw(1,present=False);writer.stdin.write(pg.image.tobytes(g.capture(),'RGB'))
                reports.append(dict(stage=stage,views=len(samples),frames=180,new_texture_uploads=g.native_canvas.uploads-uploads))
                assert reports[-1]['new_texture_uploads']==0
            # Script the final blow for the scenery preview. The combat pilot
            # below independently plays the fight with ordinary controls.
            g.cam_y=g.prev_cam_y=0
            for tick in range(600):
                g.update(STEP,0,False,False)
                if tick==240:
                    g.draw(1,present=False);pg.image.save(g.capture(),output/'doors.png')
                if g.sobek is not None:break
            assert g.sobek.save_key=='hades'
            g.draw(1,present=False);pg.image.save(g.capture(),output/'arena.png')
            g.sobek.hp=0;g.sobek.change('defeat')
            for _ in range(400):
                g.update(STEP,0,False,False)
                if g.state=='win':break
            assert g.continue_hades() and not g.in_secret_excursion and g.level_id==8
            g.draw(1,present=False);pg.image.save(g.capture(),output/'return-08.png');validate(capture(g))
            writer.stdin.close();errors=writer.stderr.read().decode(errors='replace');writer.wait()
            if writer.returncode:raise RuntimeError(errors)
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,stages=reports,
                        returned_to_level08=True,scope='Controlled camera/hero GPU review; not combat balance.')
            (output/'verification.json').write_text(json.dumps(report,indent=2));print(report,flush=True)
        finally:
            if writer is not None and writer.poll() is None:writer.kill();writer.wait()
            g.close()


def tower_combat(g):
    """Use actual run-ups and jumps, live guards, zero initial energy."""
    import math
    enter(g,4);g.invuln=0;g.energy.value=0
    config=LEVELS[4];route=[p for p in g.platforms if p.kind=='hades_ledge']
    route.pop(-2)  # Optional medallion alcove before the summit in LEDGES.
    route.pop(-2)  # Take the left approach to the shared threshold.
    phase='position';planned=None;deaths=0;shots=0;highest=0
    for tick in range(120*360):  # noqa: B007 - tick is included in the final report.
        h=g.hero;axis=0;jump=False
        if g.hero_death.active or g.resurrection.active:
            phase='position';planned=None
        elif h.grounded:
            target=next((p for p in route if p.y<h.y-2),None)
            if target is None:
                axis=1 if config.SUMMIT[0]-h.x>5 else -1 if config.SUMMIT[0]-h.x<-5 else 0
            else:
                highest=max(highest,route.index(target))
                support=next(p for p in g.platforms if p.kind in ('hades_floor','hades_ledge') and abs(h.y-p.y)<1 and p.x-10<=h.x<=p.x+p.w+10)
                if planned is not target:
                    planned=target;phase='position'
                    direction=-1 if support.kind=='hades_floor' or target.x<support.x else 1
                    launch=(target.x+target.w+70 if support.kind=='hades_floor' else
                            support.x+support.w-28 if direction==1 else support.x+28)
                    runup=launch-direction*min(110,support.w-75)
                if phase=='position':
                    error=runup-(h.x+h.vx*abs(h.vx)/4800)
                    axis=1 if error>3 else -1 if error<-3 else 0
                    if abs(h.x-runup)<7 and abs(h.vx)<20 and h.recovery<=0:phase='launch'
                else:
                    axis=direction
                    jump=h.x>=launch if direction==1 else h.x<=launch
        elif planned is not None:
            landing=planned.x+75 if direction==1 else planned.x+planned.w-75
            error=landing-(h.x+h.vx*abs(h.vx)/3500)
            axis=1 if error>4 else -1 if error<-4 else 0
        future=(h.y-40 if h.grounded and not jump else h.y+(-790 if jump else h.vy)*.18+.5*1550*.18**2-40)
        enemies=[(e.x,e.y-35) for e in g.hoplites if e.alive]
        enemies += [(e.x+e.vx*.18,e.y+e.vy*.18) for e in g.gyrospheres if e.alive]
        targets=[(x,y) for x,y in enemies if abs(x-h.x)<600 and abs(y-future)<38]
        fire=False
        if targets and g.energy.value>=30 and not g.solar.active and g.solar.cooldown<=0:
            x,y=min(targets,key=lambda p:math.hypot(p[0]-h.x,p[1]-future));aim=1 if x>=h.x else -1
            if h.grounded:axis=aim;fire=True
            else:fire=aim==(axis or h.face)
        shots+=int(fire);g.time+=STEP;g.update(STEP,axis,False,jump,fire=fire)
        if g.deaths>deaths:deaths=g.deaths
        if g.sobek is not None or g.state in ('win','game_over'):break
    return dict(hades_stage=4,state=g.state,entered_arena=getattr(g.sobek,'save_key',None)=='hades',frames=tick+1,
                deaths=g.deaths,lives=g.lives,highest_target=highest,shots=shots,energy=g.energy.value,
                initial_energy=0,initial_protection=False,enemies_active=True,glide_used=False,
                checkpoint=g.check_index,hero=[g.hero.x,g.hero.y],scope='Bounded unprotected ascent pilot, not a human balance verdict.')


def combat(output):
    from tools.verify_greek_gameplay import replay
    with tempfile.TemporaryDirectory(prefix='jj-hades-combat-') as directory:
        root=Path(directory);g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
        try:
            results=[]
            for stage in (1,2,3):
                def setup(game,stage=stage):
                    game.enter_secret_olympus();game.enter_hades();game.secret_hades['stage']=stage
                    game.reset();game.state='play';game.energy.value=0
                r=replay(g,8,setup=setup,finished=lambda game:game.secret_hades['completed'])
                r.update(hades_stage=stage,completed=g.secret_hades['completed'],initial_energy=0,
                         scope='Bounded unprotected live-enemy pilot; not a human balance verdict.')
                results.append(r)
            r=tower_combat(g);results.append(r);print(r,flush=True)
            from tools.verify_sobek import combat as fight
            def setup_boss(game):
                enter(game,4)
                game.rng.seed(17)
                game.enter_sobek()
            for cycle in (1,2,3):
                result=fight(g,cycle,8,setup=setup_boss)
                result['boss']='hades'
                result['returned_to_level08']=g.continue_hades() and not g.in_secret_excursion and g.level_id==8
                results.append(result)
            (output/'combat.json').write_text(json.dumps(results,indent=2));print(results,flush=True)
        finally:g.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true');parser.add_argument('--combat',action='store_true')
    args=parser.parse_args();output=ROOT/'output/hades';output.mkdir(exist_ok=True)
    if args.gpu:preview(output/'gpu')
    if args.combat:combat(output)
