"""M-16: physical high/low guard, committed twin eye lasers and drone synthesis."""
from jumpingjack.portable_data import ASSETS_DIR
import copy,json,math
from functools import lru_cache
from types import SimpleNamespace
import pygame as pg
from jumpingjack.sobek import Sobek,BOSS_FOOT
from jumpingjack.gpu_render import SCALE
from jumpingjack.gyrosphere import DEATH_TIME,SPEED
from jumpingjack.scorpion import segment_fraction

MAX_GYROS=8
BODY_SOURCE=MAX_GYROS
SUMMON_WARNING=1.8
SUMMON_INTERVAL=(5.5,4.5)
LASER_WARNING=1.7
LASER_LOCK=.85
LASER_SPEED=720.
LASER_RANGE=1200.
LASER_PULSE=.30
LASER_DURATION=LASER_RANGE/LASER_SPEED+LASER_PULSE
LASER_INTERVAL=(3.2,2.8)
LASER_CUE_LEAD=.32
SPAWN_GRACE=1.
DAMAGE_ARC_PERIOD={4:1.6,3:1.05,2:.65,1:.32}
DAMAGE_ARC_DURATION=.18
SPARK_DURATION=.46

@lru_cache(maxsize=1)
def geometry():
    return json.loads((ASSETS_DIR/'m16/geometry.json').read_text(encoding='utf-8'))

class M16(Sobek):
    save_key='m16';name='M-16'
    intro_title='LE COLOSSE DE FER';phase_title='PROTOCOLE D’ANNIHILATION';defeat_title='M-16 EST NEUTRALISÉ'
    minion_kind='gyrospheres'

    def __init__(self,seed=1616):
        super().__init__(seed)
        self.gyros=[None]*MAX_GYROS;self.invocation=4.;self.laser_wait=2.
        self._laser_sparks=[];self._hero_spark_wait=0.
        self._spark_sounds=[];self._spark_sound_wait=0.

    def geometry(self):return geometry()

    # The pulse itself keeps its speed: only the delays between pulses shrink.
    attack_states=('idle','aim','recover')

    def attack_scale(self):
        # Period = scaled delays + fixed pulse. Shrink the delays enough for
        # the whole period to reach the requested cadence exactly.
        rate=self.fire_rate()
        delays=LASER_WARNING+max(1.2+.65,LASER_INTERVAL[self.phase-1])
        return delays/((delays+LASER_DURATION)/rate-LASER_DURATION)

    def damage_arc_frame(self):
        if self.hp not in DAMAGE_ARC_PERIOD or self.state in ('defeat','done'):return None
        period=DAMAGE_ARC_PERIOD[self.hp];phase=self.clock%period
        if phase>=DAMAGE_ARC_DURATION:return None
        return (int(self.clock/period)*3+int(phase/DAMAGE_ARC_DURATION*8))%8

    def animation_frame_key(self):
        if self.guard_next!=self.guard and 0<self.guard_warning<.3:
            step=min(36,max(0,round((.3-self.guard_warning)/.3*36)))
            return f'move-{36-step if self.guard=="high" else step}'
        return 'action-1' if self.guard=='high' else 'action-0'

    def world_point(self,point):
        return ((round(self.x*SCALE)-260+point[0])/SCALE,(round(BOSS_FOOT*SCALE)-480+point[1])/SCALE)

    @property
    def summon_position(self):return self.world_point(geometry()['forge'])

    def eye_origins(self):return [self.world_point(point) for point in geometry()['eyes']]

    @staticmethod
    def aim_point(hero):return [hero.x,hero.y-min(50,hero.body_height-4)]

    def electric_source(self,hero):
        # Contact discharges at the touching hero, never across the arena
        # from the robot's centre. Distant shots use laser_impact instead.
        side=1 if self.x>=hero.x else -1
        return SimpleNamespace(index=BODY_SOURCE,x=hero.x+side*12,
                               y=hero.y-min(30,hero.body_height*.6),facing=self.facing)

    def create_gyro(self,index):
        # Stable arena-local slots are independent of the level's actor array.
        from jumpingjack.m16_navigation import ArenaGyrosphere
        return ArenaGyrosphere(index,(self.summon_position,)*MAX_GYROS)

    def update(self,dt,hero,cycle,ray_busy=False):
        step=self.attack_step(dt)
        self.px=self.x;self.timer+=step;self.clock+=dt;self.flash=max(0.,self.flash-dt)
        if self.shard_wait>0:
            self.shard_wait=max(0.,self.shard_wait-dt)
            if not self.shard_wait:self.spawn_shards()
        for i,gyro in enumerate(self.gyros):
            if gyro is not None and not gyro.alive and gyro.death_timer>=DEATH_TIME:self.gyros[i]=None
        if self.state in ('defeat','done'):
            self.gyros=[None]*MAX_GYROS
            if self.state=='defeat' and self.timer>=3.:self.change('done')
            return
        if self.state=='intro':
            if self.timer>=2.4:self.change('idle')
            return
        if self.state=='phase':
            if self.timer>=1.2:self.change('recover');self.laser_wait=max(1.,self.laser_wait)
            return
        self.update_guard(dt,ray_busy or self.state in ('aim','volley'))
        if self.guard_next!=self.guard and 0<self.guard_warning<.3:
            self.timer=max(0.,self.timer-step);return
        self.invocation=max(0.,self.invocation-dt);self.laser_wait=max(0.,self.laser_wait-dt*self.attack_scale())
        if self.state=='idle':
            if self.timer>=.65 and not self.invocation and None in self.gyros:
                self.change('summon');self.events.append('summon')
            elif self.timer>=.65 and not self.laser_wait and hero.x<self.x-100:
                self.target=self.aim_point(hero);self.change('aim');self.events.append('aim')
        elif self.state=='summon' and self.timer>=SUMMON_WARNING:
            x,y=self.summon_position
            if math.hypot(hero.x-x,hero.y-27-y)<140:self.timer=SUMMON_WARNING-.5
            else:
                if None in self.gyros:
                    i=self.gyros.index(None);self.gyros[i]=self.create_gyro(i);self.events.append('synthesized')
                self.invocation=SUMMON_INTERVAL[self.phase-1];self.laser_wait=max(self.laser_wait,1.);self.change('recover')
        elif self.state=='aim':
            if self.timer<LASER_WARNING-LASER_LOCK:self.target=self.aim_point(hero)
            if self.timer-step<LASER_WARNING-LASER_CUE_LEAD<=self.timer:self.events.append('laser_charge')
            if self.timer>=LASER_WARNING:
                if hero.x>=self.x-100:self.change('recover')
                else:self.change('volley');self.events.append('laser')
        elif self.state=='volley' and self.timer>=LASER_DURATION:
            self.laser_wait=LASER_INTERVAL[self.phase-1];self.change('recover')
        elif self.state=='recover' and self.timer>=1.2:self.change('idle')

    def update_gyros(self,dt,hero,solids,can_attack):
        for gyro in self.gyros:
            if gyro is None:continue
            if gyro.alive and (gyro.clock<SPAWN_GRACE or not can_attack):
                gyro.px,gyro.py=gyro.x,gyro.y;gyro.previous_clock=gyro.clock;gyro.clock+=dt
                gyro.route=[];gyro.plan_timer=0.;gyro.vx=gyro.vy=0.
            else:gyro.update(dt,hero,solids,0.,0.)

    def update_death_effects(self,dt,solids=()):
        # A lethal pulse must finish rather than freeze through resurrection.
        if self.state=='volley':
            self.timer+=dt
            if self.timer>=LASER_DURATION:
                self.laser_wait=LASER_INTERVAL[self.phase-1];self.change('recover')
        self.update_laser_sparks(dt,solids)

    def laser_paths(self,solids):
        origins=self.eye_origins();middle=tuple(sum(p[i] for p in origins)/2 for i in (0,1))
        dx,dy=self.target[0]-middle[0],self.target[1]-middle[1];length=max(1.,math.hypot(dx,dy))
        direction=(dx/length,dy/length);result=[]
        for start in origins:
            end=(start[0]+direction[0]*LASER_RANGE,start[1]+direction[1]*LASER_RANGE);fraction=1.;normal=None
            for p in solids:
                rect=pg.Rect(round(p.x),round(p.y),round(p.w),round(p.h));hit=segment_fraction(start,end,rect)
                if hit is not None and 1e-6<hit<fraction:
                    fraction=hit;hx=start[0]+(end[0]-start[0])*hit;hy=start[1]+(end[1]-start[1])*hit
                    sides=((abs(hx-rect.left),(-1,0)),(abs(hx-rect.right),(1,0)),(abs(hy-rect.top),(0,-1)),(abs(hy-rect.bottom),(0,1)))
                    normal=min(sides,key=lambda side:side[0])[1]
            result.append((start,(start[0]+(end[0]-start[0])*fraction,start[1]+(end[1]-start[1])*fraction),normal))
        return result

    def laser_segments(self,solids):
        if self.state!='volley':return []
        front=min(LASER_RANGE,LASER_SPEED*self.timer);rear=max(0.,LASER_SPEED*(self.timer-LASER_PULSE));result=[]
        for start,end,_normal in self.laser_paths(solids):
            distance=math.dist(start,end);direction=((end[0]-start[0])/max(1.,distance),(end[1]-start[1])/max(1.,distance))
            stop=min(front,distance)
            if stop>rear:
                result.append(((start[0]+direction[0]*rear,start[1]+direction[1]*rear),
                               (start[0]+direction[0]*stop,start[1]+direction[1]*stop)))
        return result

    def add_laser_spark(self,x,y,normal):
        direction=round(math.atan2(normal[1],normal[0])/math.tau*8)%8
        self._laser_sparks.append([x,y,direction,0.,0.]);self._laser_sparks=self._laser_sparks[-24:]
        if not self._spark_sound_wait:
            self._spark_sounds.append(x);self._spark_sound_wait=.12

    def update_laser_sparks(self,dt,solids):
        self._hero_spark_wait=max(0.,self._hero_spark_wait-dt)
        self._spark_sound_wait=max(0.,self._spark_sound_wait-dt)
        for spark in self._laser_sparks:spark[4]=spark[3];spark[3]+=dt
        self._laser_sparks=[s for s in self._laser_sparks if s[3]<SPARK_DURATION]
        if self.state=='volley':
            for start,end,normal in self.laser_paths(solids):
                arrival=math.dist(start,end)/LASER_SPEED
                if normal is not None and self.timer-dt<arrival<=self.timer:self.add_laser_spark(*end,normal)

    def hero_laser_spark(self,impact):
        if not self._hero_spark_wait:
            self.add_laser_spark(impact.x,impact.y,(-impact.vx,-impact.vy));self._hero_spark_wait=.08

    def laser_impact(self,hero,solids):
        # Sweep the moving hero as well as the current pose during the pulse.
        rect=hero.rect.union(hero.rect.move(round(hero.px-hero.x),round(hero.py-hero.y))).inflate(4,4)
        for a,b in self.laser_segments(solids):
            fraction=segment_fraction(a,b,rect)
            if fraction is not None:
                dx,dy=b[0]-a[0],b[1]-a[1];length=max(1.,math.hypot(dx,dy))
                return SimpleNamespace(x=a[0]+dx*fraction,y=a[1]+dy*fraction,
                                       vx=dx/length*660.,vy=dy/length*660.)
        return None

    def laser_hits(self,hero,solids):return self.laser_impact(hero,solids) is not None

    def ray(self,solar,hero,solids):
        if solar.emitting and self.state not in ('intro','phase','defeat','done'):
            start,center,end=solar.geometry(hero,solids);limit=abs(end-start)
            distance=min(self.body.ray_distance(start,center+12,solar.facing,limit),self.shield.ray_distance(start,center+12,solar.facing,limit))
            end=start+solar.facing*distance
            beam=pg.Rect(round(min(start,end)),solar.bounds(hero,solids).y,round(abs(end-start)),24)
            for gyro in self.gyros:
                if gyro is not None and gyro.alive and beam.colliderect(gyro.rect):gyro.destroy();self.events.append('gyro_burn')
        result=super().ray(solar,hero,solids)
        if not self.hp:self.gyros=[None]*MAX_GYROS
        return result

    def document(self):
        from jumpingjack.savegame import record
        data=super().document();data['gyros']=[record(g,'gyrospheres') if g is not None else None for g in self.gyros]
        for key in ('_laser_sparks','_hero_spark_wait','_spark_sounds','_spark_sound_wait'):data.pop(key,None)
        return data

    @classmethod
    def from_document(cls,data):
        from jumpingjack.savegame import validate_record,number
        if not isinstance(data,dict):raise ValueError('M-16 incomplet')
        gyros=data.get('gyros')
        if not isinstance(gyros,list) or len(gyros)!=MAX_GYROS:raise ValueError('Drones M-16 invalides')
        number(data.get('laser_wait'),0,10)
        if data.get('bolts') or data.get('minion') is not None:raise ValueError('Attaque M-16 invalide')
        raw=copy.deepcopy(data);raw['gyros']=[None]*MAX_GYROS;obj=super().from_document(raw)
        for i,record in enumerate(gyros):
            if record is None:continue
            gyro=obj.create_gyro(i);validate_record(record,gyro,'gyrospheres')
            for key in ('x','px'):number(record[key],-100,1380)
            for key in ('y','py'):number(record[key],-100,850)
            number(math.hypot(record['vx'],record['vy']),0,SPEED+.01)
            number(record['death_timer'],0,DEATH_TIME);number(record['previous_death_timer'],0,record['death_timer'])
            if record['alive']!=(record['state']!='dead'):raise ValueError('Drone incohérent')
            vars(gyro).update(copy.deepcopy(record));obj.gyros[i]=gyro
        return obj
