"""The fallen Swan Knight: physical guards and bounded, announced summons."""
import copy,json,math
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
import pygame as pg
from jumpingjack.sobek import Sobek,FLOOR,ARENA_LEFT,ARENA_RIGHT
from jumpingjack.hoplite import Hoplite,DEATH_TIME as KNIGHT_DEATH
from jumpingjack.vulture import Vulture,DEATH_TIME as BIRD_DEATH
from jumpingjack.balance import PROFILES

FIRST_SUMMON=4.
SUMMON_WARNING=2.
SUMMON_INTERVAL=(8.,6.5)
AIR_HEIGHT=205.  # Keep the summoned silhouette below the boss HUD.
AIR_GRACE=1.2

def create_knight(x):
    enemy=Hoplite(x,ARENA_LEFT+32,ARENA_RIGHT-32,ARENA_LEFT,ARENA_RIGHT,FLOOR,1 if x<640 else -1)
    enemy.difficulty=replace(PROFILES[12],hoplite_alert=.35)
    return enemy

@lru_cache(maxsize=1)
def geometry():
    return json.loads((Path(__file__).resolve().parents[1]/'assets/lohengrin/geometry.json').read_text(encoding='utf-8'))

class Lohengrin(Sobek):
    save_key='lohengrin'
    name='LOHENGRIN'
    intro_title='LE CYGNE DÉCHU'
    phase_title='LE SERMENT BRISÉ'
    defeat_title='LOHENGRIN EST VAINCU'
    minion_kind='hoplites'
    minion_bounds=(ARENA_LEFT+32,ARENA_RIGHT-32)
    create_minion=staticmethod(create_knight)

    def __init__(self,seed=1212):
        super().__init__(seed)
        self.invocation=FIRST_SUMMON
        self.vulture=None;self.pending_kind='knight';self.next_kind=0;self.air_home_x=800.
        self._head_pitch=0.;self._head_previous=0.

    def geometry(self):
        from jumpingjack.lohengrin_animation import posed_geometry,head_index
        return posed_geometry(self.animation_frame_key(),head_index(self))

    def update_head(self,dt,hero):
        from jumpingjack.lohengrin_animation import head_target,MAX_SPEED
        self._head_previous=self._head_pitch
        delta=(head_target(self,hero)-self._head_pitch)*(1-math.exp(-max(0.,dt)/.16))
        maximum=MAX_SPEED*max(0.,dt)
        self._head_pitch+=max(-maximum,min(maximum,delta))

    def animation_frame_key(self):
        if self.guard_next!=self.guard and 0<self.guard_warning<.3:
            step=min(36,max(0,round((.3-self.guard_warning)/.3*36)))
            return f'move-{36-step if self.guard=="high" else step}'
        return 'action-1' if self.guard=='high' else 'action-0'

    @property
    def summon_position(self):return self.spawn_x,AIR_HEIGHT if self.pending_kind=='vulture' else FLOOR

    def create_vulture(self):
        enemy=Vulture(0,((self.air_home_x,AIR_HEIGHT),))
        enemy.difficulty=replace(PROFILES[12],vulture_warning=.70,vulture_rearm=4.5)
        return enemy

    def free_kind(self):
        choices=('knight','vulture') if self.next_kind==0 else ('vulture','knight')
        for kind in choices:
            if kind=='knight' and self.minion is None:return kind
            if kind=='vulture' and self.vulture is None:return kind
        return None

    def update(self,dt,hero,cycle,ray_busy=False):
        self.update_head(dt,hero)
        self.px=self.x;self.timer+=dt;self.clock+=dt;self.flash=max(0.,self.flash-dt)
        if self.shard_wait>0:
            self.shard_wait=max(0.,self.shard_wait-dt)
            if not self.shard_wait:self.spawn_shards()
        if self.minion is not None and not self.minion.alive and self.minion.death_timer>=KNIGHT_DEATH:self.minion=None
        if self.vulture is not None and not self.vulture.alive and self.vulture.timer>=BIRD_DEATH:self.vulture=None
        if self.state in ('defeat','done'):
            self.minion=None;self.vulture=None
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
            self.timer=max(0.,self.timer-dt);return
        self.invocation=max(0.,self.invocation-dt)
        if self.state=='idle':
            kind=self.free_kind()
            if self.timer>=.65 and not self.invocation and kind is not None:
                self.pending_kind=kind
                self.spawn_x=(1120. if hero.x<640 else 144.) if kind=='knight' else (800. if hero.x<640 else 300.)
                self.change('summon');self.events.append('summon')
        elif self.state=='summon' and self.timer>=SUMMON_WARNING:
            x,y=self.summon_position
            unsafe=abs(hero.x-x)<245 if self.pending_kind=='knight' else math.hypot(hero.x-x,hero.y-27-y)<180
            if unsafe:self.timer=SUMMON_WARNING-.6
            else:
                if self.pending_kind=='knight':
                    self.minion=self.create_minion(x);self.next_kind=1;self.events.append('spawn')
                else:
                    self.air_home_x=x;self.vulture=self.create_vulture()
                    self.vulture.clock=self.vulture.previous_clock=math.pi/.45 if hero.x<x else 0.
                    self.vulture.x,self.vulture.y=self.vulture.patrol_position()
                    self.vulture.px,self.vulture.py=self.vulture.x,self.vulture.y
                    self.vulture.facing=-1 if hero.x<x else 1
                    self.vulture.vx=self.vulture.facing*99.;self.vulture.cooldown=AIR_GRACE
                    self.next_kind=0;self.events.append('spawn_air')
                self.invocation=SUMMON_INTERVAL[self.phase-1];self.change('recover')
        elif self.state=='recover' and self.timer>=1.2:self.change('idle')
        # No aim/volley states and no projectiles, at any campaign cycle.

    def ray(self,solar,hero,solids):
        bird=self.vulture
        if bird is not None and bird.alive and solar.emitting and self.state not in ('intro','phase','defeat','done'):
            start,center,end=solar.geometry(hero,solids);limit=abs(end-start)
            distance=self.body.ray_distance(start,center+12,solar.facing,limit)
            shield=self.shield
            if shield is not None:distance=min(distance,shield.ray_distance(start,center+12,solar.facing,limit))
            end=start+solar.facing*distance
            beam=pg.Rect(round(min(start,end)),solar.bounds(hero,solids).y,round(abs(end-start)),24)
            if beam.colliderect(bird.hurtbox):bird.ignite();self.events.append('air_burn')
        result=super().ray(solar,hero,solids)
        if not self.hp:self.vulture=None
        return result

    def document(self):
        from jumpingjack.savegame import record
        data=super().document()
        for key in ('_head_pitch','_head_previous'):data.pop(key,None)
        data['vulture']=record(self.vulture,'vultures') if self.vulture is not None else None
        return data

    @classmethod
    def from_document(cls,data):
        from jumpingjack.savegame import number,validate_record
        if not isinstance(data,dict):raise ValueError('Lohengrin incomplet')
        if data.get('pending_kind') not in ('knight','vulture'):raise ValueError('Invocation invalide')
        number(data.get('next_kind'),0,1,integer=True);number(data.get('air_home_x'),300,800)
        if data.get('bolts'):raise ValueError('Lohengrin ne tire pas')
        if data.get('state') in ('aim','volley'):raise ValueError('Action de Lohengrin invalide')
        raw=copy.deepcopy(data);air=raw.get('vulture');raw['vulture']=None
        obj=super().from_document(raw)
        if air is not None:
            obj.vulture=obj.create_vulture();validate_record(air,obj.vulture,'vultures')
            for key in ('x','px'):number(air[key],-200,1480)
            for key in ('y','py'):number(air[key],-500,1200)
            vars(obj.vulture).update(copy.deepcopy(air))
        return obj
