"""Shared integration for the five boss arenas; level entities stay intact."""
from jumpingjack.gpu_render import draw
from jumpingjack import movement_audio
from jumpingjack.achievements import tally
from jumpingjack.cheat_codes import invincible
from jumpingjack.sobek import START,FLOOR


class SobekGame:
    def arena_start(self):
        if getattr(self,'duo_player',False) and self.character=='jenny':
            return START[0]-64,START[1]
        return START

    def ray_obstacles(self):
        solids=self.collision_platforms()
        boss=self.sobek
        if boss is None:return solids
        shield=boss.shield
        return solids+([boss.body] if boss.hp>0 else [])+([shield] if shield is not None else [])

    def enter_sobek(self):
        self.timeline.clear(self)
        from jumpingjack.main import Hero,Platform
        encounter=self.encounter_class()
        if encounter is None:raise ValueError(f'Boss indisponible au niveau {self.level_id}')
        fresh=True
        if getattr(self,'duo_player',False):
            self.sobek,fresh=self.duo.arena(self,encounter)
            self.boss_ray_touched=False
            # Leave projectiles and effects in the room the other hero may still occupy.
            self.laser_bolts=[];self.beetle_deaths=[]
        else:self.sobek=encounter(self.rng.randrange(1,0xffffffff))
        self.sobek_platforms=self.sobek.arena_platforms(Platform)
        seen=self.achievements.seen
        if self.sobek.save_key in ('zeus','hades'):
            self.timer_offset=self.elapsed
            self.achievements.discover(12 if self.sobek.save_key=='zeus' else 13)
        self.hero=Hero(*self.arena_start());self.hero.grounded=True
        self.hero_animation.reset();self.solar.reset();self.rest.reset()
        self.laser_bolts.clear();self.particles.clear();self.beetle_deaths.clear()
        self.cam=self.prev_cam=self.cam_y=self.prev_cam_y=0.
        self.checkpoint=START;self.invuln=2.4
        if self.sobek.save_key=='zeus' and self.achievements.seen!=seen:self.sound('secret_discovery')
        else:self.sound('checkpoint',300.)
        if fresh:self.boss_voice('intro')
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False

    def encounter_class(self,level_id=None):
        if level_id is None and self.in_hades and self.secret_hades['stage']==4:
            from jumpingjack.hades import Hades
            return Hades
        if level_id is None and getattr(self,'in_secret_zeus',False):
            from jumpingjack.zeus import Zeus
            return Zeus
        from jumpingjack.boss_encounters import encounter_class
        return encounter_class(self.level_id if level_id is None else level_id)

    def encounter_hoplite(self):
        return self.sobek.minion if self.sobek is not None and self.sobek.minion_kind=='hoplites' else None

    def encounter_vulture(self):
        return getattr(self.sobek,'vulture',None)

    def play_m16_spark_sounds(self):
        sources=self.sobek._spark_sounds;self.sobek._spark_sounds=[]
        for x in sources:self.sound('m16_laser_impact',x)

    def reset_sobek_attempt(self):
        from jumpingjack.main import Hero
        if not getattr(self,'duo_player',False):
            previous=self.sobek
            self.sobek=type(previous)(previous.rng)
            self.sobek.hp=previous.hp
            self.sobek.phase=max(previous.phase,2 if previous.hp<=previous.phase_threshold else 1)
            self.sobek.guard=self.sobek.guard_next=previous.guard
            self.sobek.rewarded=previous.rewarded
            if not previous.hp:self.sobek.state='defeat'
        self.hero=Hero(*self.arena_start());self.hero.grounded=True
        self.hero_animation.reset();self.solar.reset();self.rest.reset();self.energy.refill()
        self.cam=self.prev_cam=self.cam_y=self.prev_cam_y=0.
        self.invuln=2.4;self.wake_blocked=False;self.crouch_fire=False

    def update_sobek(self,dt,axis,held,pressed,drop,fire,activity,down):
        boss=self.sobek
        self.previous_elapsed=self.elapsed;self.elapsed+=dt
        self.extra_life_notice=max(0.,self.extra_life_notice-dt)
        self.invuln=max(0.,self.invuln-dt)
        self.cam=self.prev_cam=self.cam_y=self.prev_cam_y=0.
        self.rest.reset();self.wake_blocked=False
        if boss.state=='intro':
            if fire or pressed or activity:boss.timer=max(boss.timer,2.4)
            axis=0;held=pressed=drop=fire=down=False
        if boss.state in ('phase','defeat','done'):fire=False
        solids=self.collision_platforms();was_grounded=self.hero.grounded
        self.hero.update(dt,axis,held,pressed,solids,drop=drop,allow_glide=self.energy.can_glide,
                         down=self.solar.crouched if self.solar.active else down)
        if self.invuln<=0 and not invincible(self.cheats) and boss.hits(self.hero):
            if boss.save_key=='zeus':
                side=1 if self.hero.x<=boss.x else -1
                self.kill_hero(lightning=(self.hero.x+side*28,self.hero.y-30))
            elif boss.save_key=='m16':self.kill_hero(gyrosphere=boss.electric_source(self.hero))
            else:self.kill_hero(fire=(boss.x,self.hero.y-30))
            return
        if self.hero.head_bump:self.sound('bong')
        if was_grounded and not self.hero.grounded and self.hero.vy<0:self.sound('jump')
        movement_audio.movement(self,dt)
        if not down or not self.hero.grounded:self.crouch_fire=False
        if fire and down and self.hero.grounded and self.hero.crouch<1-1e-9 and not self.solar.active:
            self.crouch_fire=True;fire=False
        if self.crouch_fire and self.hero.crouch>=1-1e-9:fire=True;self.crouch_fire=False
        movement_audio.update_ray(self,dt,fire)
        self.hero_animation.update(dt,self.hero,was_grounded,self.solar,self.rest)
        # Both heroes interact with the same arena during a single simulation step.
        hero_dt=dt
        dt*=getattr(self,'world_rate',1.)
        duo=getattr(self,'duo_player',False)
        busy=self.solar.active or (duo and any(p.sobek is boss and p.solar.active for p in self.duo.players))
        boss.update(dt,self.hero,self.cycle,busy)
        if boss.save_key=='m16':boss.update_laser_sparks(dt,solids);self.play_m16_spark_sounds()
        before=self.energy.value
        for x,y in boss.collect(self.hero,self.energy):
            tally(self,'shards')
            self.sound('gem',x);self.burst(x,y,(240,189,76),8)
        movement_audio.recharge(self,before)
        if duo:
            # A partner's idle ray must not rearm the same shot every frame.
            boss.ray_active=self.solar.active
            boss.ray_touched=self.solar.emitting and getattr(self,'boss_ray_touched',False)
        boss.ray(self.solar,self.hero,solids)
        if duo:self.boss_ray_touched=boss.ray_touched
        vulnerable=self.invuln<=0 and not invincible(self.cheats)
        minion=boss.minion
        if minion is not None and boss.state not in ('intro','phase','defeat','done'):
            event=minion.update(dt,self.hero,can_attack=self.invuln<=0)
            if event=='warning' and boss.minion_kind=='crocodiles':self.sound('crocodile',minion.x)
            if vulnerable and minion.hits(self.hero):
                if boss.minion_kind=='hoplites':self.kill_hero(hoplite=minion)
                else:self.kill_hero(crocodile=minion)
                return
        bird=getattr(boss,'vulture',None)
        if bird is not None and boss.state not in ('intro','phase','defeat','done'):
            previous=bird.state;bird.update(dt,self.hero,solids,can_attack=self.invuln<=0)
            if previous!='warning' and bird.state=='warning':self.sound('vulture_dive',bird.x)
            if vulnerable and bird.hits(self.hero):self.kill_hero(vulture=bird);return
        if boss.save_key=='m16' and boss.state not in ('intro','phase','defeat','done'):
            from jumpingjack.m16 import SPAWN_GRACE
            boss.update_gyros(dt,self.hero,solids,self.invuln<=0)
            hit=next((g for g in boss.gyros if g is not None and g.clock>=SPAWN_GRACE and g.hits(self.hero)),None)
            if vulnerable and hit is not None:self.kill_hero(gyrosphere=hit);return
            impact=boss.laser_impact(self.hero,solids)
            if impact is not None:
                boss.hero_laser_spark(impact)
                self.play_m16_spark_sounds()
                if vulnerable:self.kill_hero(laser=impact);return
        if boss.save_key=='pyroclaste' and boss.state not in ('intro','phase','defeat','done'):
            boss.update_scorpions(dt,self.hero,solids,self.invuln<=0)
            for enemy in boss.scorpions:
                if vulnerable and enemy is not None and enemy.hits(self.hero):
                    self.kill_hero(scorpion=enemy);return
            for bolt in boss.scorpion_bolts:
                if bolt.update(dt,self.hero,solids,can_hit=vulnerable,on_impact=boss.fire_impact) and vulnerable:
                    self.kill_hero(laser=bolt);return
            boss.scorpion_bolts=[b for b in boss.scorpion_bolts if b.alive]
            if vulnerable and boss.flame_hits(self.hero,solids):
                self.kill_hero(fire=(self.hero.x,self.hero.y-30));return
        for bolt in boss.bolts:
            hit=bolt.update(dt,self.hero,solids,on_impact=boss.fire_impact)
            if hit and vulnerable:
                if boss.save_key=='zeus':self.kill_hero(lightning=(bolt.x,bolt.y))
                else:self.kill_hero(fire=(bolt.x,bolt.y))
                boss.bolts.clear();return
        boss.bolts=[b for b in boss.bolts if b.alive]
        for event in boss.events:
            if event in ('minion_burn','air_burn','gyro_burn','robot_burn'):tally(self,'kills')
            sound={'guard':'sobek_guard','parry':'sobek_parry','aim':'sobek_aim','shot':'sobek_shot',
                   'summon':'sobek_summon','spawn':'crocodile','hit':'sobek_hit',
                   'phase':'sobek_phase','defeat':'sobek_defeat','minion_burn':'sobek_hit'}.get(event)
            if boss.minion_kind=='hoplites':
                if event=='spawn':sound=None
                elif event=='minion_burn':sound='hoplite_destruction'
            if boss.save_key=='zeus':
                if event=='aim':sound='m16_laser_charge'
                elif event=='shot':sound='scorpion_shot'
                elif event=='defeat':sound='sobek_defeat'
            if boss.save_key=='lohengrin':
                if event=='minion_burn':sound='knight_destruction'
                elif event=='air_burn':sound='robot_vulture'
            if boss.save_key=='m16':
                if event=='gyro_burn':sound='robot_gyrosphere'
                elif event=='laser':sound='scorpion_shot'
                elif event=='laser_charge':sound='m16_laser_charge'
                elif event=='defeat':sound='m16_explosion'
            if boss.save_key=='pyroclaste':
                if event=='flame':sound='pyroclaste_flame'
                elif event=='defeat':sound='pyroclaste_inferno'
                elif event=='robot_shot':sound='scorpion_shot'
                elif event=='robot_burn':sound='robot_scorpion'
                elif event=='spawn_robot':sound='sobek_summon'
            if sound:
                position=(bird.x if event=='air_burn' and bird is not None else
                          boss.spawn_x if event=='spawn' else minion.x if event=='minion_burn' and minion is not None else boss.x)
                self.sound(sound,position)
            if event=='fury':self.fury_voice(boss.fire_rate())
            elif event=='defeat':self.boss_voice('defeat')
            if event=='hit':self.gamepads.rumble('head_bump')
            elif event=='defeat':self.gamepads.rumble('land_heavy')
        boss.events.clear()
        if self.hero.y>760:
            self.kill_hero(pit=True);return
        if boss.state=='done':
            if boss.save_key=='hades':self.complete_hades_stage();return
            if boss.save_key=='zeus':self.finish_secret_zeus();return
            else:self.complete_level()
        self.update_particles(hero_dt);self.energy.update_display(hero_dt)
        if (boss.save_key=='lohengrin' and axis>0 and self.hero.x>=1249
                and self.hero.grounded and self.hero.y==FLOOR):
            self.enter_crypt()

    def draw_sobek(self,alpha,started,present):
        if self.state=='win':
            self.draw_victory()
            self.draw_performance()
            if present:self.present_frame(started)
            return
        boss=self.sobek;art=self.hades_boss_art if boss.save_key=='hades' else self.zeus_art if boss.save_key=='zeus' else self.pyroclaste_art if boss.save_key=='pyroclaste' else self.m16_art if boss.save_key=='m16' else self.lohengrin_art if boss.save_key=='lohengrin' else self.ares_art if boss.save_key=='ares' else self.sobek_art
        if boss.save_key in ('m16','pyroclaste'):
            art.background(self.canvas,self.previous_elapsed+(self.elapsed-self.previous_elapsed)*alpha)
        else:art.background(self.canvas)
        art.draw(self.canvas,boss,alpha)
        for p in self.sobek_platforms:
            if not p.ground and p.kind!='sobek_dais_top':
                if boss.save_key=='pyroclaste':art.platform(self.canvas,p,self.hollywood_art)
                elif boss.save_key=='m16':art.platform(self.canvas,p,self.new_york_art)
                elif boss.save_key=='lohengrin':art.platform(self.canvas,p,self.bavaria_art)
                elif boss.save_key in ('ares','zeus','hades'):art.platform(self.canvas,p,self.greece_art)
                else:art.platform(self.canvas,p,self.platform_sprites)
        for i,x,y in boss.shard_spawns():
            if boss.shards[i]<=0:self.crystal_sprites.draw(self.canvas,x,y,boss.clock,i)
        if boss.state=='summon' and boss.save_key!='m16':
            x,y=boss.summon_position if boss.save_key=='lohengrin' else (boss.spawn_x,FLOOR)
            art.gate(self.canvas,x,y,boss.timer)
        minion=boss.minion
        if minion is not None and boss.minion_kind=='hoplites':
            (self.knight_sprites if boss.save_key=='lohengrin' else self.hoplite_sprites).draw(self.canvas,minion,0,alpha)
        elif minion is not None and self.crocodile_sprites:
            death=(self.hero_death.active or self.resurrection.active and not self.resurrection.spawned
                   or self.state=='game_over') and self.hero_death.kind=='crocodile' and self.hero_death.elapsed>0
            if death:
                self.hero_death_sprites.draw(self.canvas,self.hero_death,0,alpha,self.crocodile_sprites,
                                             jenny=self.jenny_deaths if self.character=='jenny' else None)
            else:
                x=minion.px+(minion.x-minion.px)*alpha
                self.crocodile_sprites.sample(minion,alpha).draw(self.canvas,x,minion.y,minion.facing)
        bird=getattr(boss,'vulture',None)
        if bird is not None:self.vulture_sprites.draw(self.canvas,bird,0,alpha)
        if boss.save_key=='m16':
            for gyro in boss.gyros:
                if gyro is not None:self.gyrosphere_sprites.draw(self.canvas,gyro,alpha,self.beetle_sprites)
            art.lasers(self.canvas,boss,self.collision_platforms())
        if boss.save_key=='pyroclaste':
            for enemy in boss.scorpions:
                if enemy is not None:self.scorpion_sprites.draw(self.canvas,enemy,0,alpha)
            for bolt in boss.scorpion_bolts:self.scorpion_sprites.draw_bolt(self.canvas,bolt,0,alpha)
            art.breath(self.canvas,boss,self.collision_platforms())
        for bolt in boss.bolts:art.bolt(self.canvas,bolt,alpha)
        self.draw_partner(0,alpha)
        hx=self.hero.px+(self.hero.x-self.hero.px)*alpha
        hy=self.hero.py+(self.hero.y-self.hero.py)*alpha
        if self.hero_death.active or self.state=='game_over' or self.resurrection.active or self.invuln<=0 or int(self.time*12)%2==0:
            self.draw_hero(hx,hy,alpha)
        for impact in boss.impacts:art.fire_impact(self.canvas,impact,alpha)
        if boss.save_key=='m16':art.sparks(self.canvas,boss,alpha)
        self.solar.draw(self.canvas,self.hero,self.ray_obstacles(),0,alpha)
        for x,y,_vx,_vy,_life,color in self.particles:draw.rect(self.canvas,color,(x,y,2,2))
        self.hud(alpha)
        if self.state!='win':
            art.health(self.canvas,boss.hp)
            self.text(boss.name,(640,164),19,center=True,outlined=True)
            if boss.state=='intro':self.text(boss.intro_title,(640,190),22,center=True,outlined=True)
            elif boss.state=='phase':self.text(boss.phase_title,(640,190),22,center=True,outlined=True)
            elif boss.state in ('defeat','done'):self.text(boss.defeat_title,(640,190),22,center=True,outlined=True)
        self.resurrection_sprites.draw(self.canvas,self.resurrection,alpha)
        if self.state=='pause':self.menu.draw(self)
        elif self.state=='win':self.draw_victory()
        elif self.state=='game_over':self.draw_game_over()
        self.draw_performance()
        if present:self.present_frame(started)
