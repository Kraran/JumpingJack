"""Separate resource/geometry audit, unprotected combat pilot and GPU captures."""
import argparse
import json
import math
import os
from pathlib import Path
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def geometry(platform_factory=None):
    from jumpingjack.main import Hero,Platform,STEP
    from jumpingjack.sobek import platforms,SHARD_GROUPS
    solids=(platform_factory or platforms)(Platform);surfaces=[solids[0],*solids[3:]]
    reached={0};routes=[]
    while len(reached)<len(surfaces):
        progress=False
        for i in list(reached):
            source=surfaces[i]
            for x in range(math.ceil(source.x+20),math.floor(source.x+source.w-19),25):
                for axis in (-1,0,1):
                    for delay in (0.,.28,.36):
                        hero=Hero(x,source.y);hero.grounded=True
                        for tick in range(190):
                            hero.update(STEP,axis if tick*STEP>=delay else 0,False,tick==0,solids,allow_glide=False)
                            if tick>2 and hero.grounded:
                                for j,p in enumerate(surfaces):
                                    if abs(hero.y-p.y)<1 and p.x+14<hero.x<p.x+p.w-14 and j not in reached:
                                        reached.add(j);routes.append(dict(source=i,target=j,takeoff=x,axis=axis,steer_delay=delay));progress=True
                                break
        if not progress:raise AssertionError(('Unreachable ledges',reached))
    return dict(reached_surfaces=sorted(reached),routes=routes,
                shard_groups=[len(group) for group in SHARD_GROUPS],glide=False,energy_used=0,
                scope='Geometry only, no enemy avoidance or combat validation.')


def combat(game,cycle,level=4,*,setup=None,finished=None):
    from jumpingjack.main import STEP
    from jumpingjack.sobek import SHARD_SURFACES
    game.new_game();game.start_level(level);game.state='play';game.sound_on=False
    if setup is None:game.enter_sobek()
    else:setup(game)
    game.cycle=cycle;game.invuln=0.;game.energy.reset(0)
    shots=0;lowest=100.;hp_floor=game.sobek.hp;death_trace=[];air_goal=540.;air_wait=0.;stages=set()
    nodes=[game.sobek_platforms[0],*game.sobek_platforms[3:6]]
    for frames in range(120*360):  # noqa: B007 — frames is read after the loop
        if finished is not None and finished(game):break
        if game.state in ('win','game_over'):break
        hero=game.hero;boss=game.sobek
        support=next((i for i,p in enumerate(nodes) if hero.grounded and abs(hero.y-p.y)<2 and p.x-10<hero.x<p.x+p.w+10),None)
        if support is not None:stages.add(support)
        need_energy=game.energy.value<30
        wanted=SHARD_SURFACES[boss.shard_group] if need_energy else (1 if boss.guard=='high' else 2)
        jump=drop=fire=False;goal=air_goal
        # A distant projectile must not freeze navigation forever: dodge actual
        # trajectories and locked aim near the hero, then resume collecting.
        aimed=(boss.state=='aim' and boss.timer>=.5 or boss.state=='volley') and abs(boss.target[0]-hero.x)<100
        incoming=False
        for bolt in boss.bolts:
            eta=(hero.x-bolt.x)/bolt.vx if abs(bolt.vx)>1 else -1
            if 0<eta<.6 and abs(bolt.y+bolt.vy*eta-(hero.y-27))<70:incoming=True
        evading=support is not None and (aimed or incoming)
        if evading:
            platform=nodes[support]
            left,right=(135.,310.) if support==0 else (platform.x+45,platform.x+platform.w-45)
            goal=right if boss.target[0]<(left+right)/2 else left
            air_goal=goal
            fire=not need_energy and support==wanted and hero.face==1
        elif support is not None:
            if support<wanted:
                following=nodes[support+1]
                launch=following.x+following.w+(60 if support==0 else 30)
                goal=launch
                if abs(hero.x-launch)<5 and abs(hero.vx)<15 and hero.recovery<=0:
                    jump=True;air_goal=following.x+following.w-30;goal=air_goal
                    air_wait=.28 if support in (1,2) else 0.
            elif support>wanted:
                if support==1:
                    goal=nodes[support].x+nodes[support].w+20;air_goal=goal+40
                else:
                    goal=nodes[support].x+nodes[support].w+20
                    air_goal=nodes[support-1].x+nodes[support-1].w-30
            elif need_energy:
                sites=[(x,y) for i,x,y in boss.shard_spawns() if boss.shards[i]==0]
                goal=min(sites,key=lambda p:abs(p[0]-hero.x))[0] if sites else (200. if support==0 else 480.)
                air_goal=goal
            else:
                platform=nodes[support];goal=platform.x+platform.w/2
                if boss.state=='aim' and boss.timer>=.5 or boss.state=='volley' or boss.bolts:
                    goal=platform.x+(platform.w-45 if boss.target[0]<platform.x+platform.w/2 else 45)
                air_goal=goal
                fire=hero.face==1 and boss.state not in ('intro','phase','defeat','done')
            if support==0 and boss.minion and boss.minion.alive and abs(boss.minion.x-hero.x)<280 and hero.recovery<=0:
                jump=True;air_goal=goal
        error=goal-(hero.x+hero.vx*abs(hero.vx)/(4800 if hero.grounded else 3500))
        axis=1 if error>5 else -1 if error<-5 else 0
        if air_wait>0:
            axis=0;air_wait=max(0.,air_wait-STEP)
        fire=fire and axis>=0
        if support is not None and hero.recovery<=0:
            for bolt in boss.bolts:
                eta=(hero.x-bolt.x)/bolt.vx if abs(bolt.vx)>1 else -1
                if 0<eta<.4 and abs(bolt.y+bolt.vy*eta-(hero.y-27))<70:
                    jump=True;air_goal=goal
        if jump:fire=False
        if support==0 and boss.minion is not None and boss.minion.alive and game.energy.value>=30 and not game.solar.cooldown:
            axis=1 if boss.minion.x>hero.x else -1
            jump=drop=False;fire=True
        if fire and not axis and hero.face<0:axis=1;fire=False
        # Turn towards Sobek after landing from a leftward jump.
        if support==wanted and not need_energy and abs(error)<6 and hero.face<0:axis=1
        down=False
        if level==16:
            # M-16 locks a continuous beam rather than launching a slow bolt.
            # Drop after lock; do not keep aiming at a moving projectile that
            # does not exist. Use the existing crouch to clear low drones.
            if fire:down=True
            nearby=[g for g in boss.gyros if g is not None and g.alive and math.hypot(g.x-hero.x,g.y-(hero.y-27))<180]
            if nearby and support is not None and boss.state not in ('aim','volley'):
                drone=min(nearby,key=lambda g:abs(g.x-hero.x))
                if game.energy.value>=30 and abs(drone.y-(hero.y-27))<50:
                    axis=1 if drone.x>hero.x else -1;fire=down=True;jump=False
                elif hero.recovery<=0:jump=True
            if boss.state=='aim' and boss.timer>=.65:
                fire=down=False
                if boss.timer>=.9 and support is not None:
                    jump=False
                    if support>0:drop=True;jump=True;axis=0;air_goal=hero.x
                    else:axis=1 if hero.x<300 else -1
            elif boss.state=='volley':fire=False;down=True;jump=False
        if level==20:
            from jumpingjack.pyroclaste import FLAME_WARNING,FLAME_LOCK
            if boss.state=='aim' and boss.timer>=FLAME_WARNING-FLAME_LOCK:
                fire=down=False
                if support is not None:
                    if support>0:drop=jump=True;axis=0;air_goal=hero.x
                    else:axis=1 if hero.x<570 else -1;air_goal=570
            elif boss.state=='volley':fire=False
            nearby=[s for s in boss.scorpions if s is not None and s.alive and abs(s.x-hero.x)<250]
            if nearby and support==0 and boss.state not in ('aim','volley'):
                enemy=min(nearby,key=lambda s:abs(s.x-hero.x))
                if game.energy.value>=30:axis=1 if enemy.x>hero.x else -1;fire=True;jump=drop=False
                elif hero.recovery<=0:jump=True
        if boss.save_key in ('zeus','hades') and support is not None:
            # Use the existing crouch after the upper-body aim has locked.
            duck=(boss.state=='aim' and boss.timer>=.5 or boss.state=='volley') and boss.target[1]<hero.y-40
            for bolt in boss.bolts:
                eta=(hero.x-bolt.x)/bolt.vx if abs(bolt.vx)>1 else -1
                # Hold the duck until the descending projectile clears Jack.
                margin=.15 if boss.save_key=='hades' else 0.
                if -margin<eta<2 and bolt.y+bolt.vy*eta<hero.y-40:duck=True
            ground_threat=(support==0 and boss.minion is not None and boss.minion.alive
                           and abs(boss.minion.x-hero.x)<350)
            if ground_threat and hero.recovery<=0:
                jump=True;drop=down=False;air_goal=goal
                if boss.save_key=='hades' and hero.x>=415 and wanted>0:
                    # Take refuge on the low balcony instead of landing on
                    # the same spot in the path of a pursuing skeleton.
                    air_goal=nodes[1].x+nodes[1].w-30
                    axis=-1
            elif boss.save_key=='hades' and boss.state=='aim' and boss.timer<.5:
                # Settle before lock, leaving room for the descending shot.
                jump=drop=down=fire=False;axis=0
            elif duck:
                down=True;jump=drop=False;axis=0
                fire=not need_energy and support==wanted and hero.face==1
            if not ground_threat and jump and boss.bolts:
                # Finish dodging the current salvo on the supported surface
                # before committing to the next climb under a low overhang.
                jump=False
        before=game.energy.value;deaths=game.deaths
        game.time+=STEP;game.update(STEP,axis,False,jump,drop=drop,fire=fire,down=down)
        if game.energy.value<before-20:shots+=1
        if game.deaths>deaths:death_trace.append(dict(kind=game.hero_death.kind,x=round(hero.x),y=round(hero.y),
            state=boss.state,minion=round(boss.minion.x) if boss.minion else None,energy=game.energy.value))
        lowest=min(lowest,game.energy.value);hp_floor=min(hp_floor,boss.hp)
    return dict(cycle=cycle,state=game.state,seconds=round(frames/120,2),deaths=game.deaths,
                lives=game.lives,shots=shots,lowest_energy=lowest,lowest_boss_hp=hp_floor,
                cheats=list(game.cheats),initial_energy=0,death_trace=death_trace,visited_stages=sorted(stages),
                final_position=[round(game.hero.x),round(game.hero.y)],energy=game.energy.value,
                scope='Unprotected bounded automated pilot, not a human balance verdict.')


def sword_video(game,output,motions=False):
    """Controlled native capture of ignition and real projectile flight."""
    import subprocess
    import imageio_ffmpeg
    import pygame as pg
    from jumpingjack.main import Hero,STEP
    path=output/('ares-painted-combat-v1.mp4' if motions else 'sword-fire-demo.mp4')
    writer=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-loglevel','error',
        '-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r','60','-i','-',
        '-an','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(path)],
        stdin=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    try:
        modes=[('shoot',guard) for guard in ('low','high')]
        if motions:modes += [('invoke','low'),('invoke','high'),
                            ('guard-idle','low'),('guard-shoot','low'),('guard-invoke','low')]
        for mode,guard in modes:
            game.new_game();game.start_level(8);game.state='play';game.enter_sobek()
            game.sound_on=False;game.invuln=0;game.hero=Hero(330,525);game.hero.grounded=True
            boss=game.sobek;boss.state='summon' if mode=='invoke' else 'aim';boss.guard=boss.guard_next=guard
            boss.guard_timer=6.;boss.target=[game.hero.x,game.hero.y-27]
            boss.spawn_x=1120.
            for frame in range(180):
                pg.event.pump()
                for _ in range(2):
                    game.time+=STEP;boss.update_impacts(STEP)
                    if mode.startswith('guard-'):
                        phase=(frame/60+_/120)%1.2
                        boss.state={'guard-idle':'idle','guard-shoot':'aim','guard-invoke':'summon'}[mode]
                        boss.timer=.8;boss.clock+=STEP
                        if phase<.3:boss.guard='low';boss.guard_next='high';boss.guard_warning=.3-phase
                        elif phase<.6:boss.guard=boss.guard_next='high';boss.guard_warning=0.
                        elif phase<.9:boss.guard='high';boss.guard_next='low';boss.guard_warning=.9-phase
                        else:boss.guard=boss.guard_next='low';boss.guard_warning=0.
                    else:boss.update(STEP,game.hero,1)
                    if boss.minion is not None:boss.minion.update(STEP,game.hero,can_attack=False)
                    for bolt in boss.bolts:
                        bolt.update(STEP,game.hero,game.collision_platforms(),can_hit=False,on_impact=boss.fire_impact)
                    boss.bolts=[bolt for bolt in boss.bolts if bolt.alive]
                game.draw(1,present=False)
                capture=pg.transform.smoothscale(game.capture(),(960,540))
                writer.stdin.write(pg.image.tobytes(capture,'RGB'))
    finally:
        writer.stdin.close();errors=writer.stderr.read();code=writer.wait()
    if code:raise RuntimeError(errors.decode(errors='replace'))
    return str(path)


def gpu(game,level=4,video=False,motions=False):
    import pygame as pg
    from jumpingjack.main import STEP,Hero
    output=ROOT/('output/ares' if level==8 else 'output/sobek-shield');output.mkdir(exist_ok=True)
    game.new_game();game.start_level(level);game.state='play';game.enter_sobek();game.sound_on=False
    game.sobek.state='idle';game.invuln=0
    for state in ('idle','guard_low','guard_high','aim','summon','defeat','done'):
        game.sobek.state='idle' if state.startswith('guard_') else state
        game.sobek.guard='high' if state=='guard_high' else 'low'
        game.sobek.timer=2.4 if state in ('defeat','done') else .7
        game.sobek.hp=0 if state in ('defeat','done') else 12
        game.draw(1,present=False)
        pg.image.save(game.capture(),output/f'{state}.png')
        if state in ('guard_low','guard_high'):
            contact=game.sobek.body
            overlay=pg.Surface((1920,1080),pg.SRCALPHA)
            for y,row in enumerate(contact.frame['body_rows']):
                if row is not None:
                    for i in range(0,len(row),2):
                        pg.draw.rect(overlay,(230,60,55,90),(contact.origin_x+row[i],contact.origin_y+y,row[i+1]-row[i],1))
            shield=game.sobek.shield
            for y,row in enumerate(shield.frame['rows']):
                if row is not None:pg.draw.rect(overlay,(50,150,240,160),(shield.origin_x+row[0],shield.origin_y+y,row[1]-row[0],1))
            debug=game.capture();debug.blit(overlay,(0,0));pg.image.save(debug,output/f'contact-mask-{state}.png')
    if level==8:
        for guard in ('low','high'):
            game.sobek.hp=12;game.sobek.guard=game.sobek.guard_next=guard
            game.sobek.guard_warning=0.;game.sobek.guard_timer=4.
            for time in (.05,.3,.75):
                game.sobek.state='aim';game.sobek.timer=time;game.sobek.clock=time
                game.draw(1,present=False)
                pg.image.save(game.capture(),output/f'sword-fire-{guard}-{round(time*100):02}.png')
            game.sobek.change('volley');game.sobek.shots=0;game.sobek.next_shot=0.
            game.sobek.update(STEP,game.hero,1)
            game.draw(1,present=False)
            pg.image.save(game.capture(),output/f'sword-shot-{guard}.png')
            game.sobek.bolts.clear()
    game.sobek.hp=12;game.sobek.state='summon';game.sobek.timer=1.8;game.sobek.spawn_x=560.
    game.sobek.update(STEP,game.hero,1)
    game.draw(1,present=False);pg.image.save(game.capture(),output/'minion.png')
    game.hero=Hero(900,650);game.hero.grounded=True
    game.sobek.minion.x=game.sobek.minion.px=1080.
    game.draw(1,present=False);pg.image.save(game.capture(),output/'frontage.png')
    game.sobek.guard='high';game.hero=Hero(330,525);game.hero.grounded=True
    game.solar.update(.25,game.hero,True,game.energy);game.sobek.ray(game.solar,game.hero,game.collision_platforms())
    game.draw(1,present=False);pg.image.save(game.capture(),output/'solar-hit.png')
    game.solar.reset();game.sobek.minion=None
    game.sobek.state='idle';game.sobek.shard_group=1;game.sobek.shards=[2.]*3+[0.]*3
    game.hero=Hero(210,245);game.hero.grounded=True
    game.solar.update(.25,game.hero,True,game.energy)
    game.draw(1,present=False);pg.image.save(game.capture(),output/'upper-energy.png');game.solar.reset()
    for group in range(4):
        game.sobek.shard_group=group
        game.sobek.shards=[0. if i//3==group%2 else 2. for i in range(6)]
        game.draw(1,present=False)
        pg.image.save(game.capture(),output/f'energy-site-{group}.png')
    from jumpingjack.scorpion import LaserBolt
    game.sobek.bolts=[LaserBolt(690.,360.,-340.,0.,age=.1),
                      LaserBolt(540.,440.,-340.,0.,age=.25),
                      LaserBolt(760.,590.,-340.,0.,age=.4)]
    game.draw(1,present=False);pg.image.save(game.capture(),output/'fireballs.png')
    for values in ((40.,440.,-340.,0.),(400.,540.,-340.,0.),
                   (600.,630.,0.,340.),(720.,530.,0.,340.)):
        bolt=LaserBolt(*values)
        bolt.update(.15,game.hero,game.collision_platforms(),can_hit=False,on_impact=game.sobek.fire_impact)
    for impact in game.sobek.impacts:impact[2]=impact[3]=.16
    game.draw(1,present=False);pg.image.save(game.capture(),output/'fire-impacts.png')
    game.sobek.impacts.clear()
    game.sobek.state='idle';game.sobek.timer=0.
    game.draw(1,present=False);game.native_canvas.preload(list(game.native_canvas.primitives.values()))
    baseline=game.native_canvas.uploads
    for frame in range(720):
        pg.event.pump();game.time+=STEP;game.sobek.clock+=STEP
        game.sobek.update_impacts(STEP)
        if frame%45==0:game.sobek.fire_impact(500.,450.)
        for bolt in game.sobek.bolts:bolt.age+=STEP
        game.sobek.state=('idle','idle','idle','aim','summon','defeat')[frame//120]
        game.sobek.guard='high' if frame//120%2 else 'low'
        game.sobek.timer=.7;game.sobek.hp=12-frame//60
        if level==8 and frame<120:
            game.sobek.state='aim';game.sobek.timer=frame/120
        game.sobek.guard_warning=0.
        if frame//120 in (2,3):
            game.sobek.state='idle'
            game.sobek.guard='low' if frame//120==2 else 'high'
            game.sobek.guard_next='high' if frame//120==2 else 'low'
            game.sobek.guard_warning=.3-(frame%120)/120*.3
        if frame%120==0:game.cycle=(1,2,3,100,2,1)[frame//120]
        game.draw(.5,present=False)
        if frame==300:pg.image.save(game.capture(),output/'shield-changing.png')
    game.sobek.hp=4;game.sobek.phase=2;game.sobek.state='idle'
    game.reset_sobek_attempt();game.draw(1,present=False)
    pg.image.save(game.capture(),output/'after-respawn.png')
    game.sobek.state='idle';game.hero=Hero(720,550);game.hero.grounded=True
    game.draw(1,present=False);pg.image.save(game.capture(),output/'dais-top.png')
    game.update(STEP,0,False,True,drop=True)
    game.draw(1,present=False);pg.image.save(game.capture(),output/'dais-drop-start.png')
    for _ in range(100):game.update(STEP,0,False,False)
    game.draw(1,present=False);pg.image.save(game.capture(),output/'dais-drop-finished.png')
    game.hero=Hero(600,650);game.hero.grounded=True;game.invuln=0
    game.sobek.bolts=[LaserBolt(590.,620.,340.,0.)]
    game.update(STEP,0,False,False)
    for _ in range(16):game.update(STEP,0,False,False)
    game.draw(1,present=False);pg.image.save(game.capture(),output/'fire-impact-hero.png')
    clip=sword_video(game,output,motions) if video else None
    return dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,
                frames=720,new_texture_uploads=game.native_canvas.uploads-baseline,
                sword_video=clip,sword_video_frames=(1260 if motions else 360) if video else 0,
                scope='Controlled GPU pose captures, not combat or geometry validation.')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true')
    parser.add_argument('--level',type=int,choices=(4,8),default=4)
    parser.add_argument('--video',action='store_true');parser.add_argument('--motions',action='store_true')
    args=parser.parse_args()
    if args.video and (not args.gpu or args.level!=8):parser.error('--video nécessite --gpu --level 8')
    if args.motions and not args.video:parser.error('--motions nécessite --video')
    if not args.gpu:
        os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
    from jumpingjack.main import Game
    with tempfile.TemporaryDirectory(prefix='jj-sobek-') as directory:
        private=Path(directory)
        game=Game(not args.gpu,fullscreen=False,settings_path=private/'settings.json',saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            report=gpu(game,args.level,args.video,args.motions) if args.gpu else dict(geometry=geometry(),combat=[combat(game,c,args.level) for c in (1,2,3)])
            prefix='ares' if args.level==8 else 'sobek-shield'
            path=ROOT/f'output/{prefix}-{"gpu" if args.gpu else "gameplay"}-validation.json'
            path.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2),flush=True)
        finally:game.close()


if __name__=='__main__':main()
