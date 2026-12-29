"""Hero death, lost lives and respawn for Game."""
from __future__ import annotations
import math
from jumpingjack.balance import configure as configure_encounters
from jumpingjack.beetle import BeetleMotion
from jumpingjack.campaign import CONFIGS,TERRACED
from jumpingjack.gpu_render import DESIGN
from jumpingjack.gyrosphere import DEATH_TIME as GYRO_DEATH_TIME
from jumpingjack.hero_death import HeroDeath,LASER_IMPACT
from jumpingjack.hero_physics import Hero
from jumpingjack.hoplite import DEATH_TIME as HOPLITE_DEATH_TIME
from jumpingjack.localization import translate
from jumpingjack.obelisk import GROUND_Y
from jumpingjack.vulture import Vulture
from jumpingjack.shark import DEATH_TIME as SHARK_DEATH_TIME

# Same values as in main.py; tests/test_regressions.py checks that they match.
GOLD=(237,194,105)
VIEW_W=DESIGN[0]


class HeroDeathFlow:
    def kill_hero(self,crocodile=None,beetle=None,vulture=None,laser=None,scorpion=None,fire=None,water=False,pit=False,gyrosphere=None,hoplite=None,lightning=None,shark=None):
        self.laser_bolts.clear();self.beetle_deaths.clear();self.particles.clear()
        self.hero_death=HeroDeath()
        self.deaths+=1;self.lives=max(0,self.lives-1)
        self.achievements.died(self.level_id)
        if self.hero.spike_hit or hoplite is not None or pit or water or fire is not None or lightning is not None or laser is not None or (crocodile is not None and self.crocodile_sprites) or beetle is not None or vulture is not None or scorpion is not None or gyrosphere is not None or shark is not None:
            if self.hero.spike_hit:
                self.hero_death.begin_blade(self.hero)
                self.hero.coyote=self.hero.buffer=0.;self.hero.floating=False
                self.hero.drop_elapsed=None;self.hero.drop_support=self.hero.ignored_platform=None
            elif hoplite is not None:
                self.hero_death.begin_sword(0 if hoplite is self.encounter_hoplite() else self.hoplites.index(hoplite),hoplite,self.hero)
                hoplite.state=hoplite.previous_state='attack'
                hoplite.timer=hoplite.previous_timer=.24;hoplite.px=hoplite.x
                self.hero.coyote=self.hero.buffer=0.;self.hero.floating=False
                self.hero.drop_elapsed=None;self.hero.drop_support=self.hero.ignored_platform=None
            elif pit:
                self.hero_death.begin_pit(self.hero)
                self.hero.coyote=self.hero.buffer=0.;self.hero.floating=False
                self.hero.drop_elapsed=None;self.hero.drop_support=self.hero.ignored_platform=None
            elif water:
                self.hero_death.begin_water(self.hero)
                self.hero.x,self.hero.y=self.hero_death.hero_x,self.hero_death.hero_y
                self.hero.coyote=self.hero.buffer=0.;self.hero.floating=False
                self.hero.drop_elapsed=None;self.hero.drop_support=self.hero.ignored_platform=None
            elif fire is not None:
                self.hero_death.begin_fire(fire,self.hero)
                self.hero.coyote=self.hero.buffer=0.;self.hero.floating=False
                self.hero.drop_elapsed=None;self.hero.drop_support=self.hero.ignored_platform=None
            elif lightning is not None or laser is not None:
                if lightning is not None:self.hero_death.begin_lightning(lightning,self.hero)
                else:self.hero_death.begin_laser(laser,self.hero)
                self.hero.coyote=self.hero.buffer=0.;self.hero.floating=False
                self.hero.drop_elapsed=None;self.hero.drop_support=self.hero.ignored_platform=None
            elif beetle is not None or vulture is not None or scorpion is not None or gyrosphere is not None or shark is not None:
                if beetle is not None:self.hero_death.begin_beetle(beetle,self.hero)
                elif vulture is not None:self.hero_death.begin_vulture(vulture,self.hero)
                elif scorpion is not None:self.hero_death.begin_scorpion(scorpion,self.hero)
                elif shark is not None:self.hero_death.begin_shark(shark,self.hero)
                else:self.hero_death.begin_gyrosphere(gyrosphere,self.hero)
                attacker=(beetle if beetle is not None else vulture if vulture is not None else scorpion if scorpion is not None
                          else shark if shark is not None else gyrosphere)
                attacker.px=attacker.x
                if self.hero_death.kind!='scorpion':attacker.py=attacker.y
                self.hero.coyote=self.hero.buffer=0.;self.hero.floating=False
                self.hero.drop_elapsed=None;self.hero.drop_support=self.hero.ignored_platform=None
            else:self.hero_death.begin(0 if self.sobek is not None else self.crocodiles.index(crocodile),crocodile,self.hero)
            if self.hero_death.electrical:self.sound('electric_death')
            elif self.hero_death.kind=='crocodile':self.sound('crocodile_death')
            elif self.hero_death.kind=='water':self.sound('water_entry')
            elif self.hero_death.kind=='pit':self.sound('pit_death')
            elif self.hero_death.kind=='sword':self.sound('sword_death')
            elif self.hero_death.kind=='blade':self.sound('blade_death')
            elif self.hero_death.kind=='fire':self.sound('fire_death')
            self.rumble_death_animation()
            if laser is None and fire is None and not water and not pit and hoplite is None:self.hero.vx=self.hero.vy=0.
            self.hero.px=self.hero.x;self.hero.py=self.hero.y
            self.solar.reset();self.rest.reset();self.crouch_fire=False
            self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
            return
        self.gamepads.rumble('death' if self.lives else 'game_over')
        self.finish_death()

    def rumble_death_animation(self):
        if self.hero_death.active and self.hero_death.elapsed<self.hero_death.duration:
            if self.hero_death.kind=='water_fall':
                remaining=.55-self.hero_death.elapsed
                if remaining>0:self.gamepads.rumble('water_entry',duration=max(1,math.ceil(remaining*1000-1e-7)))
                return
            if self.hero_death.kind=='water':
                elapsed=self.hero_death.elapsed
                event,end=('water_entry',.55) if elapsed<.55 else ('death',1.35) if elapsed<1.35 else ('laser_fall',self.hero_death.duration)
                self.gamepads.rumble(event,duration=max(1,math.ceil((end-elapsed)*1000-1e-7)))
                return
            if self.hero_death.kind=='fire':
                from jumpingjack.fire_death import extinction
                death=self.hero_death
                event=('death' if death.elapsed<.12 else 'fire_embers' if extinction(death,death.elapsed)>0 else
                       'fire_burn' if int(death.elapsed/.12)%3 else 'fire_flicker')
                self.gamepads.rumble(event,duration=max(1,min(120,math.ceil((death.duration-death.elapsed)*1000-1e-7))))
                return
            if self.hero_death.kind=='laser':
                elapsed=self.hero_death.elapsed
                remaining=(LASER_IMPACT-elapsed if elapsed<LASER_IMPACT else self.hero_death.duration-elapsed)
                event='death' if elapsed<LASER_IMPACT else 'laser_fall'
                self.gamepads.rumble(event,duration=max(1,math.ceil(remaining*1000-1e-7)))
                return
            remaining=math.ceil((self.hero_death.duration-self.hero_death.elapsed)*1000-1e-7)
            self.gamepads.rumble('death',duration=max(1,remaining))

    def finish_death(self):
        if self.lives==0:
            self.state='game_over';self.menu.selected['game_over']=0;self.menu.message=''
            # « Charger une partie » is greyed when no slot can be loaded: read them now.
            self.menu.refresh_slots(self)
            self.cache_text(self.game_over_results(),22,translated=True)
            self.cache_text(f'{translate("Niveau",self.settings.language)} {self.level_id:02}',18,GOLD)
            self.sound('game_over')
            if self.sobek is not None:self.boss_voice('victory')
            self.hero_animation.reset()
            self.solar.reset();self.rest.reset();self.crouch_fire=False
            self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
            return
        self.solar.reset();self.rest.reset();self.hero_animation.reset();self.crouch_fire=False
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
        self.resurrection.begin(self.lives)
        self.prev_cam=self.cam;self.prev_cam_y=self.cam_y
        if self.hotseat is not None:self.hotseat.next_turn(self)

    def respawn_hero(self):
        if self.sobek is not None:
            self.reset_sobek_attempt();return
        self.hero=Hero(*self.checkpoint)
        self.hero_animation.reset();self.solar.reset();self.energy.refill()
        self.rest.reset();self.wake_blocked=False;self.crouch_fire=False
        if not getattr(self,'duo_player',False):self.reset_population()
        self.position_respawn()

    def reset_population(self):
        self.beetle_motions=[BeetleMotion(i,self.elapsed,self.beetle_spawns) for i in range(len(self.beetle_spawns))]
        for enemy in self.scorpions:
            if enemy.alive:enemy.reset()
        for enemy in self.gyrospheres:
            if enemy.alive:enemy.reset()
            else:enemy.previous_death_timer=enemy.death_timer=GYRO_DEATH_TIME
        for enemy in self.sharks:
            if enemy.alive:enemy.reset()
            else:enemy.previous_timer=enemy.timer=SHARK_DEATH_TIME
        self.vultures=[Vulture(enemy.index,self.vulture_spawns) if enemy.alive else enemy for enemy in self.vultures]
        for enemy in self.crocodiles:
            if enemy.alive:enemy.reset()
        for enemy in self.hoplites:
            if enemy.alive:enemy.reset()
            else:enemy.previous_death_timer=enemy.death_timer=HOPLITE_DEATH_TIME

    def position_respawn(self):
        if self.in_malibu:self.hero.face=-1
        self.cam=self.prev_cam=max(0,min(self.world_length-VIEW_W,self.hero.x-VIEW_W*(.60 if self.in_malibu else .40)))
        if self.tower_config is not None:self.cam_y=self.prev_cam_y=self.tower_config.camera_target(self.hero.y)
        if self.level_id in TERRACED and not self.in_secret_excursion:self.cam_y=self.prev_cam_y=CONFIGS[self.level_id].floor_height(self.hero.x)-GROUND_Y
        self.invuln=2.;self.sound('fall');self.burst(self.hero.x,self.hero.y-25,(130,224,227),24)
        configure_encounters(self)

