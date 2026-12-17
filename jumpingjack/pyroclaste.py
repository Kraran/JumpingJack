"""Hollywood finale: rigid living guards, committed flame breath and robot scorpions."""
from jumpingjack.portable_data import ASSETS_DIR
import copy,json,math
from dataclasses import replace
from functools import lru_cache
import pygame as pg
from jumpingjack.sobek import Sobek,BOSS_FOOT,FLOOR
from jumpingjack.scorpion import Scorpion,LaserBolt,DEATH_TIME,segment_fraction
from jumpingjack.balance import PROFILES
from jumpingjack.gpu_render import SCALE

FLAME_WARNING=2.
FLAME_LOCK=.95
FLAME_DURATION=1.45
FLAME_SPEED=950.
FLAME_RANGE=1024.
FLAME_RADIUS=40.
SUMMON_WARNING=2.
SUMMON_INTERVAL=(10.,8.5)
MAX_SCORPIONS=2
FLAME_REST=3.8
DEFEAT_DURATION=5.2

@lru_cache(maxsize=1)
def geometry():return json.loads((ASSETS_DIR/'pyroclaste/whole-poses-v3/geometry.json').read_text(encoding='utf-8'))

@lru_cache(maxsize=256)
def posed_geometry(guard,head):
    meta=geometry();base=meta['frames'][str(guard)];body=[]
    for a,b in zip(base['body_rows'],meta['head_rows'][head]):
        intervals=sorted([(r[i],r[i+1]) for r in (a,b) if r for i in range(0,len(r),2)])
        joined=[]
        for left,right in intervals:
            if joined and left<=joined[-1]:joined[-1]=max(joined[-1],right)
            else:joined.extend((left,right))
        body.append(joined or None)
    occupied=[(i,r) for i,r in enumerate(body) if r];left=min(r[0] for _,r in occupied);right=max(r[-1] for _,r in occupied)
    frame=dict(base,body_rows=body,body_bounds=[left,occupied[0][0],right-left,occupied[-1][0]-occupied[0][0]+1])
    return dict(foot=meta['foot'],frames={f'{guard}:{head}':frame})

class Pyroclaste(Sobek):
    save_key='pyroclaste';name='PYROCLASTE';max_hp=15;phase_threshold=7
    intro_title='LE TITAN DES BRAISES';phase_title='LE CŒUR DU BRASIER';defeat_title='LE TITAN S’ÉTEINT — CYCLE ACCOMPLI'
    minion_kind='scorpions'

    @staticmethod
    def arena_platforms(kind):
        from jumpingjack.sobek import platforms
        result=platforms(kind);dais=result[-1]
        data=json.loads((ASSETS_DIR/'pyroclaste/dais-geometry-v1.json').read_text(encoding='utf-8'))
        left,right=data['native_support'];scale=data['scale'];margin=data['hero_half_width']
        # Keep the existing logical platform reference in saves and hot seat.
        # Its collision span can then follow the artwork without a save migration.
        dais.save_reference={name:getattr(dais,name) for name in ('x','y','w','kind')}
        dais.x=data['draw_origin'][0]+left/scale+margin
        dais.w=(right-left)/scale-2*margin
        return result

    # The breath itself keeps its speed: only the delays between breaths shrink.
    attack_states=('idle','aim','recover')

    def attack_scale(self):
        # Period = scaled delays + fixed breath, as for M-16's pulse.
        rate=self.fire_rate();delays=FLAME_WARNING+max(2.+.65,FLAME_REST)
        return delays/((delays+FLAME_DURATION)/rate-FLAME_DURATION)

    def __init__(self,seed=2020):
        super().__init__(seed)
        self.scorpions=[None]*MAX_SCORPIONS;self.scorpion_bolts=[]
        self.invocation=5.;self.flame_wait=2.5;self.head_pitch=0.

    def guard_index(self):
        if self.guard_next!=self.guard and 0<self.guard_warning<.3:
            i=max(0,min(24,round((.3-self.guard_warning)/.3*24)))
            return 24-i if self.guard=='high' else i
        return 24 if self.guard=='high' else 0

    def head_index(self):return max(0,min(24,round((self.head_pitch+36)/3)))
    def mouth_index(self):
        if self.state=='aim':return min(8,round(self.timer/.4*8))
        if self.state=='volley':return 8
        if self.state=='recover':return max(0,8-round(self.timer/.25*8))
        return 0
    def head_tile(self):return self.mouth_index()*25+self.head_index()
    def animation_frame_key(self):return f'{self.guard_index()}:{self.head_tile()}'
    def geometry(self):return posed_geometry(self.guard_index(),self.head_tile())
    def world_point(self,point):return ((round(self.x*SCALE)-260+point[0])/SCALE,(round(BOSS_FOOT*SCALE)-geometry()['foot']+point[1])/SCALE)
    def projectile_origin(self):return self.world_point(geometry()['mouths'][self.head_tile()])
    @property
    def summon_position(self):return self.spawn_x,FLOOR

    def create_scorpion(self,index):
        enemy=Scorpion(index,((self.spawn_x,120.,1150.,FLOOR,-1 if self.spawn_x>640 else 1),)*MAX_SCORPIONS)
        # Preserve normal scorpion animation/AI, with enough warning in this compact room.
        enemy.difficulty=replace(PROFILES[20],scorpion_charge=1.1,scorpion_reload=2.8)
        enemy.cooldown=1.2
        return enemy

    def update_head(self,dt,hero):
        desired=0.
        if self.state=='aim' and self.timer<FLAME_WARNING-FLAME_LOCK and hero.x<self.x-100:
            origin=self.projectile_origin();desired=math.degrees(math.atan2(hero.y-min(50,hero.body_height-4)-origin[1],origin[0]-hero.x))
            desired=max(-36.,min(36.,desired))
        elif self.state in ('aim','volley'):return
        step=(desired-self.head_pitch)*(1-math.exp(-dt/.12));maximum=90*dt
        self.head_pitch+=max(-maximum,min(maximum,step))

    def update(self,dt,hero,cycle,ray_busy=False):
        step=self.attack_step(dt)
        self.px=self.x;self.timer+=step;self.clock+=dt;self.flash=max(0.,self.flash-dt)
        self.update_head(dt,hero)
        if self.shard_wait>0:
            self.shard_wait=max(0.,self.shard_wait-dt)
            if not self.shard_wait:self.spawn_shards()
        for i,enemy in enumerate(self.scorpions):
            if enemy is not None and not enemy.alive and enemy.death_timer>=DEATH_TIME:self.scorpions[i]=None
        if self.state in ('defeat','done'):
            self.scorpions=[None]*MAX_SCORPIONS;self.scorpion_bolts=[]
            if self.state=='defeat' and self.timer>=DEFEAT_DURATION:self.change('done')
            return
        if self.state=='intro':
            if self.timer>=2.4:self.change('idle')
            return
        if self.state=='phase':
            if self.timer>=1.2:self.change('recover')
            return
        self.update_guard(dt,ray_busy or self.state in ('aim','volley'))
        if self.guard_next!=self.guard and 0<self.guard_warning<.3:
            self.timer=max(0.,self.timer-step);return
        self.invocation=max(0.,self.invocation-dt);self.flame_wait=max(0.,self.flame_wait-dt*self.attack_scale())
        if self.state=='idle' and self.timer>=.65:
            if not self.invocation and None in self.scorpions:
                self.spawn_x=1120. if hero.x<640 else 144.
                self.change('summon');self.events.append('summon')
            elif not self.flame_wait and hero.x<self.x-100:
                self.change('aim');self.events.append('aim')
        elif self.state=='summon' and self.timer>=SUMMON_WARNING:
            if abs(hero.x-self.spawn_x)<245:self.timer=SUMMON_WARNING-.5
            else:
                if None in self.scorpions:
                    i=self.scorpions.index(None);self.scorpions[i]=self.create_scorpion(i);self.events.append('spawn_robot')
                self.invocation=SUMMON_INTERVAL[self.phase-1];self.flame_wait=max(1.,self.flame_wait);self.change('recover')
        elif self.state=='aim':
            if self.timer<FLAME_WARNING-FLAME_LOCK:
                x,y=self.projectile_origin();angle=math.radians(geometry()['angles'][self.head_index()])
                self.target=[x-math.cos(angle)*FLAME_RANGE,y+math.sin(angle)*FLAME_RANGE]
            if self.timer>=FLAME_WARNING:
                if hero.x>=self.x-100:self.change('recover')
                else:
                    # Freeze both the head and the precise mouth-aligned direction.
                    x,y=self.projectile_origin();a=math.radians(geometry()['angles'][self.head_index()])
                    self.target=[x-math.cos(a)*FLAME_RANGE,y+math.sin(a)*FLAME_RANGE]
                    self.change('volley');self.events.append('flame')
        elif self.state=='volley' and self.timer>=FLAME_DURATION:
            self.flame_wait=FLAME_REST;self.change('recover')
        elif self.state=='recover' and self.timer>=2.:self.change('idle')

    def flame_segment(self,solids):
        if self.state!='volley':return None
        start=self.projectile_origin();angle=math.radians(geometry()['angles'][self.head_index()])
        length=min(FLAME_RANGE,max(0.,self.timer)*FLAME_SPEED)
        end=(start[0]-math.cos(angle)*length,start[1]+math.sin(angle)*length);fraction=1.
        for p in solids:
            hit=segment_fraction(start,end,pg.Rect(round(p.x),round(p.y),round(p.w),round(p.h)))
            if hit is not None and 1e-6<hit<fraction:fraction=hit
        return start,(start[0]+(end[0]-start[0])*fraction,start[1]+(end[1]-start[1])*fraction)

    def flame_hits(self,hero,solids):
        segment=self.flame_segment(solids)
        if segment is None or math.dist(*segment)<1:return False
        # Sweep the hero motion against the same clipped flame used for drawing.
        dx,dy=hero.x-hero.px,hero.y-hero.py;samples=max(1,math.ceil(max(abs(dx),abs(dy))/4))
        height=max(hero.body_height,round(54-22*getattr(hero,'previous_crouch',0)))
        start,end=segment;length=math.dist(start,end)
        for i in range(samples+1):
            x=hero.px+dx*i/samples;y=hero.py+dy*i/samples
            # Match the jet's expanding envelope; no wide invisible nozzle hitbox.
            for part in range(12):
                t0=part/12;t1=(part+1)/12
                a=(start[0]+(end[0]-start[0])*t0,start[1]+(end[1]-start[1])*t0)
                b=(start[0]+(end[0]-start[0])*t1,start[1]+(end[1]-start[1])*t1)
                radius=2+FLAME_RADIUS*length*t1/FLAME_RANGE
                rect=pg.Rect(math.floor(x-15-radius),math.floor(y-height-radius),math.ceil(30+radius*2),math.ceil(height+radius*2))
                if segment_fraction(a,b,rect) is not None:return True
        return False

    def update_scorpions(self,dt,hero,solids,can_attack):
        for enemy in self.scorpions:
            if enemy is None:continue
            bolt=enemy.update(dt,hero,solids,can_attack)
            if bolt is not None:self.scorpion_bolts.append(bolt);self.events.append('robot_shot')

    def ray(self,solar,hero,solids):
        if solar.emitting and self.state not in ('intro','phase','defeat','done'):
            start,center,end=solar.geometry(hero,solids);limit=abs(end-start)
            distance=min(self.body.ray_distance(start,center+12,solar.facing,limit),self.shield.ray_distance(start,center+12,solar.facing,limit))
            beam=solar.bounds(hero,solids).copy();end=start+solar.facing*distance
            beam.x=round(min(start,end));beam.w=round(abs(end-start))
            for enemy in self.scorpions:
                if enemy is not None and enemy.alive and beam.colliderect(enemy.hurtbox):enemy.ignite();self.events.append('robot_burn')
        result=super().ray(solar,hero,solids)
        if not self.hp or self.state=='phase':self.scorpion_bolts=[]
        if not self.hp:self.scorpions=[None]*MAX_SCORPIONS
        return result

    def update_death_effects(self,dt,solids=()):
        if self.state=='volley':
            self.timer+=dt
            if self.timer>=FLAME_DURATION:self.flame_wait=FLAME_REST;self.change('recover')
        # No frozen hostile bolts during the long burning death animation.
        self.scorpion_bolts=[]

    def document(self):
        from jumpingjack.savegame import record
        data=super().document();data['scorpions']=[record(s,'scorpions') if s is not None else None for s in self.scorpions]
        data['scorpion_bolts']=[record(b,'laser_bolts') for b in self.scorpion_bolts]
        return data

    @classmethod
    def from_document(cls,data):
        from jumpingjack.savegame import number,validate_record
        if not isinstance(data,dict):raise ValueError('Pyroclaste incomplet')
        enemies=data.get('scorpions');bolts=data.get('scorpion_bolts')
        if not isinstance(enemies,list) or len(enemies)!=MAX_SCORPIONS:raise ValueError('Scorpions invalides')
        if not isinstance(bolts,list) or len(bolts)>8:raise ValueError('Tirs invalides')
        if data.get('bolts') or data.get('minion') is not None:raise ValueError('Attaque invalide')
        number(data.get('flame_wait'),0,10);number(data.get('head_pitch'),-36,36)
        raw=copy.deepcopy(data);raw['scorpions']=[None]*MAX_SCORPIONS;raw['scorpion_bolts']=[]
        obj=super().from_document(raw)
        for i,value in enumerate(enemies):
            if value is None:continue
            enemy=obj.create_scorpion(i);validate_record(value,enemy,'scorpions')
            for key in ('x','px'):number(value[key],120,1150)
            number(value['death_timer'],0,DEATH_TIME+.1)
            if value['alive']!=(value['state']!='dead'):raise ValueError('Scorpion incohérent')
            vars(enemy).update(copy.deepcopy(value));obj.scorpions[i]=enemy
        for value in bolts:
            validate_record(value,LaserBolt(0,0,1,0),'laser_bolts')
            number(value['age'],0,LaserBolt.LIFETIME);number(math.hypot(value['vx'],value['vy']),659.9,660.1)
            obj.scorpion_bolts.append(LaserBolt(**value))
        return obj
