"""Startup-only attract loop, using an isolated scene and normal game physics."""
import copy
import random
import time
import pygame as pg
from jumpingjack.campaign import PLAYABLE_LEVELS,TOWERS
from jumpingjack.boss_encounters import LEVELS as BOSS_LEVELS

IDLE_TIME=12.
LEVEL_TIME=12.
FADE_TIME=.4
SEQUENCE_FADE_TIME=.2
NOTICE='DÉMONSTRATION · Clavier, manette ou souris pour revenir au menu'
SEQUENCES=tuple(('level',level) for level in PLAYABLE_LEVELS)+tuple(('boss',level) for level in sorted(BOSS_LEVELS.values()))


def world_sequences(key):
    """The demonstrations of one world: its four levels and its boss."""
    from jumpingjack.world_assets import BY_KEY
    levels=BY_KEY[key].levels
    return tuple(selection for selection in SEQUENCES if selection[1] in levels)


def startup_menu(game):
    if game.state=='controls' and game.menu.controls.mode:return False
    if game.state in ('title','players','about'):return True
    if game.state=='load':return game.menu.origin=='title'
    if game.state=='highscores':return game.score_origin=='title'
    return game.state in ('settings','controls','languages','bezels') and game.menu.origin=='title'


def pad_activity(pad):
    return any((pad.activity,pad.axis,pad.menu_axis,pad.menu_horizontal,pad.jump_held,pad.jump_pressed,
                pad.start_pressed,pad.back_pressed,pad.sound_pressed,pad.fire_pressed,pad.down_held,
                pad.confirm_pressed,pad.cancel_pressed,pad.confirm_held,pad.start_held))


def input_event(event):
    if event.type==pg.MOUSEMOTION:return any(getattr(event,'rel',(0,0)))
    if event.type in (pg.KEYDOWN,pg.KEYUP,pg.MOUSEBUTTONDOWN,pg.MOUSEBUTTONUP,pg.MOUSEWHEEL,
                       pg.JOYBUTTONDOWN,pg.JOYBUTTONUP,pg.CONTROLLERBUTTONDOWN,pg.CONTROLLERBUTTONUP):return True
    if event.type==pg.JOYHATMOTION:return any(event.value)
    # Stick drift is filtered by Gamepads.poll, just like normal menu navigation.
    return False


class Pilot:
    """Plan safe jumps with Hero.update, then aim and shoot at real hurtboxes."""
    def __init__(self):
        self.goal=None;self.next_plan=0.;self.jumps=0;self.shots=0
        self.tower_index=0;self.centering=True;self.glide_until=0.
        self.drop=False

    @staticmethod
    def steer(hero,x):
        error=x-(hero.x+hero.vx*abs(hero.vx)/3500)
        return 1 if error>3 else -1 if error<-3 else 0

    def landing(self,game,target):
        from jumpingjack.main import STEP
        hero=copy.copy(game.hero)
        solids=[p for p in game.collision_platforms() if p.x<hero.x+750 and p.x+p.w>hero.x-100]
        aim=target.x+target.w/2
        for tick in range(190):
            hero.update(STEP,self.steer(hero,aim),False,tick==0,solids)
            if hero.spike_hit:return False
            if game.level_id==3 and tick%4==0 and game.temple_art.flame_source(hero,game.elapsed+tick*STEP):return False
            if tick>1 and hero.grounded:
                return abs(hero.y-target.y)<2 and target.x+14<hero.x<target.x+target.w-14
        return False

    def escape(self,game):
        from jumpingjack.main import STEP
        hero=copy.copy(game.hero)
        solids=[p for p in game.collision_platforms() if p.x<hero.x+750 and p.x+p.w>hero.x-100]
        for tick in range(190):
            hero.update(STEP,1,False,tick==0,solids)
            if hero.spike_hit:return None
            if game.level_id==3 and tick%4==0 and game.temple_art.flame_source(hero,game.elapsed+tick*STEP):return None
            if tick>1 and hero.grounded:return hero.x if hero.x>game.hero.x+120 else None
        return None

    def tower(self,game):
        tower_level=TOWERS[game.level_id]
        hero=game.hero;route=tower_level.route_platforms(game.platforms)
        if self.tower_index>=len(route):return 0,False
        target=route[self.tower_index]
        if not self.centering and hero.grounded and abs(hero.y-target.y)<2:
            self.tower_index+=1;self.centering=True
            if self.tower_index>=len(route):return 0,False
            target=route[self.tower_index]
        if self.centering:
            source=tower_level.START[0] if not self.tower_index else route[self.tower_index-1].x+route[self.tower_index-1].w/2
            axis=self.steer(hero,source)
            if hero.grounded and abs(hero.x-source)<5 and abs(hero.vx)<10 and hero.recovery<=0:
                self.centering=False
                return self.steer(hero,target.x+target.w/2),True
            return axis,False
        return self.steer(hero,target.x+target.w/2),False

    def controls(self,game):
        hero=game.hero;pressed=False;axis=1
        tower=game.level_id in TOWERS
        if game.hero_death.active or game.resurrection.active:
            self.goal=None;self.glide_until=0.;self.tower_index=0;self.centering=True
            return 0,False,False,False,False
        if tower:
            axis,pressed=self.tower(game)
        else:
            if hero.grounded:
                self.goal=None
                if game.elapsed>=self.next_plan and hero.recovery<=0 and not game.solar.active:
                    self.next_plan=game.elapsed+.12
                    candidates=[p for p in game.platforms if not p.spiked and p.x+p.w>hero.x+80
                                and p.x<hero.x+410 and p.x>hero.x-100 and -180<=hero.y-p.y<=195
                                and not (p.x<=hero.x<=p.x+p.w and (p.ground or abs(hero.y-p.y)<3))]
                    candidates.sort(key=lambda p:(p.x, p.ground))
                    for target in candidates[:5]:
                        if self.landing(game,target):
                            self.goal=target.x+target.w/2;pressed=True;break
            if self.goal is not None:axis=self.steer(hero,self.goal)
        if axis:face=axis
        else:face=hero.face
        held=bool(not hero.grounded and hero.x<self.glide_until and game.energy.can_glide)
        solids=game.collision_platforms()
        probe=copy.copy(game.solar);probe.facing=face;probe.crouched=False
        aim_hero=hero
        if not hero.grounded:
            from jumpingjack.main import STEP
            aim_hero=copy.copy(hero)
            for _ in range(18):aim_hero.update(STEP,axis,held,False,solids)
        beam=probe.bounds(aim_hero,solids).inflate(2,2)
        boxes=[]
        for name in ('crocodiles','hoplites','vultures','scorpions','gyrospheres','sharks'):
            for enemy in getattr(game,name,()):
                if enemy.alive:boxes.append(enemy.rect if name=='gyrospheres' else enemy.hurtbox)
        boxes.extend(pg.Rect(round(x-30),round(y-20),60,40) for _,x,y in game.beetles())
        boxes.extend(vase.rect for vase in game.vases if not vase.broken)
        normal_target=any(beam.colliderect(box) for box in boxes)
        probe.crouched=True
        low_beam=probe.bounds(hero,solids).inflate(2,2)
        down=bool(hero.grounded and not (tower and pressed) and ((not normal_target and game.energy.value>=30 and
                                      any(low_beam.colliderect(box) for box in boxes)) or
                                     game.solar.active and game.solar.crouched))
        fire=(game.energy.value>=30 and not game.solar.active and game.solar.cooldown<=0
              and not hero.floating and not held
              and (normal_target or down) and not (tower and pressed))
        if hero.grounded and not tower and (down or fire or game.solar.active and game.solar.powered):
            # Keep the muzzle on its target throughout the windup and emission.
            axis=face if face!=hero.face else 0;pressed=False
        if (not tower and hero.grounded and not pressed and not fire and not game.solar.active
                and any(0<box.left-hero.x<260 and abs(box.centery-(hero.y-27))<110 for box in boxes)):
            escape=self.escape(game)
            if escape is not None:
                crocs=[enemy.hurtbox for enemy in game.crocodiles if enemy.alive
                       and 0<enemy.hurtbox.left-hero.x<260 and abs(enemy.y-hero.y)<120]
                if crocs:
                    right=max(box.right for box in crocs)
                    destinations=[p for p in game.platforms if not p.ground and not p.spiked
                                  and right+30<p.x<hero.x+1100 and abs(hero.y-p.y)<200]
                    landing=min(destinations,key=lambda p:p.x) if destinations else None
                    self.glide_until=max(right+80,landing.x+80 if landing is not None else right+80)
                self.goal=max(escape,self.glide_until+160) if crocs else escape
                axis=1;pressed=True
        if pressed:self.jumps+=1
        if fire:self.shots+=1
        return axis,held,pressed,fire,down


class BossPilot(Pilot):
    """Use the real arena ledges, renewable shards and opposite guard lane."""
    def __init__(self):
        super().__init__();self.air_goal=540.;self.air_wait=0.

    def controls(self,game):
        from jumpingjack.main import STEP
        from jumpingjack.sobek import SHARD_SURFACES
        self.drop=False;hero=game.hero;boss=game.sobek
        if game.hero_death.active or game.resurrection.active:
            self.air_goal=540.;self.air_wait=0.;return 0,False,False,False,False
        if boss.state in ('intro','phase','defeat','done'):return 0,False,False,False,False
        nodes=[game.sobek_platforms[0],*game.sobek_platforms[3:6]]
        support=next((i for i,p in enumerate(nodes) if hero.grounded and abs(hero.y-p.y)<2 and p.x-10<hero.x<p.x+p.w+10),None)
        need=game.energy.value<30;wanted=SHARD_SURFACES[boss.shard_group] if need else (1 if boss.guard=='high' else 2)
        goal=self.air_goal;jump=fire=down=False
        if support is not None:
            if support<wanted:
                target=nodes[support+1];launch=target.x+target.w+(60 if support==0 else 30);goal=launch
                if abs(hero.x-launch)<5 and abs(hero.vx)<15 and hero.recovery<=0:
                    jump=True;self.air_goal=goal=target.x+target.w-30;self.air_wait=.28 if support in (1,2) else 0.
            elif support>wanted:
                goal=nodes[support].x+nodes[support].w+20
                self.air_goal=goal+40 if support==1 else nodes[support-1].x+nodes[support-1].w-30
            elif need:
                sites=[(x,y) for i,x,y in boss.shard_spawns() if boss.shards[i]==0]
                goal=min(sites,key=lambda point:abs(point[0]-hero.x))[0] if sites else 200.
                self.air_goal=goal
            else:
                p=nodes[support];goal=p.x+p.w/2;self.air_goal=goal;fire=hero.face==1
        axis=self.steer(hero,goal)
        if self.air_wait>0:axis=0;self.air_wait=max(0.,self.air_wait-STEP)
        # Actual bolts and minions are used, not a protected rendering pilot.
        for bolt in boss.bolts+getattr(boss,'scorpion_bolts',[]):
            eta=(hero.x-bolt.x)/bolt.vx if abs(bolt.vx)>1 else -1
            if support is not None and 0<eta<.4 and abs(bolt.y+bolt.vy*eta-(hero.y-27))<70:jump=True
        if support==0:
            enemies=[e for e in [boss.minion,*getattr(boss,'scorpions',[])] if e is not None and e.alive and abs(e.x-hero.x)<280]
            if enemies and hero.recovery<=0:
                enemy=min(enemies,key=lambda e:abs(e.x-hero.x))
                if not need:axis=1 if enemy.x>hero.x else -1;fire=True
                else:jump=True
        if boss.save_key in ('m16','pyroclaste'):
            lock=.9 if boss.save_key=='m16' else 1.05
            if boss.state=='aim' and boss.timer>=lock and support is not None:
                fire=down=False
                if support>0:self.drop=jump=True;axis=0;self.air_goal=hero.x
                else:axis=1 if hero.x<570 else -1;self.air_goal=570.
            elif boss.state=='volley':fire=False
        error=goal-(hero.x+hero.vx*abs(hero.vx)/3500)
        if support==wanted and not need and abs(error)<6 and hero.face<0:axis=1
        if support is not None and support>0:fire=fire and axis>=0
        fire=fire and not jump and game.energy.value>=30 and not game.solar.active and game.solar.cooldown<=0
        if jump:self.jumps+=1
        if fire:self.shots+=1
        return axis,False,jump,fire,down


class AttractMode:
    def __init__(self,game,rng=None):
        self.game=game;self.rng=rng or random.Random()
        self.idle=0.;self.elapsed=0.;self.scene=None;self.pilot=None
        self.selection=None;self.acc=0.;self.focused=True;self.world='egypt'
        self.transition=None;self.fade_elapsed=0.;self.fade_duration=0.
        self.fade_from=self.fade_to=self.opacity=0.;self.input_blocked=False
        self.black=pg.Surface((1920,1080),pg.SRCALPHA).convert_alpha()
        self.black.fill((0,0,0,255));game.native_canvas.preload([self.black])

    @property
    def active(self):return self.scene is not None

    def wake(self,fade=False):
        was_active=self.active;self.idle=0.
        if fade:
            if was_active:
                self.input_blocked=True
                if self.transition not in ('exit-out','exit-in'):
                    # The menu is still visible during the first half of entry.
                    self.begin_fade('exit-in' if self.transition=='enter-out' else 'exit-out',
                                    0. if self.transition=='enter-out' else 1.,FADE_TIME)
            return was_active or self.input_blocked
        self.input_blocked=False
        self.dispose_scene()
        return was_active

    def dispose_scene(self):
        self.transition=None;self.opacity=0.
        self.game.menu_music.set_mix_gain(1.)
        self.game.spatial_audio.gain=1.
        was_active=self.active
        if was_active:
            self.scene.spatial_audio.stop();self.scene.gamepads.close()
            self.scene=None;self.pilot=None;self.acc=0.
            # The next demonstration shows the next world, prepared by the menu.
            from jumpingjack.world_assets import ORDER
            world=getattr(self,'world','egypt')
            if hasattr(self.game,'demo_world'):self.game.demo_world=ORDER[(ORDER.index(world)+1)%len(ORDER)]
            self.game.sync_bezel();self.game.sync_menu_music()

    def begin_fade(self,phase,target,duration):
        self.transition=phase;self.fade_elapsed=0.
        self.fade_from=self.opacity;self.fade_to=target
        self.fade_duration=max(.001,duration*abs(target-self.opacity))

    def advance_fade(self,dt):
        self.fade_elapsed+=max(0.,dt)
        progress=1. if self.fade_elapsed+1e-9>=self.fade_duration else self.fade_elapsed/self.fade_duration
        self.opacity=self.fade_from+(self.fade_to-self.fade_from)*progress
        self.update_audio()
        if progress<1:return
        phase=self.transition
        if phase=='enter-out':
            self.game.spatial_audio.stop();self.begin_fade('enter-in',0.,FADE_TIME)
        elif phase=='switch-out':
            self.next_level();self.begin_fade('switch-in',0.,SEQUENCE_FADE_TIME)
        elif phase=='exit-out':
            self.scene.spatial_audio.stop();self.begin_fade('exit-in',0.,FADE_TIME)
        elif phase=='exit-in':self.dispose_scene()
        else:self.transition=None

    def update_audio(self):
        gain=1.-self.opacity
        self.game.menu_music.set_mix_gain(gain)
        self.game.spatial_audio.gain=gain
        owner=self.game if self.transition in ('enter-out','exit-in') else self.scene
        if owner is not None:owner.update_sound_positions()

    def change_sequence(self):
        if self.transition is None:self.begin_fade('switch-out',1.,SEQUENCE_FADE_TIME)

    def start(self,fade=False):
        if self.active:self.wake()
        from jumpingjack.energy import SolarEnergy
        from jumpingjack.solar import SolarRay
        from jumpingjack.rest import RestPose
        from jumpingjack.hero_animation import HeroAnimator
        from jumpingjack.gamepad import Gamepads
        from jumpingjack.menu_confirmation import HoldConfirmation
        from jumpingjack.high_scores import HighScores
        from jumpingjack.savegame import SaveSlots
        from jumpingjack.world_journey import WorldJourney
        # Share immutable art and the GPU renderer; all run state is independent.
        scene=object.__new__(type(self.game));scene.__dict__=self.game.__dict__.copy()
        scene.attract=None;scene.is_attract=True;scene.asset_owner=self.game
        scene.world_journey=WorldJourney()
        scene.energy=SolarEnergy();scene.solar=SolarRay(self.game.solar.effect)
        scene.rest=RestPose();scene.hero_animation=HeroAnimator();scene.rng=random.Random()
        scene.gamepads=Gamepads(False);scene.high_scores=HighScores();scene.saves=SaveSlots()
        scene.menu=copy.copy(self.game.menu);scene.menu.selected=self.game.menu.selected.copy()
        scene.menu.hold=HoldConfirmation();scene.menu.volume_drag=None
        # One world per demonstration: the menu prepared it while idle.
        loaded=getattr(self.game,'loaded_worlds',None)
        demo=getattr(self.game,'demo_world','egypt')
        self.world=demo if loaded is None or demo in loaded else 'egypt'
        scene.new_game();self.scene=scene;self.elapsed=0.;self.acc=0.
        self.next_level()
        self.opacity=0.;self.transition=None
        if fade:self.begin_fade('enter-out',1.,FADE_TIME)

    def next_level(self):
        sequences=world_sequences(getattr(self,'world','egypt'))
        choices=[choice for choice in sequences if choice!=self.selection]
        self.show_selection(self.rng.choice(choices))

    def show_selection(self,selection):
        if selection not in SEQUENCES:raise ValueError('Démonstration inconnue')
        kind,level=selection;self.selection=selection
        self.scene.new_game();self.scene.start_level(level);self.scene.state='play'
        if kind=='boss':self.scene.enter_sobek()
        self.pilot=BossPilot() if kind=='boss' else Pilot();self.acc=0.;self.elapsed=0.

    def update(self,dt,activity=False,simulation_dt=None):
        from jumpingjack.main import STEP
        if not self.focused or not startup_menu(self.game):
            self.wake();return
        if activity:self.wake(fade=True)
        if not self.active:
            if activity or self.input_blocked:
                if not activity:self.input_blocked=False
                return
            # Wait while the next demo world is being prepared: starting the
            # demo closes the loading gate, which would hold the menu.
            loader=self.game.__dict__.get('world_loader')
            if loader is not None and loader.running:return
            self.idle+=dt
            if self.idle+1e-9>=IDLE_TIME:self.start(fade=True)
            return
        if self.transition:
            self.advance_fade(dt);return
        self.elapsed+=dt
        if self.elapsed+1e-9>=LEVEL_TIME:
            self.change_sequence();return
        scene=self.scene
        if scene.state in ('win','game_over'):
            self.change_sequence();return
        step_dt=min(dt,.1) if simulation_dt is None else simulation_dt
        scene.time+=step_dt;self.acc+=step_dt
        while self.acc+1e-9>=STEP:
            axis,held,pressed,fire,down=self.pilot.controls(scene)
            scene.update(STEP,axis,held,pressed,fire=fire,activity=True,down=down,drop=self.pilot.drop)
            self.acc-=STEP
            if scene.state in ('win','game_over') or self.selection[0]=='level' and scene.sobek is not None:
                self.change_sequence();break
            if scene.state!='play':break

    def draw(self,present=True):
        started=time.perf_counter()
        owner=self.game if self.transition in ('enter-out','exit-in') else self.scene
        owner.draw_scene(max(0.,min(1.,self.acc/(1/120))),present=False)
        if self.opacity:
            self.game.native_canvas.blit_faded(self.black,(0,0),self.black.get_rect(),round(self.opacity*255))
        if present:self.game.present_frame(started)
