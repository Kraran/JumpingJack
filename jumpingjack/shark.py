"""Malibu robot shark: high patrol, swoop to Jack's lane, glowing warning,
horizontal charge, U-shaped climb, then rearm.

Art: design B (chrome and cyan) baked by tools/prepare_shark_flight.py from Franck's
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
# The second half of a turn mirrors the first around the frontal pose.
SWIM_FRAMES = 40
TURN_FRAMES = 30
TURN_HALF = math.pi / 6


def patrol_yaw(clock):
    # Reach the frontal pose exactly at each extremum of the S patrol.
    return max(-1., min(1., math.asin(math.cos(clock*.5))*2 / TURN_HALF))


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
        self.yaw = self.previous_yaw = patrol_yaw(self.clock)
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
        self.previous_yaw = self.yaw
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
        # Aim and collision timing use facing. Visual yaw can reverse mid-turn.
        target = patrol_yaw(self.clock) if self.state == 'patrol' else self.facing
        duration = .62
        if self.state == 'warning':
            duration = min(duration, max(.10, WARNING-self.timer))
        elif self.state == 'charge':
            duration = .14
        step = 2*dt/duration
        self.yaw += max(-step, min(step, target-self.yaw))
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

    def sample(self, alpha=1.):
        alpha = max(0., min(1., alpha))
        clock = self.previous_clock + (self.clock-self.previous_clock)*alpha
        yaw = self.previous_yaw + (self.yaw-self.previous_yaw)*alpha
        tilt = self.previous_tilt + (self.tilt-self.previous_tilt)*alpha
        turn = round((1-abs(yaw))*TURN_FRAMES)
        # One full tail beat per sixth of the patrol period.
        swim = round((clock+TURN_HALF)*6*SWIM_FRAMES/math.tau) % SWIM_FRAMES
        frame = SWIM_FRAMES+turn-1 if turn else swim
        alert = self.state in ('warning','charge') or (self.state=='approach' and self.timer>.25)
        bank = 10*math.sin(math.pi*yaw) if turn else 0.
        return int(alert), frame, 1 if yaw>=0 else -1, tilt*yaw+bank, clock


def draw_rotated(native, image, rect, center, size, angle, flip):
    dest = pg.Rect((0,0), size)
    dest.center = center
    if native.gpu:
        native.draw_calls += 1
        native.texture(image).draw(rect, dest, angle=-angle, flip_x=flip)
    else:
        sprite = image.subsurface(rect)
        if size != rect.size:
            sprite = pg.transform.smoothscale(sprite, size)
        if flip:
            sprite = pg.transform.flip(sprite, True, False)
        if angle:
            sprite = pg.transform.rotozoom(sprite, angle, 1.)
        native.surface.blit(sprite, sprite.get_rect(center=center))


class SharkSprites:
    @classmethod
    @lru_cache(maxsize=2)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        self.atlas = load_image(str(assets/'shark-flight-v2.png')).convert_alpha()
        self.jets = load_image(str(assets/'shark-jets-v2.png')).convert_alpha()
        self.images = [self.atlas, self.jets]
        self.areas = {(light,i): pg.Rect(i%10*360, (light*7+i//10)*192, 360,192)
                      for light in range(2) for i in range(SWIM_FRAMES+TURN_FRAMES)}

    def exhaust(self, native, enemy, center, light, frame, facing, angle, clock, t):
        turn = max(0, frame-SWIM_FRAMES+1)
        yaw = turn*math.pi/(2*TURN_FRAMES)
        visibility = max(0., 1-turn/19)
        if not visibility:
            return
        power = .30
        if enemy.state == 'approach':
            power += .48*min(1., t/.3)
        elif enemy.state == 'warning':
            power = .78+.15*t/WARNING+.06*math.sin(38*clock)
        elif enemy.state == 'charge':
            power = 1.20+.12*math.exp(-t*9)
        elif enemy.state == 'brake':
            power += .9*math.exp(-t*6)
        phase = frame*math.tau/SWIM_FRAMES if not turn else 0
        hinge = .18*math.sin(phase)
        pitch = math.radians(angle)
        tail = (-55-80*math.cos(hinge)-14*math.sin(hinge),
                7-80*math.sin(hinge)+14*math.cos(hinge))
        for engine, (x,y) in enumerate((tail,(-69,32))):
            x = facing*(x*math.cos(yaw)-max(0,x+110)*.38*math.sin(yaw))
            nozzle_x = center[0]+x*math.cos(pitch)+y*math.sin(pitch)
            nozzle_y = center[1]-x*math.sin(pitch)+y*math.cos(pitch)
            length = round(116*power*visibility*(.82 if engine else 1))
            height = round((19+25*power)*visibility)
            jet_angle = angle+facing*(17-math.degrees(hinge) if not engine else 16)
            a = math.radians(jet_angle)
            offset = facing*(length/2-4)
            mid = (round(nozzle_x-offset*math.cos(a)), round(nozzle_y+offset*math.sin(a)))
            i = int(clock*80+engine*13)%32
            rect = pg.Rect(i%8*128, (light*4+i//8)*48,128,48)
            draw_rotated(native, self.jets, rect, mid, (length,height), jet_angle, facing<0)

    def draw(self,canvas,enemy,cam,alpha,explosions=None):
        t=enemy.previous_timer+(enemy.timer-enemy.previous_timer)*max(0.,min(1.,alpha))
        if not enemy.alive and t>=DEATH_TIME:return
        x,y=enemy.position(alpha)
        if enemy.alive or t<DEATH_TIME*.7:
            light, frame, facing, angle, clock = enemy.sample(alpha)
            center = canvas.point((x-cam,y))
            if enemy.alive:
                self.exhaust(canvas.native,enemy,center,light,frame,facing,angle,clock,t)
            rect = self.areas[light,frame]
            draw_rotated(canvas.native,self.atlas,rect,center,rect.size,angle,facing<0)
        if not enemy.alive and explosions is not None:
            for offset,delay in ((-50,0.),(30,.12),(70,.28)):
                age=t-delay
                if 0<=age<DEATH_TIME-delay:
                    frame=min(15,int(age/(DEATH_TIME-delay)*16))
                    explosions.draw(canvas,('explosion',0,0,frame),x-cam+offset*enemy.facing,y)
