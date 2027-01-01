"""Per-step game update for Game: hero, enemies, hazards, pickups and level exit."""
from __future__ import annotations
from jumpingjack.achievements import tally
import math
import pygame as pg
from jumpingjack import movement_audio
from jumpingjack import desert_level,hollywood_levels,sewer_levels,tower_level
from jumpingjack.balance import cycle_multiplier
from jumpingjack.beetle import BeetleDeath,DEATH_TIME
from jumpingjack.campaign import CONFIGS,TOWERS,TERRACED
from jumpingjack.cheat_codes import invincible
from jumpingjack.city_press import LEVELS as PRESS_LEVELS
from jumpingjack.gpu_render import DESIGN
from jumpingjack.shark import POINTS as SHARK_POINTS
from jumpingjack.hades_exit import TartarusExit
from jumpingjack.hero_death import BEETLE_STUN,LASER_IMPACT,LASER_DURATION,LASER_LIMIT,SWORD_DURATION,SWORD_IMPACT,SWORD_LAND,WATER_FALL_DEPTH,FIRE_REACTION,FIRE_DURATION
from jumpingjack.hollywood_bin import LEVELS as BIN_LEVELS
from jumpingjack.hoplite import ATTACK_TIME as HOPLITE_ATTACK_TIME
from jumpingjack.level_geometry import EXIT_MARGIN
from jumpingjack.medallion import position as medallion_position,touches as touches_medallion
from jumpingjack.obelisk import GROUND_Y
from jumpingjack.pit_death import pit_position
from jumpingjack.royal_barrel import LEVELS as BARREL_LEVELS
from jumpingjack.water_death import water_position,AMBUSH_TIME as WATER_AMBUSH_TIME

# Same values as in main.py; tests/test_regressions.py checks that they match.
GOLD=(237,194,105)
VIEW_W=DESIGN[0]


class GameUpdate:
    world_rate=1.
    companion=None
    follow_world=False
    partner_advancing=False

    def enemy_target(self,enemy):
        other=self.companion
        if other is None:return self
        def distance(player):
            return (player.hero.x-enemy.x)**2+(player.hero.y-enemy.y)**2
        return other if distance(other)<distance(self) else self

    def burst(self,x,y,color,n=16):
        for _ in range(n):
            a=self.rng.random()*math.tau; v=self.rng.uniform(35,170)
            self.particles.append([x,y,math.cos(a)*v,math.sin(a)*v,self.rng.uniform(.3,.7),color])

    def update(self,dt,axis,held,pressed,drop=False,fire=False,activity=False,down=False):
        self.timeline.record(self,dt)
        self.update_sound_positions()
        if self.state in ('game_over','win'):return
        if self.malibu_fade and self.state=='play' and self.update_malibu_fade(dt):return
        if self.sobek is not None and self.state=='play' and not self.partner_advancing:self.sobek.update_impacts(dt*self.world_rate)
        if self.resurrection.active:
            if self.state!='play':return
            self.prev_cam=self.cam;self.prev_cam_y=self.cam_y
            self.previous_elapsed=self.elapsed;self.elapsed+=dt
            spawn,finished=self.resurrection.update(dt)
            if spawn:self.respawn_hero()
            if self.resurrection.spawned:self.update_particles(dt)
            self.energy.update_display(dt)
            if finished:
                self.resurrection.active=False;self.menu_gameplay_blocked=True
            return
        if self.hero_death.active:
            if self.state!='play':return
            self.previous_elapsed=self.elapsed;self.elapsed+=dt
            finished=self.hero_death.update(dt)
            if not self.partner_advancing and self.sobek is not None and self.sobek.save_key in ('m16','pyroclaste'):
                self.sobek.update_death_effects(dt,self.collision_platforms())
                if self.sobek.save_key=='m16':self.play_m16_spark_sounds()
            if self.hero_death.kind in ('pit','secret_pit'):
                self.hero.px,self.hero.py=self.hero.x,self.hero.y
                self.hero.x,self.hero.y=pit_position(self.hero_death,self.hero,self.hero_death.elapsed)
                self.prev_cam_y=self.cam_y
            if self.hero_death.kind in ('water','water_fall'):
                if self.hero_death.kind=='water' and self.hero_death.previous_elapsed<WATER_AMBUSH_TIME<=self.hero_death.elapsed:
                    self.sound('crocodile_death')
                self.hero.px,self.hero.py=self.hero.x,self.hero.y
                self.hero.x,self.hero.y=water_position(self.hero_death,self.hero,self.hero_death.elapsed)
                for boundary in ((.55,1.35) if self.hero_death.kind=='water' else ()):
                    if self.hero_death.previous_elapsed<boundary<=self.hero_death.elapsed:self.rumble_death_animation()
            if self.hero_death.electrical or self.hero_death.kind in ('blade','laser','fire','sword'):
                if not self.partner_advancing and self.hero_death.electrical and self.hero_death.kind!='lightning':
                    enemy=self.encounter_vulture() if self.hero_death.kind=='vulture' else None
                    m16_source=self.hero_death.kind=='gyrosphere' and self.sobek is not None and self.sobek.save_key=='m16'
                    if m16_source:
                        enemy=self.sobek.gyros[self.hero_death.index] if self.hero_death.index<8 else None
                    elif self.hero_death.kind=='scorpion' and self.sobek is not None and self.sobek.save_key=='pyroclaste':
                        enemy=self.sobek.scorpions[self.hero_death.index]
                    elif enemy is None and not (self.hero_death.kind=='vulture' and getattr(self.sobek,'save_key',None)=='lohengrin'):
                        enemy={'beetle':self.beetle_motions,'vulture':self.vultures,
                               'scorpion':self.scorpions,'gyrosphere':self.gyrospheres,'shark':self.sharks}[self.hero_death.kind][self.hero_death.index]
                    if enemy is not None:enemy.previous_clock=enemy.clock;enemy.clock+=dt
                    if enemy is not None and self.hero_death.kind=='vulture':enemy.previous_timer=enemy.timer;enemy.timer+=dt
                sword=self.hero_death.kind=='sword'
                if sword and not self.partner_advancing:
                    attacker=self.encounter_hoplite() if self.sobek is not None else self.hoplites[self.hero_death.index]
                else:attacker=None
                if attacker is not None:
                    attacker.previous_state=attacker.state;attacker.previous_timer=attacker.timer
                    if attacker.state=='attack':
                        attacker.timer=min(HOPLITE_ATTACK_TIME,attacker.timer+dt)
                        if attacker.timer>=HOPLITE_ATTACK_TIME:attacker.change('alert')
                fall_dt=dt if self.hero_death.kind in ('laser','fire') else max(0.,min(dt,self.hero_death.elapsed-(SWORD_IMPACT if sword else BEETLE_STUN)))
                if fall_dt:
                    if sword and self.hero_death.elapsed<.38:
                        self.hero.vx=self.hero_death.facing*160*max(0.,1-(self.hero_death.elapsed-SWORD_IMPACT)/.28)
                    self.hero.update(fall_dt,0,False,False,self.collision_platforms(),allow_glide=False)
                else:self.hero.px,self.hero.py=self.hero.x,self.hero.y
                if self.hero_death.kind in ('laser','fire','sword'):
                    death=self.hero_death
                    fire=death.kind=='fire';reaction=FIRE_REACTION if fire else SWORD_LAND if sword else .28
                    if self.hero.grounded and death.elapsed>=reaction and death.landed_at is None:death.landed_at=death.elapsed
                    lost=self.hero.y>(self.world_height+160 if self.tower_config is not None else 850)
                    finished=(death.elapsed>=LASER_LIMIT or
                              death.elapsed>=(FIRE_DURATION if fire else SWORD_DURATION if sword else LASER_DURATION)-1e-9 and
                              (lost or death.landed_at is not None and death.elapsed>=death.duration-1e-9))
                    if fire and finished and death.landed_at is None:
                        death.landed_at=max(FIRE_REACTION,death.elapsed-1.)
                    refresh=(int(death.elapsed/.12+1e-9)!=int(death.previous_elapsed/.12+1e-9) if fire else
                             death.previous_elapsed<LASER_IMPACT<=death.elapsed or
                             death.elapsed>=1.2 and int(death.elapsed*5+1e-9)!=int(death.previous_elapsed*5+1e-9))
                    if not finished and refresh:
                        self.rumble_death_animation()
                self.prev_cam=self.cam
                if self.tower_config is not None:
                    self.cam=self.prev_cam=0.;self.prev_cam_y=self.cam_y
                    self.cam_y+=(self.tower_config.camera_target(self.hero.y)-self.cam_y)*(1-math.exp(-5.8*dt))
                else:
                    target=max(0,min(self.world_length-VIEW_W,self.hero.x-VIEW_W*(.60 if self.in_malibu else .40)))
                    self.cam+=(target-self.cam)*(1-math.exp(-5.8*dt))
            else:
                self.prev_cam=self.cam
                if self.hero_death.kind not in ('pit','secret_pit'):
                    target=max(0,min(self.world_length-VIEW_W,self.hero_death.x-VIEW_W*.5))
                    self.cam+=(target-self.cam)*(1-math.exp(-5.8*dt))
            if self.level_id==2 and self.hero_death.kind not in ('water','water_fall','crocodile') and not self.hero.grounded:
                if desert_level.water_hits(self.hero) and self.hero.y>desert_level.WATER_Y+WATER_FALL_DEPTH:
                    # The life was already deducted by the original attacker.
                    # Continue with impact/submersion only, never a second kill.
                    self.hero_death.begin_water(self.hero,dead=True)
                    self.hero.x,self.hero.y=self.hero_death.hero_x,self.hero_death.hero_y
                    self.hero.px,self.hero.py=self.hero.x,self.hero.y
                    self.gamepads.stop_rumble()
                    self.sound('water_entry',self.hero_death.x);self.rumble_death_animation()
                    finished=False
                elif self.hero.x+12>desert_level.RIVER[0] and self.hero.x-12<desert_level.RIVER[1]:
                    # Short electrical/blade timelines may end before a high
                    # corpse reaches the river. Keep its actual fall running.
                    finished=False
            if self.sobek is not None:self.cam=self.prev_cam=self.cam_y=self.prev_cam_y=0.
            if finished:
                if self.hero_death.kind=='secret_pit':
                    self.finish_secret_descent();return
                final=self.lives==0
                self.hero_death.active=False
                self.gamepads.stop_rumble()
                if final:self.gamepads.rumble('game_over')
                self.finish_death()
                self.menu_gameplay_blocked=True
            return
        if self.temple_exit.active:
            if self.state!='play':return
            self.previous_elapsed=self.elapsed;self.elapsed+=dt
            finished=self.temple_exit.update(dt,self.hero)
            self.hero_animation.update(dt,self.hero,True,self.solar,self.rest)
            self.prev_cam=self.cam
            self.cam+=(self.world_length-VIEW_W-self.cam)*(1-math.exp(-5.8*dt))
            if isinstance(self.temple_exit,TartarusExit):
                self.prev_cam_y=self.cam_y
                self.cam_y*=math.exp(-9*dt)
                self.update_particles(dt)
                if finished:
                    self.temple_exit=TartarusExit()
                    self.enter_sobek()
            elif finished:self.complete_level()
            return
        if self.sobek is not None:
            if self.state=='play':self.update_sobek(dt,axis,held,pressed,drop,fire,activity,down)
            return
        self.previous_elapsed=self.elapsed
        self.elapsed+=dt
        self.update_hades_voice()
        speed_factor=cycle_multiplier(self.cycle);enemy_dt=dt*speed_factor
        self.extra_life_notice=max(0.,self.extra_life_notice-dt)
        solids=self.collision_platforms()
        if not self.follow_world:
            for vase in self.vases:vase.update(dt)
            for motion in self.beetle_motions:
                if motion.index not in self.dead_beetles:
                    target=self.enemy_target(motion)
                    motion.update(enemy_dt,getattr(self,"room_time",self.elapsed)*speed_factor,target.hero,solids,can_attack=target.invuln<=0)
            for death in self.beetle_deaths:death.update(dt)
            self.beetle_deaths[:]=[death for death in self.beetle_deaths if death.age<DEATH_TIME]
        was_resting=self.rest.active
        user_activity=bool(activity or axis or held or pressed or drop or fire or down)
        eligible=(self.hero.grounded and abs(self.hero.vx)<1 and self.hero.recovery<=0
                  and self.hero.drop_elapsed is None and not self.solar.active and self.hero_animation.landing<=0
                  and self.hero.crouch<=0)
        self.rest.update(dt,user_activity,eligible,self.hero.face)
        if was_resting and user_activity:self.wake_blocked=True
        if not self.rest.active and not was_resting and not user_activity:self.wake_blocked=False
        if self.rest.active or was_resting or self.wake_blocked:
            axis=0;held=False;pressed=False;drop=False;fire=False;down=False
            self.crouch_fire=False
            self.hero.vx=0.
        was_grounded=self.hero.grounded
        posture=self.solar.crouched if self.solar.active else down
        self.hero.update(dt,axis,held,pressed,solids,drop=drop,allow_glide=self.energy.can_glide,down=posture)
        if not self.follow_world:
            for animal in self.fauna:animal.update(dt,self.hero,self.sound)
        if self.level_id in (10,14) or self.in_crypt:
            # The doorway is the only exit, including above its roof.
            right_edge=self.world_length-16
            if self.hero.x>=right_edge:
                self.hero.x=right_edge;self.hero.px=min(self.hero.px,right_edge)
                self.hero.vx=min(0.,self.hero.vx)
        if not self.follow_world:
            for guardian in self.vultures:
                previous_state=guardian.state
                # A dive keeps its original movement, duration and animation pace;
                # the cycle multiplier still governs patrol, warning and recovery.
                target=self.enemy_target(guardian)
                guardian.update(enemy_dt if guardian.alive and previous_state!='dive' else dt,
                                target.hero,solids,can_attack=target.invuln<=0)
                if previous_state!='dive' and guardian.state=='dive' and guardian.alive:
                    self.sound('vulture_dive',lambda enemy=guardian:enemy.x)
            for enemy in self.scorpions:
                target=self.enemy_target(enemy)
                bolt=enemy.update(enemy_dt if enemy.alive else dt,target.hero,solids,can_attack=target.invuln<=0)
                if bolt is not None:
                    self.laser_bolts.append(bolt)
                    self.sound('scorpion_shot',bolt.x)
        if self.hero.head_bump:self.sound('bong')
        movement_audio.movement(self,dt)
        for i,(x,y) in enumerate(self.gems):
            if i not in self.taken and abs(self.hero.x-x)<31 and abs(self.hero.y-28-y)<42:
                before=self.energy.value
                self.taken.add(i);tally(self,'shards');self.award_points(10);self.energy.collect();self.burst(x,y,GOLD,12);self.sound('gem',x)
                movement_audio.recharge(self,before)
        if self.in_secret_excursion:self.collect_secret_medallions()
        if not self.in_secret_excursion and self.medallions.available(self.level_id) and touches_medallion(self.hero,self.elapsed,self.medallion_anchor):
            if self.medallions.collect(self.level_id):
                self.level_stats['medallions']+=1
                self.award_points(500)
                x,y=medallion_position(self.elapsed,self.medallion_anchor);self.burst(x,y,GOLD,24);self.sound('medallion',x)
                if self.medallions.redeem_extra_life():
                    self.lives+=1;self.extra_life_notice=3.;self.sound('life')
        if not down or not self.hero.grounded or self.hero.drop_elapsed is not None or self.hero.recovery>0:
            self.crouch_fire=False
        if (fire and down and self.hero.grounded and self.hero.crouch<1-1e-9
                and self.hero.drop_elapsed is None and self.hero.recovery<=0
                and not self.solar.active and self.solar.cooldown<=0):
            self.crouch_fire=True;fire=False
        if self.crouch_fire and self.hero.crouch>=1-1e-9:
            fire=True;self.crouch_fire=False
        movement_audio.update_ray(self,dt,fire)
        self.update_sound_positions()
        if not self.hero.grounded:self.rest.reset()
        self.hero_animation.update(dt,self.hero,was_grounded,self.solar,self.rest)
        if was_grounded and not self.hero.grounded and self.hero.vy<0: self.sound('jump')
        self.prev_cam=self.cam
        if self.tower_config is not None:
            self.cam=self.prev_cam=0.
            self.prev_cam_y=self.cam_y
            self.cam_y+=(self.tower_config.camera_target(self.hero.y)-self.cam_y)*(1-math.exp(-5.8*dt))
        else:
            lookahead=.60 if self.in_malibu else .40
            target=max(0,min(self.world_length-VIEW_W,self.hero.x-VIEW_W*lookahead+self.hero.vx*.24))
            self.cam+=(target-self.cam)*(1-math.exp(-5.8*dt))
            if self.level_id in TERRACED and not self.in_secret_excursion:
                self.prev_cam_y=self.cam_y
                target_y=CONFIGS[self.level_id].floor_height(self.hero.x)-GROUND_Y
                self.cam_y+=(target_y-self.cam_y)*(1-math.exp(-5.8*dt))
        self.invuln=max(0,self.invuln-dt)
        self.notice=max(0,self.notice-dt)
        if not self.follow_world:
            for enemy in self.gyrospheres:
                target=self.enemy_target(enemy)
                enemy.update(enemy_dt if enemy.alive else dt,target.hero,solids,target.cam_y,target.cam)
            for enemy in self.sharks:
                target=self.enemy_target(enemy)
                event=enemy.update(enemy_dt if enemy.alive else dt,target.hero,solids,can_attack=target.invuln<=0)
                if event=='approach':self.sound('shark_spool',lambda enemy=enemy:enemy.x)
                elif event=='charge':self.sound('shark_rush',lambda enemy=enemy:enemy.x)
            for enemy in self.crocodiles:
                target=self.enemy_target(enemy)
                event=enemy.update(enemy_dt if enemy.alive else dt,target.hero,can_attack=target.invuln<=0)
                if event=='warning':self.sound('crocodile',enemy.x)
                elif event=='lunge':self.burst(enemy.x+enemy.facing*35,enemy.y-4,(199,165,108),10)
            for enemy in self.hoplites:
                target=self.enemy_target(enemy)
                enemy.update(enemy_dt if enemy.alive else dt,target.hero,solids,can_attack=target.invuln<=0)
        self.solar_hits()
        for index,obelisk in enumerate(self.obelisks,1):
            if obelisk.update(dt,self.hero) and index>self.check_index:
                self.checkpoint=(obelisk.x+(60 if self.in_malibu else -60),obelisk.y);self.check_index=index;self.notice=3
                self.sound('checkpoint',obelisk.x)
        water_hit=self.level_id==2 and desert_level.water_hits(self.hero)
        pit_limit=self.tower_config.BASE_Y+2 if self.tower_config is not None else desert_level.WATER_Y+2 if self.level_id==2 else GROUND_Y+2
        if (self.level_id==13 and not self.in_sewers and not getattr(self,'is_attract',False)
                and not self.hero.grounded and self.hero.y>GROUND_Y+2
                and sewer_levels.ENTRY_LEFT<self.hero.x<sewer_levels.ENTRY_RIGHT):
            self.enter_sewers();return
        if self.in_secret_olympus and self.hero.y>GROUND_Y+2 and not self.hero.grounded:
            if self.secret_hades is None:self.enter_hades()
            else:self.leave_secret_excursion(completed=False)
            return
        secret_fall=self.secret_entry_fall()
        pit_hit=self.hero.y>pit_limit and not self.hero.grounded and not water_hit and not secret_fall
        hit=pit_hit or self.hero.spike_hit or water_hit
        fire_killer=None
        if self.level_id in (3,4) and not self.in_secret_cave:
            fire_source=self.temple_art.flame_source(self.hero,self.elapsed,
                tower_level.TORCHES if self.level_id==4 else None)
            if fire_source is not None:
                if not hit:fire_killer=fire_source
                hit=True
        laser_killer=None
        enemy_vulnerable=self.invuln<=0 and not invincible(self.cheats)
        for bolt in self.laser_bolts:
            if bolt.update(enemy_dt*self.world_rate,self.hero,solids,can_hit=enemy_vulnerable):
                if not hit:laser_killer=bolt
                hit=True
        self.laser_bolts[:]=[bolt for bolt in self.laser_bolts if bolt.alive]
        environmental_hit=hit;beetle_hit=None
        for x,y in self.enemy_positions():
            if enemy_vulnerable and abs(self.hero.x-x)<32 and abs(self.hero.y-self.hero.body_height/2-y)<self.hero.body_height/2+6:
                hit=True
                if not environmental_hit:
                    beetle_hit=next((m for m in self.beetle_motions if m.index not in self.dead_beetles
                                     and abs(m.x-x)<.01 and abs(m.y-y)<.01),None)
                break
        if enemy_vulnerable and beetle_hit is None:
            # Fast scarabs (high cycles) can cross the hero between two steps.
            swept=next((m for m in self.beetle_motions if m.index not in self.dead_beetles and m.hits(self.hero)),None)
            if swept is not None:
                hit=True
                if not environmental_hit:beetle_hit=swept
        crocodile_hit=next((enemy for enemy in self.crocodiles if enemy.hits(self.hero)),None) if enemy_vulnerable else None
        killer=crocodile_hit if not hit else None
        if crocodile_hit is not None:hit=True
        vulture_hit=next((enemy for enemy in self.vultures if enemy.hits(self.hero)),None) if enemy_vulnerable else None
        vulture_killer=vulture_hit if not hit else None
        if vulture_hit is not None:hit=True
        scorpion_hit=next((enemy for enemy in self.scorpions if enemy.hits(self.hero)),None) if enemy_vulnerable else None
        scorpion_killer=scorpion_hit if not hit else None
        if scorpion_hit is not None:hit=True
        gyro_hit=next((enemy for enemy in self.gyrospheres if enemy.hits(self.hero)),None) if enemy_vulnerable else None
        gyro_killer=gyro_hit if not hit else None
        if gyro_hit is not None:hit=True
        shark_hit=next((enemy for enemy in self.sharks if enemy.hits(self.hero)),None) if enemy_vulnerable else None
        shark_killer=shark_hit if not hit else None
        if shark_hit is not None:hit=True
        hoplite_hit=next((enemy for enemy in self.hoplites if enemy.hits(self.hero)),None) if enemy_vulnerable else None
        hoplite_killer=hoplite_hit if not hit else None
        if hoplite_hit is not None:hit=True
        if hit:
            self.kill_hero(killer,beetle_hit,vulture_killer,laser_killer,scorpion_killer,fire_killer,water_hit,pit_hit,gyro_killer,hoplite_killer,shark=shark_killer)
            if self.hero_death.active or self.resurrection.active or self.state=='game_over':return
        elif self.hero.head_bump:
            self.gamepads.rumble('head_bump')
        elif not was_grounded and self.hero.grounded and not self.hero.landed_gliding and self.hero.impact_vy>100 and self.hero.landing_kind=='land_heavy':
            self.gamepads.rumble('land_heavy')
        if not hit and secret_fall:
            self.begin_secret_descent();return
        if not hit and self.olympus_entry_jump():
            self.enter_secret_olympus();return
        if not hit and self.zeus_entry_jump():
            self.enter_secret_zeus();return
        if not hit and self.malibu_exit_threshold(axis):
            self.malibu_fade=-self.MALIBU_FADE_TIME;return
        if not hit and self.in_sewers:
            if self.sewer_config.completed(self.hero):
                self.complete_sewer();return
        elif not hit and self.in_crypt:
            if axis<0 and self.hero.x<=16:
                self.leave_secret_excursion();return
        elif not hit and self.in_secret_excursion and not (self.in_hades or self.in_malibu):
            if self.hero.x>=self.secret_config.EXIT_X and self.hero.grounded:
                self.leave_secret_excursion();return
        if not self.in_secret_excursion and self.level_id in (3,10,14) and not hit and self.temple_exit.can_start(self.hero):
            self.temple_exit.begin(self.hero);self.solar.reset();self.rest.reset();self.crouch_fire=False
            self.laser_bolts.clear()
        finished=(desert_level.temple_entered(self.hero) if self.level_id==2 else
                  hollywood_levels.completed(self.hero) if self.level_id==20 else
                  self.tower_config.completed(self.hero) if self.tower_config is not None else
                  self.level_id not in (2,3,10,14,*TOWERS) and self.hero.x>=self.world_length+EXIT_MARGIN)
        if self.state=='play' and finished and self.in_hades and not hit:
            if self.tower_config is not None:
                self.temple_exit.begin(self.hero)
                self.solar.reset();self.rest.reset();self.crouch_fire=False
                self.laser_bolts.clear()
                return
            self.complete_hades_stage();return
        if self.state=='play' and finished and not self.in_secret_excursion:
            self.complete_level()
        self.update_particles(dt)
        self.energy.update_display(dt)

    def award_points(self,points):
        points*=cycle_multiplier(self.cycle)
        self.score+=points
        self.level_score+=points

    def complete_level(self):
        first=not self.level_bonus_awarded
        boss_finished=self.sobek is not None and not self.sobek.rewarded
        show_results=first or boss_finished or (getattr(self,'duo_player',False) and self.sobek is not None)
        if not self.level_bonus_awarded:
            self.victory_lives=self.lives
            self.award_points(self.level_id*1000+self.lives*100)
            self.world_totals['life_bonus']+=self.lives*100*cycle_multiplier(self.cycle)
            self.level_bonus_awarded=True
        if show_results:
            if first and self.sobek is None:self.achievements.finish(self.level_id)
            self.victory_started=self.time;self.victory_lives_sounded=0
            if boss_finished:
                self.sobek.rewarded=True;self.level_stats['kills']+=1
                self.achievements.boss(self.sobek.save_key,self.level_id)
            self.menu.selected['win']=0;self.menu.message=''
            self.menu.results_boss=self.sobek is not None
            self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
            self.gamepads.stop_rumble()
        self.state='win'
        if show_results:
            self.autosave()
            self.record_time()
            self.prepare_results_labels()
            self.sound('new_record' if self.new_record else 'win')

    def update_particles(self,dt):
        for p in self.particles:
            p[0]+=p[2]*dt;p[1]+=p[3]*dt;p[3]+=100*dt;p[4]-=dt
        self.particles=[p for p in self.particles if p[4]>0]

    def collision_platforms(self):
        if self.sobek is not None:return self.sobek_platforms
        return self.platforms+[v for v in self.vases if not v.broken] if self.vases else self.platforms

    @property
    def obstacle_sprites(self):
        if self.secret_prop_kind:return getattr(self,self.secret_prop_kind+'_sprites')
        if self.level_id in BIN_LEVELS:return self.bin_sprites
        return self.press_sprites if self.level_id in PRESS_LEVELS else self.barrel_sprites if self.level_id in BARREL_LEVELS else self.vase_sprites

    def enemy_positions(self):
        return [(x,y) for _,x,y in self.beetles()]

    def beetles(self,alpha=1.):
        return [(motion.index,*motion.position(alpha)) for motion in self.beetle_motions if motion.index not in self.dead_beetles]

    def solar_hits(self):
        if not self.solar.emitting:return
        beam=self.solar.bounds(self.hero,self.collision_platforms())
        contact=beam.inflate(2,2)
        for vase in self.vases:
            if not vase.broken and contact.colliderect(vase.rect):
                vase.shatter();tally(self,'props');self.award_points(10)
                if self.secret_prop_kind:self.sound(self.secret_prop_kind+'_break',vase.center)
                elif self.level_id in BARREL_LEVELS:self.sound('barrel',vase.center)
                elif self.level_id in PRESS_LEVELS:self.sound('press_break',vase.center)
                elif self.level_id in BIN_LEVELS:self.sound('bin_break',vase.center)
                elif vase.kind=='vase':self.sound(f'pottery_{vase.index%3}',vase.center)
        for guardian in self.vultures:
            if guardian.alive and beam.colliderect(guardian.hurtbox):
                guardian.ignite();tally(self,'kills');self.award_points(200);self.sound('robot_vulture',guardian.x)
        for enemy in self.crocodiles:
            if enemy.alive and beam.colliderect(enemy.hurtbox):
                enemy.ignite()
                tally(self,'kills')
                self.award_points(100)
        for enemy in self.hoplites:
            if enemy.alive and beam.colliderect(enemy.hurtbox):
                enemy.ignite();tally(self,'kills');self.award_points(100)
                self.sound('knight_destruction' if self.level_id>=9 and not self.in_sewers else 'hoplite_destruction',enemy.x)
        for enemy in self.scorpions:
            if enemy.alive and beam.colliderect(enemy.hurtbox):
                enemy.ignite();tally(self,'kills');self.award_points(300);self.sound('robot_scorpion',enemy.x)
        for enemy in self.sharks:
            if enemy.alive and beam.colliderect(enemy.hurtbox):
                enemy.ignite();tally(self,'kills');self.award_points(SHARK_POINTS);self.sound('robot_scorpion',enemy.x)
        for enemy in self.gyrospheres:
            if enemy.alive and beam.colliderect(enemy.rect):
                enemy.destroy();tally(self,'kills');self.award_points(enemy.points);self.sound('robot_gyrosphere',enemy.x)
                self.burst(enemy.x,enemy.y,(130,224,227),14)
        for i,x,y in self.beetles():
            if beam.colliderect(pg.Rect(round(x-30),round(y-20),60,40)):
                self.dead_beetles.add(i);tally(self,'kills');self.burst(x,y,GOLD,20)
                self.sound('robot_beetle',x)
                self.award_points(100)
                motion=self.beetle_motions[i]
                self.beetle_deaths.append(BeetleDeath(x,y,motion.facing,motion.vx,motion.vy))

