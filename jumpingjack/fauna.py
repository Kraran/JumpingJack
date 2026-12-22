"""Small scenery actors. Their clocks, positions and random stream are cosmetic."""
import math
import random

from jumpingjack.gpu_render import SCALE, DESIGN
from jumpingjack.image_loading import load_image
from jumpingjack.rendering import pixel

SPECIES=('frog','fennec','cat','pigeon','crab','rat')
CELL=80
FLOOR=620
# (Centre, support height) in design units. Malibu is independent of 17.
SITES={
    1:('fennec',((4080,470),)),
    2:('fennec',((6200,380),)),
    5:('cat',((3110,455),)),
    8:('cat',((4430,280),)),
    9:('frog',((2570,FLOOR),(4940,FLOOR))),
    13:('pigeon',((3060,FLOOR),(10220,FLOOR))),
    'malibu':('crab',((9480,FLOOR),)),
}
SEWER_SITES={1:(640,4575),2:(3110,FLOOR),3:(1724,FLOOR),4:(1020,2475)}
RANGE={'frog':112,'fennec':0,'cat':0,'pigeon':170,'crab':90,'rat':96}
IDLE={'frog':.78,'fennec':1.65,'cat':2.12,'pigeon':.92,'crab':1.15,'rat':1.48}
ALERT={'frog':.78,'fennec':1.55,'cat':1.8,'pigeon':1.38,'crab':.8,'rat':.64}


def residents(level,secret=False,malibu=False,platforms=(),*,sewer_stage=0):
    if sewer_stage:return (Animal('rat',*SEWER_SITES[sewer_stage]),)
    key='malibu' if malibu else None if secret else level
    if key not in SITES:return ()
    kind,sites=SITES[key]
    animals=tuple(Animal(kind,x,y) for x,y in sites)
    if kind=='pigeon':
        # Allow room for the raised wingtips below the low steel girders.
        reach=RANGE[kind]+18
        for animal in animals:
            for p in platforms:
                if p.x-reach<animal.home<p.x+p.w+reach and p.y+p.h<animal.floor:
                    animal.ceiling=min(animal.ceiling,max(0,animal.floor-p.y-p.h-34))
    return animals


class Animal:
    def __init__(self,kind,home,floor=FLOOR):
        self.kind=kind
        self.floor=floor
        self.home=self.x=self.px=home
        self.z=self.pz=0.
        self.ceiling=106
        rng=random.Random(home)
        self.sequence=0
        self.face=rng.choice((-1,1))
        self.pose=0
        self.action=None
        self.wait=rng.uniform(.25,3.)
        self.armed=True
        self.cooldown=0.

    def begin(self,alert,hero_x):
        self.action='alert' if alert else 'idle'
        self.age=0.
        self.start=self.x
        self.duration=(ALERT if alert else IDLE)[self.kind]
        if self.kind in ('cat','fennec'):
            if alert:self.face=1 if hero_x>self.x else -1
            return
        direction=(1 if self.x>=hero_x else -1) if alert else self.face
        radius=RANGE[self.kind]
        if not alert:
            if self.kind in ('pigeon','rat'):return
            radius*=.48
            if self.x!=self.home:direction=1 if self.x<self.home else -1
        self.target=self.home+direction*radius
        if self.target==self.start:self.target=self.home
        self.face=1 if self.target>=self.x else -1

    def update(self,dt,hero,sound):
        self.px,self.pz=self.x,self.z
        self.cooldown=max(0.,self.cooldown-dt)
        distance=math.hypot(self.x-hero.x,self.floor-hero.y)
        if distance>325 and not self.cooldown and not self.armed:
            self.armed=True
            if self.kind=='rat' and self.x!=self.home:
                # Return quietly once the player has left the escape route.
                self.action='return'
                self.age=0.
                self.duration=.85
                self.start,self.target=self.x,self.home
                self.face=1 if self.home>self.x else -1
        # Finish a jump before changing direction. Never retrigger while camping.
        if self.armed and distance<155 and hero.y<=self.floor+60 and (self.kind!='frog' or not self.z):
            self.armed=False
            self.cooldown=4.
            self.begin(True,hero.x)
            sound('fauna_'+self.kind,self.x)
        if self.action is None:
            self.wait-=dt
            if self.wait>0 or distance<165 or not self.armed:return
            self.begin(False,hero.x)
        self.age+=dt
        t=min(1.,self.age/self.duration)
        alert=self.action=='alert'
        if self.kind=='frog':
            u=max(0.,min(1.,(t-.15)/.68))
            self.x=self.start+(self.target-self.start)*u
            self.z=(38 if alert else 25)*4*u*(1-u)
            self.pose=1 if t<.15 else 2 if t<.68 else 3
        elif self.kind=='pigeon':
            if alert:
                u=max(0.,min(1.,(t-.06)/.88))
                self.x=self.start+(self.target-self.start)*u
                self.z=self.ceiling*math.sin(math.pi*u) if 0<u<1 else 0.
                self.pose=(4,5,6,7,6,5)[int(self.age*32)%6] if self.z>19 else 4 if self.z>2 else 3
            else:self.pose=(1,2,1,2,1,3)[int(t*6)%6]
        elif self.kind=='rat':
            if alert or self.action=='return':
                # Brief startle, then a dash with a short braking phase.
                u=max(0.,min(1.,(t-.11)/.82))
                self.x=self.start+(self.target-self.start)*u*u*(3-2*u)
                self.pose=(3,4,5,4)[int(u*16)%4] if 0<u<1 else 2
            else:self.pose=(2,0,1,1,1,0,2)[int(t*7)%7]
        elif self.kind=='crab':
            u=max(0.,min(1.,(t-.16)/.78))
            self.x=self.start+(self.target-self.start)*u
            self.pose=2 if t<.16 else (1 if int(t*12)%2 else 3)
        elif self.kind=='fennec':
            self.pose=(2 if t<.78 else 3) if alert else (1 if t<.18 else 3 if t<.64 else 0)
        else:
            self.pose=(1 if t<.14 else 0) if alert else (1,2,3,1,2,3,1)[int(t*7)%7]
        if t>=1:
            self.action=None
            self.pose=0
            # Keep rewind snapshots small and never advance the gameplay RNG.
            self.sequence+=1
            self.wait=random.Random(self.home+7919*self.sequence).uniform(2.4,6.8)


class FaunaSprites:
    def __init__(self,assets):
        self.atlas=load_image(assets/'fauna'/'wildlife.png').convert_alpha()
        self.images=[self.atlas]

    def draw(self,canvas,animals,camera,alpha):
        for animal in animals:
            x=animal.px+(animal.x-animal.px)*alpha-camera
            if not -40<x<DESIGN[0]+40:continue
            z=animal.pz+(animal.z-animal.pz)*alpha
            col=animal.pose
            row=2*SPECIES.index(animal.kind)+(animal.face<0)
            left=pixel(x*SCALE)-CELL//2
            top=pixel(animal.floor*SCALE)+3-52
            if z<50:
                canvas.blit(self.atlas,(left,top),((8+int(z>=15))*CELL,row*CELL,CELL,CELL))
            canvas.blit(self.atlas,(left,top-pixel(z*SCALE)),(col*CELL,row*CELL,CELL,CELL))
