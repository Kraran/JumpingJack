"""Deterministic Sobek encounter. All clocks use real gameplay time, not cycle dt."""
import copy
import math
import pygame as pg
from jumpingjack.balance import PROFILES
from dataclasses import replace
from jumpingjack.crocodile import Crocodile
from jumpingjack.scorpion import LaserBolt
from jumpingjack.gpu_render import SCALE

MAX_HP=12
FIRE_IMPACT_DURATION=.5
FLOOR=650.
START=(300.,FLOOR)
DAIS=(680,550,520,100)
BOSS_FOOT=550.
ART_SCALE=.76
ARENA_LEFT=16.
ARENA_RIGHT=1264.
CROC_LEFT=ARENA_LEFT+108
CROC_RIGHT=ARENA_RIGHT-108
SHARDS=((135.,608.),(195.,608.),(255.,608.),(76.,203.),(136.,203.),(196.,203.))
LEDGES=((16,525,360),(16,385,300),(16,245,240))
# Keep the two existing site IDs (floor, upper ledge) for current saves.
SHARD_GROUPS=(SHARDS[:3],SHARDS[3:],
              ((135.,483.),(195.,483.),(255.,483.)),
              ((106.,343.),(166.,343.),(226.,343.)))
SHARD_SURFACES=(0,3,1,2)
# Wounded bosses fire faster, relative to their initial cadence: +50 % below
# 60 % of their life, +100 % below 30 %. Derived from hp: no saved field.
FURY_STEPS=((.3,2.),(.6,1.5))
STATES={'intro','idle','guard_low','guard_high','aim','volley','recover','summon','phase','defeat','done'}


class Fireball(LaserBolt):
    # Slow boss shots must reach the far side of the fixed arena. This class
    # setting adds no saved field and leaves ordinary scorpion lasers intact.
    LIFETIME=5.


def platforms(kind):
    return [kind(0,FLOOR,1280,100,True,kind='sobek_floor'),
            kind(-50,-100,66,850,True,kind='sobek_wall'),
            kind(1264,-100,66,850,True,kind='sobek_wall')]+[
                kind(x,y,w,32,kind='sobek_ledge') for x,y,w in LEDGES]+[
                kind(DAIS[0],DAIS[1],DAIS[2],32,kind='sobek_dais_top')]


def create_minion(spawn_x):
    enemy=Crocodile(spawn_x,CROC_LEFT,CROC_RIGHT,ARENA_LEFT,ARENA_RIGHT,FLOOR,
                    1 if spawn_x<640 else -1)
    enemy.difficulty=replace(PROFILES[4],crocodile_warning=.35)
    return enemy


class Sobek:
    projectile_type=Fireball
    aim_duration=.85
    recovery_duration=1.2
    idle_duration=.65
    target_height=.5
    arena_platforms=staticmethod(platforms)
    max_hp=MAX_HP
    phase_threshold=6
    save_key='sobek'
    name='SOBEK'
    intro_title='LE GARDIEN DES EAUX'
    phase_title='LA COLÈRE DU NIL'
    defeat_title='SOBEK EST VAINCU'
    minion_kind='crocodiles'
    minion_bounds=(CROC_LEFT,CROC_RIGHT)
    create_minion=staticmethod(create_minion)

    def geometry(self):
        from jumpingjack.sobek_shield import geometry
        return geometry()

    def projectile_origin(self):return self.x-75,310.

    # States whose clock belongs to the shooting cycle (summons keep theirs).
    attack_states=('idle','aim','volley','recover')

    def fire_rate(self):
        """Shots per second, as a multiple of the boss's initial cadence."""
        for limit,rate in FURY_STEPS:
            if self.hp<limit*self.max_hp:return rate
        return 1.

    def attack_scale(self):
        # Every delay of this cycle, shot spacing included, shrinks evenly.
        return self.fire_rate()

    def attack_step(self,dt):
        return dt*self.attack_scale() if self.state in self.attack_states else dt

    def __init__(self,seed=4404):
        self.hp=self.max_hp;self.phase=1;self.state='intro';self.timer=0.
        self.clock=0.;self.x=self.px=900.;self.facing=-1
        self.step=0;self.invocation=12.;self.spawn_x=560.
        self.target=[300.,623.];self.shots=0;self.next_shot=0.
        self.shards=[2.]*6;self.shard_group=0;self.shard_wait=0.
        self.minion=None;self.bolts=[];self.impacts=[]
        self.rng=seed;self.guard='low';self.guard_next='low'
        self.guard_timer=4.;self.guard_warning=0.;self.guard_repeats=0
        self.ray_active=False;self.ray_touched=False
        self.flash=0.;self.rewarded=False;self.events=[]
        self.spawn_shards()

    def change(self,state):
        self.state=state;self.timer=0.

    @property
    def hurtbox(self):
        return self.body.rect

    @property
    def body(self):
        from jumpingjack.sobek_shield import BodySurface
        return BodySurface(self)

    @property
    def shield(self):
        if self.hp<=0:return None
        from jumpingjack.sobek_shield import ShieldSurface
        return ShieldSurface(self)

    def random(self):
        self.rng=(1664525*self.rng+1013904223)&0xffffffff
        return self.rng/4294967296

    def spawn_shards(self):
        self.shard_group=int(self.random()*len(SHARD_GROUPS))
        # Two banks retain the existing saved collection-state structure.
        self.shards=[0. if i//3==self.shard_group%2 else 2. for i in range(6)]

    def shard_spawns(self):
        offset=(self.shard_group%2)*3
        return ((offset+i,x,y) for i,(x,y) in enumerate(SHARD_GROUPS[self.shard_group]))

    def fire_impact(self,x,y):
        self.impacts.append([x,y,0.,0.])
        self.impacts=self.impacts[-32:]

    def update_impacts(self,dt):
        for impact in self.impacts:
            impact[3]=impact[2];impact[2]+=dt
        self.impacts=[impact for impact in self.impacts if impact[2]<FIRE_IMPACT_DURATION]

    def update_guard(self,dt,ray_busy):
        if self.guard_warning>0:
            if ray_busy and self.guard_next!=self.guard and self.guard_warning-dt<=.3:return
            self.guard_warning=max(0.,self.guard_warning-dt)
            if not self.guard_warning and not ray_busy:
                self.guard=self.guard_next;self.guard_timer=3.6+1.6*self.random()
            elif not self.guard_warning:self.guard_warning=dt
        else:
            self.guard_timer=max(0.,self.guard_timer-dt)
            if not self.guard_timer:
                proposed='high' if self.random()<.5 else 'low'
                if proposed==self.guard and self.guard_repeats:proposed='high' if self.guard=='low' else 'low'
                self.guard_repeats=self.guard_repeats+1 if proposed==self.guard else 0
                self.guard_next=proposed;self.guard_warning=.6;self.events.append('guard')

    def hits(self,hero):
        if self.state in ('defeat','done'):return False
        return self.body.hits(hero)

    def ray(self,solar,hero,solids):
        """Consume at most one contact per entire powered shot, including a parry."""
        if solar.active and not self.ray_active:self.ray_touched=False
        self.ray_active=solar.active
        if not solar.emitting or self.state in ('intro','phase','defeat','done'):return None
        beam=solar.bounds(hero,solids)
        start,center,end=solar.geometry(hero,solids)
        limit=abs(end-start)
        body=self.body
        body_distance=body.ray_distance(start,center+12,solar.facing,limit)
        shield=self.shield
        distance=shield.ray_distance(start,center+12,solar.facing,limit) if shield is not None else limit
        # Resolve the closest painted contact, allowing only one native pixel
        # of alpha rounding at the metal rim. A rear shield cannot parry through
        # the body when the hero fires from the other side of the dais.
        blocked=distance<limit-1e-6 and distance<=body_distance+1/SCALE
        # A guard clips the beam before the minion, just like a solid platform.
        if blocked:
            end=start+solar.facing*distance
            beam=pg.Rect(round(min(start,end)),beam.y,round(abs(end-start)),beam.h)
        body_contact=body_distance<limit-1e-6
        end=start+solar.facing*min(body_distance,distance if blocked else limit)
        minion_beam=pg.Rect(round(min(start,end)),beam.y,round(abs(end-start)),beam.h)
        if self.minion is not None and self.minion.alive and minion_beam.colliderect(self.minion.hurtbox):
            self.minion.ignite();self.events.append('minion_burn')
        if self.ray_touched:return 'blocked' if blocked else None
        if blocked:
            self.ray_touched=True;self.events.append('parry');return 'blocked'
        if body_contact:
            lane='high' if 319<=center<=369 else 'low' if 459<=center<=509 else None
            if lane is None:
                self.ray_touched=True;self.events.append('parry');return 'blocked'
            rate=self.fire_rate()
            self.ray_touched=True;self.hp-=1;self.flash=.16;self.events.append('hit')
            # The boss speeds up: announce it once, when the step is crossed.
            if self.hp and self.fire_rate()!=rate:self.events.append('fury')
            if self.hp==0:
                self.bolts.clear();self.minion=None;self.change('defeat');self.events.append('defeat')
            elif self.hp<=self.phase_threshold and self.phase==1:
                self.phase=2;self.bolts.clear();self.change('phase');self.events.append('phase')
            return 'hit'
        return None

    def update(self,dt,hero,cycle,ray_busy=False):
        step=self.attack_step(dt)
        self.px=self.x;self.timer+=step;self.clock+=dt
        self.flash=max(0.,self.flash-dt)
        if self.shard_wait>0:
            self.shard_wait=max(0.,self.shard_wait-dt)
            if not self.shard_wait:
                self.spawn_shards()
        if self.state in ('defeat','done'):
            if self.state=='defeat' and self.timer>=3.:self.change('done')
            return
        if self.state=='intro':
            if self.timer>=2.4:self.change('idle')
            return
        if self.state=='phase':
            if self.timer>=1.2:self.change('recover')
            return
        self.update_guard(dt,ray_busy)
        if self.guard_next!=self.guard and 0<self.guard_warning<.3:
            self.timer=max(0.,self.timer-step);return
        self.invocation=max(0.,self.invocation-dt)
        if self.state=='idle' and self.timer>=self.idle_duration:
            if not self.invocation and not (self.minion and self.minion.alive):
                self.spawn_x=1120. if hero.x<640 else 144.
                self.change('summon');self.events.append('summon')
            else:
                self.step+=1
                self.target=[hero.x,hero.y-hero.body_height*self.target_height]
                self.change('aim');self.events.append('aim')
        elif self.state.startswith('guard_'):self.change('recover')
        elif self.state=='aim':
            if self.timer<.5:self.target=[hero.x,hero.y-hero.body_height*self.target_height]
            if self.timer>=self.aim_duration:self.change('volley');self.shots=0;self.next_shot=0.
        elif self.state=='volley':
            if self.timer>=self.next_shot and self.shots<(3 if self.phase==2 else 2):
                origin=self.projectile_origin()
                dx,dy=self.target[0]-origin[0],self.target[1]-origin[1]
                distance=max(1.,math.hypot(dx,dy));speed=340*(1+.1*min(2,max(0,cycle-1)))
                self.bolts.append(self.projectile_type(*origin,dx/distance*speed,dy/distance*speed))
                self.shots+=1;self.next_shot+=.4;self.events.append('shot')
            if self.timer>=(1.15 if self.phase==2 else .8):self.change('recover')
        elif self.state=='summon' and self.timer>=1.8:
            # Never materialize under a player who moved into the announced gate.
            if abs(hero.x-self.spawn_x)<245:self.timer=1.2
            else:
                self.minion=self.create_minion(self.spawn_x)
                self.invocation=12.;self.change('recover');self.events.append('spawn')
        elif self.state=='recover' and self.timer>=self.recovery_duration:self.change('idle')

    def collect(self,hero,energy):
        collected=[]
        for i,x,y in self.shard_spawns():
            if not self.shards[i] and abs(hero.x-x)<31 and abs(hero.y-28-y)<42:
                self.shards[i]=2.;energy.collect();collected.append((x,y))
        if collected and all(self.shards[i]>0 for i,_,_ in self.shard_spawns()):
            self.shard_wait=2.
        return collected

    def document(self):
        from jumpingjack.savegame import record
        data={k:copy.deepcopy(v) for k,v in vars(self).items() if k not in ('events','minion','bolts','impacts')}
        data['minion']=record(self.minion,self.minion_kind) if self.minion else None
        data['bolts']=[record(b,'laser_bolts') for b in self.bolts]
        return data

    @classmethod
    def from_document(cls,data):
        from jumpingjack.savegame import validate_record,number
        obj=cls();template=obj.document()
        if not isinstance(data,dict) or data.keys()!=template.keys():raise ValueError('Sobek incomplet')
        for key in ('hp','phase','step','shots'):number(data[key],0,obj.max_hp if key=='hp' else 100000,integer=True)
        if data['state'] not in STATES or data['phase'] not in (1,2):raise ValueError('Phase Sobek invalide')
        if (data['hp']==0)!=(data['state'] in ('defeat','done')):raise ValueError('Vie Sobek incohérente')
        for key in ('ray_active','ray_touched','rewarded'):
            if type(data[key]) is not bool:raise ValueError('État Sobek invalide')
        for key in ('timer','clock','invocation','next_shot','flash'):number(data[key],0)
        for key in ('guard_timer','guard_warning','shard_wait'):number(data[key],0,6)
        number(data['rng'],0,0xffffffff,integer=True)
        number(data['guard_repeats'],0,1,integer=True)
        number(data['shard_group'],0,len(SHARD_GROUPS)-1,integer=True)
        if data['guard'] not in ('high','low') or data['guard_next'] not in ('high','low'):raise ValueError('Garde Sobek invalide')
        for key in ('x','px'):number(data[key],700,900)
        if data['facing'] not in (-1,1):raise ValueError('Orientation Sobek invalide')
        number(data['spawn_x'],100,1180)
        if not isinstance(data['target'],list) or len(data['target'])!=2:raise ValueError('Visée Sobek invalide')
        for value in data['target']:number(value,-2000,2000)
        if not isinstance(data['shards'],list) or len(data['shards'])!=6:raise ValueError('Éclats Sobek invalides')
        for value in data['shards']:number(value,0,2)
        bank=data['shard_group']%2
        active=data['shards'][bank*3:bank*3+3]
        inactive=data['shards'][(1-bank)*3:(1-bank)*3+3]
        if any(value==0 for value in inactive):raise ValueError('Deux groupes d’éclats actifs')
        if (data['shard_wait']>0)!=(all(value>0 for value in active)):raise ValueError('Réapparition des éclats incohérente')
        if not isinstance(data['bolts'],list) or len(data['bolts'])>8:raise ValueError('Tirs Sobek invalides')
        for b in data['bolts']:
            validate_record(b,Fireball(0.,0.,1.,0.),'laser_bolts')
            number(b['age'],0,Fireball.LIFETIME)
            number(math.hypot(b['vx'],b['vy']),1,408.01)
        if data['minion'] is not None:
            obj.minion=obj.create_minion(data['spawn_x'])
            validate_record(data['minion'],obj.minion,obj.minion_kind)
            for key in ('x','px'):number(data['minion'][key],*obj.minion_bounds)
            vars(obj.minion).update(copy.deepcopy(data['minion']))
        obj.bolts=[obj.projectile_type(**b) for b in data['bolts']]
        for key,value in data.items():
            if key not in ('minion','bolts'):setattr(obj,key,copy.deepcopy(value))
        return obj
