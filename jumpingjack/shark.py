"""Malibu robot shark: high patrol, swoop to Jack's lane, glowing warning,
horizontal charge, U-shaped climb, then rearm.

Art: design B (chrome and cyan) baked by tools/prepare_shark.py from Franck's
photo. Its lights turn orange from the warning to the end of the charge.
"""
from functools import lru_cache
import math
import pygame as pg
from jumpingjack.crocodile import segment_box
from jumpingjack.image_loading import load_image
from jumpingjack.terrain import obstacle_boxes

POINTS=300
SIGHT=560.
LANE=50.            # Charge height above Jack's feet: crouching (32 px) ducks under it.
SIDE=380.           # Distance to Jack where the shark stops to aim.
# Faster attack (Franck, 18/12/2026): quicker swoop, shorter warning, faster charge.
APPROACH_SPEED=600.
APPROACH_TIME=1.1
WARNING=.42
AIM_LOCK=.12
CHARGE_SPEED=820.
CHARGE_TIME=1.2
BRAKE_TIME=.75
REARM=3.
DEATH_TIME=.9
PATROL_RANGE=200.
# Collision boxes around the body axis (world units), facing right.
HIT=(-74,-12,78,12)
HURT=(-92,-28,92,28)
STATES=('patrol','approach','warning','charge','brake','return','dead')
# Atlas: lights × jets × tilt × facing. Cell size and pivot match the sheet.
SHEET_CELL=(400,170)
LIGHTS=('cyan','alert')
JETS=('idle','flicker','boost')
TILTS=(-24,-12,0,12,24)


def spawns(config,cycle=1):
    """Sharks of a level: always SHARKS, plus CYCLE_SHARKS from the second cycle on."""
    base=tuple(getattr(config,'SHARKS',()))
    return base+tuple(getattr(config,'CYCLE_SHARKS',())) if cycle>=2 else base


class Shark:
    def __init__(self,index,spawns):
        self.index=index;self.home=spawns[index];self.reset()

    def reset(self):
        self.clock=self.previous_clock=self.index*.37
        self.x,self.y=self.patrol_position();self.px,self.py=self.x,self.y
        self.vx=self.vy=0.;self.facing=1 if math.cos(self.clock*.5)>=0 else -1
        self.state='patrol';self.alive=True
        self.timer=self.previous_timer=0.;self.cooldown=0.
        self.lane=self.y;self.goal_x=self.x
        self.tilt=self.previous_tilt=0.
        # Every second attack comes from behind Jack (Franck's choice, 18/12/2026).
        self.attacks=0;self.behind=False

    def patrol_position(self):
        return self.home[0]+math.sin(self.clock*.5)*PATROL_RANGE,self.home[1]+math.sin(self.clock*1.1)*22

    def change(self,state):
        self.state=state;self.timer=self.previous_timer=0.

    @property
    def hurtbox(self):return pg.Rect(round(self.x+HURT[0]),round(self.y+HURT[1]),HURT[2]-HURT[0],HURT[3]-HURT[1])

    def sees(self,hero):
        dx=hero.x-self.x
        return abs(dx)<SIGHT and hero.y-LANE>self.y-40

    def blocked(self,dx,dy,platforms):
        start=(self.x,self.y);end=(self.x+dx,self.y+dy)
        box=pg.Rect(0,0,HIT[2]-HIT[0],HIT[3]-HIT[1])
        for rect in obstacle_boxes(platforms,start,end,(box.w,box.h)):
            if not rect.collidepoint(start) and rect.clipline(start,end):return True
        return False

    def steer(self,target,dt,speed,accel=1600.):
        dx,dy=target[0]-self.x,target[1]-self.y;distance=math.hypot(dx,dy)
        pace=min(speed,distance*3.)
        desired=(dx/distance*pace,dy/distance*pace) if distance else (0.,0.)
        ax,ay=desired[0]-self.vx,desired[1]-self.vy;length=math.hypot(ax,ay)
        weight=min(1.,accel*dt/length) if length else 1.
        self.vx+=ax*weight;self.vy+=ay*weight

    def move(self,dt,platforms,solid=True):
        dx,dy=self.vx*dt,self.vy*dt
        if solid and self.blocked(dx,dy,platforms):return True
        self.x+=dx;self.y+=dy;return False

    def update(self,dt,hero,platforms,can_attack=True):
        self.px,self.py=self.x,self.y;self.previous_tilt=self.tilt
        self.previous_clock=self.clock;self.clock+=dt
        self.previous_timer=self.timer;self.timer+=dt
        self.cooldown=max(0.,self.cooldown-dt)
        if not self.alive:
            if self.timer>=DEATH_TIME:
                self.timer=self.previous_timer=DEATH_TIME;self.vx=self.vy=0.
                return None
            self.vy=min(420.,self.vy+700*dt);self.x+=self.vx*dt;self.y+=self.vy*dt
            self.vx*=math.exp(-2*dt);self.tilt=min(24.,self.tilt+40*dt)
            return None
        event=None
        if self.state=='patrol':
            x,y=self.patrol_position()
            self.vx=(x-self.x)/dt if dt else 0.;self.vy=(y-self.y)/dt if dt else 0.
            self.x,self.y=x,y
            if abs(self.vx)>4:self.facing=1 if self.vx>0 else -1
            if can_attack and self.cooldown<=0 and self.sees(hero):
                self.behind=self.attacks%2==1;self.attacks+=1
                side=-hero.face if self.behind else hero.face
                self.lane=hero.y-LANE;self.goal_x=hero.x+side*SIDE
                self.change('approach');event='approach'
        elif self.state=='approach':
            self.lane=hero.y-LANE
            side=1 if self.goal_x>=hero.x else -1
            self.goal_x=hero.x+side*SIDE
            # Going round to Jack's other side, stay high above his head.
            crossing=(self.x-hero.x)*side<60
            self.steer((self.goal_x,min(self.lane,hero.y-230) if crossing else self.lane),dt,APPROACH_SPEED)
            self.facing=-side
            # The swoop passes behind the wooden ledges, like the gulls.
            self.move(dt,platforms,solid=False)
            arrived=math.hypot(self.goal_x-self.x,self.lane-self.y)<30
            if not can_attack:self.change('return');self.cooldown=REARM
            elif arrived or self.timer>=APPROACH_TIME:
                self.change('warning');event='warning'
        elif self.state=='warning':
            if self.timer<WARNING-AIM_LOCK:self.lane=hero.y-LANE
            self.steer((self.x,self.lane),dt,320.,1600.)
            self.vx*=math.exp(-8*dt)
            self.move(dt,platforms,solid=False)
            if abs(hero.x-self.x)>4 and self.timer<WARNING-AIM_LOCK:self.facing=1 if hero.x>self.x else -1
            if not can_attack:self.change('return');self.cooldown=REARM
            elif self.timer>=WARNING-1e-9:
                self.vx=self.facing*CHARGE_SPEED;self.vy=0.
                if abs(self.y-self.lane)<12:self.y=self.lane
                self.change('charge');event='charge'
        elif self.state=='charge':
            hit_wall=self.move(dt,platforms)
            if hit_wall or self.timer>=CHARGE_TIME or not can_attack:
                if hit_wall:self.vx*=.4
                self.change('brake');self.cooldown=REARM
        elif self.state=='brake':
            # Overshoot, then climb in a U back towards the patrol altitude.
            self.steer((self.x+self.facing*60,self.home[1]),dt,360.,1100.)
            self.move(dt,platforms,solid=False)
            if self.timer>=BRAKE_TIME:self.change('return')
        elif self.state=='return':
            target=self.patrol_position()
            self.steer(target,dt,300.,900.)
            self.move(dt,platforms,solid=False)
            if abs(self.vx)>8:self.facing=1 if self.vx>0 else -1
            if math.hypot(self.x-target[0],self.y-target[1])<6:
                self.x,self.y=target;self.change('patrol')
        speed=abs(self.vx)+1e-6
        target_tilt=max(-24.,min(24.,math.degrees(math.atan2(-self.vy,speed)))) if self.state in ('approach','brake','return') else 0.
        self.tilt+=(target_tilt-self.tilt)*min(1.,dt*8)
        return event

    def hits(self,hero):
        # Only the attack itself bites; the patrol and the swoop stay harmless.
        if not self.alive or self.state not in ('warning','charge','brake'):return False
        height=max(hero.body_height,round(54-22*hero.previous_crouch))
        top=hero.y-height;previous_top=hero.py-height
        # Sweep the hero's box relative to the shark between the two steps.
        start=(hero.px-self.px,(previous_top+hero.py)/2-self.py)
        end=(hero.x-self.x,(top+hero.y)/2-self.y)
        bounds=(HIT[0]-15,HIT[1]-height/2,HIT[2]+15,HIT[3]+height/2)
        if self.facing<0:bounds=(-bounds[2],bounds[1],-bounds[0],bounds[3])
        return segment_box(start,(end[0]-start[0],end[1]-start[1]),bounds)

    def ignite(self):
        if not self.alive:return False
        self.alive=False;self.change('dead');self.vy=-60.;self.vx*=.4
        return True

    def position(self,alpha=1.):
        alpha=max(0.,min(1.,alpha))
        return self.px+(self.x-self.px)*alpha,self.py+(self.y-self.py)*alpha

    def sample(self,alpha=1.):
        alpha=max(0.,min(1.,alpha))
        light='alert' if self.state in ('warning','charge') or (self.state=='approach' and self.timer>.25) else 'cyan'
        clock=self.previous_clock+(self.clock-self.previous_clock)*alpha
        if not self.alive:jets='idle'
        elif self.state in ('charge','approach','brake'):jets='boost'
        elif self.state=='warning':jets='boost' if int(clock*24)%2 else 'flicker'
        else:jets='idle' if int(clock*12)%2 else 'flicker'
        tilt=self.previous_tilt+(self.tilt-self.previous_tilt)*alpha
        tilt=min(TILTS,key=lambda value:abs(value-tilt))
        return light,jets,tilt,self.facing


class SharkSprites:
    @classmethod
    @lru_cache(maxsize=2)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        sheet=load_image(str(assets/'shark-robot-v1.png')).convert_alpha()
        frames={}
        for row,light in enumerate(LIGHTS):
            for column,jets in enumerate(JETS):
                cell=sheet.subsurface((column*SHEET_CELL[0],row*SHEET_CELL[1],*SHEET_CELL))
                for tilt in TILTS:
                    # The sheet faces right; positive tilt raises the snout.
                    image=pg.transform.rotozoom(cell,tilt,1.) if tilt else cell.copy()
                    frames[(light,jets,tilt,1)]=image
                    frames[(light,jets,-tilt,-1)]=pg.transform.flip(image,True,False)
        self.cell=(max(i.get_width() for i in frames.values()),max(i.get_height() for i in frames.values()))
        columns=10;keys=list(frames)
        self.atlas=pg.Surface((columns*self.cell[0],math.ceil(len(keys)/columns)*self.cell[1]),pg.SRCALPHA).convert_alpha()
        self.areas={}
        for index,key in enumerate(keys):
            image=frames[key];area=pg.Rect(index%columns*self.cell[0],index//columns*self.cell[1],*self.cell)
            self.atlas.blit(image,image.get_rect(center=area.center));self.areas[key]=area
        self.images=[self.atlas]

    def draw(self,canvas,enemy,cam,alpha,explosions=None):
        t=enemy.previous_timer+(enemy.timer-enemy.previous_timer)*max(0.,min(1.,alpha))
        if not enemy.alive and t>=DEATH_TIME:return
        x,y=enemy.position(alpha)
        if enemy.alive or t<DEATH_TIME*.7:
            light,jets,tilt,facing=enemy.sample(alpha)
            # Facing left mirrors the image, so the stored tilt is mirrored too.
            key=(light,jets,tilt if facing>0 else -tilt,facing)
            px,py=canvas.point((x-cam,y))
            canvas.native.blit(self.atlas,(px-self.cell[0]//2,py-self.cell[1]//2),self.areas[key])
        if not enemy.alive and explosions is not None:
            for offset,delay in ((-50,0.),(30,.12),(70,.28)):
                age=t-delay
                if 0<=age<DEATH_TIME-delay:
                    frame=min(15,int(age/(DEATH_TIME-delay)*16))
                    explosions.draw(canvas,('explosion',0,0,frame),x-cam+offset*enemy.facing,y)
