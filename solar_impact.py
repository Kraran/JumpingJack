"""Prebaked contact channel and ballistic spark showers for solid ray impacts."""
from functools import lru_cache
import math
import random
import pygame as pg

FPS=120
FRAMES=48
SIZE=(512,384)
ORIGIN=(344,192)
COLUMNS=6


def surface_arcs(image,elapsed,power):
    """Bake coherent golden branches crawling over the foreground surface."""
    ox,oy=ORIGIN
    growth=min(1.,elapsed/.022)
    for index,(reach,rise) in enumerate(((37,-106),(97,-48),(113,23),(64,91),(13,116))):
        phase=index*2.17
        points=[ORIGIN]
        for step in range(1,10):
            u=step/9
            # Small continuous waves animate the forks without a random redraw.
            ripple=math.sin(math.pi*u)*(math.sin(u*23+elapsed*38+phase)*5+
                                        math.sin(u*47-elapsed*21+phase)*2)
            points.append((round(ox+(reach*u+ripple)*growth),
                           round(oy+(rise*u+ripple*.75)*growth)))
        pulse=.85+.15*math.sin(elapsed*51+phase)
        for step in range(1,len(points)):
            brightness=min(1.,power*pulse*(1-.50*step/9)*1.4)
            a,b=points[step-1],points[step]
            pg.draw.line(image,(255,150,32,round(58*brightness)),a,b,7 if step<5 else 5)
            pg.draw.line(image,(255,207,86,round(230*brightness)),a,b,3 if step<5 else 2)
            pg.draw.line(image,(255,255,211,round(255*brightness)),a,b,2 if step<6 else 1)
        for step in (4,7):
            root=points[step];side=-1 if (index+step)%2 else 1
            tip=(round(root[0]+(17+index*2)*growth),round(root[1]+side*(18+index*2)*growth))
            elbow=(round((root[0]+tip[0])/2+3*math.sin(phase+elapsed*31)),
                   round((root[1]+tip[1])/2))
            glow=round(190*power*pulse)
            pg.draw.lines(image,(255,174,46,glow//2),False,(root,elbow,tip),4)
            pg.draw.lines(image,(255,232,147,glow),False,(root,elbow,tip),1)


class SolarImpact:
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls):return cls()

    def __init__(self):
        sheet=pg.Surface((SIZE[0]*COLUMNS,SIZE[1]*((FRAMES+COLUMNS-1)//COLUMNS)),pg.SRCALPHA)
        rng=random.Random(314159)
        # Dense initial detonation, then repeated showers while energy strikes.
        # A quarter of the sparks scatter in front of the surface. Leave ample
        # transparent space on that side so the plume never hits an atlas edge.
        particles=[(rng.uniform(0,.005),-rng.uniform(160,460) if index%4==0 else rng.uniform(320,1050),
                    rng.uniform(-640,600),rng.uniform(.17,.25),rng.uniform(.010,.023))
                   for index in range(48)]
        particles += [(wave*.026+rng.uniform(0,.006),-rng.uniform(140,420) if index%4==0 else rng.uniform(220,900),
                       rng.uniform(-620,580),rng.uniform(.15,.24),rng.uniform(.008,.020))
                      for wave in range(1,7) for index in range(20)]
        for frame in range(FRAMES):
            t=frame/FPS;image=pg.Surface(SIZE,pg.SRCALPHA);ox,oy=ORIGIN
            power=1 if t<.10 else math.exp(-(t-.10)/.055)
            flash=math.exp(-t/.032)
            # A short hot channel reaches the exact contact pixel. Its rounded
            # glow hides the atlas' tapered filament ends without extending damage.
            for radius,opacity in ((48,28),(30,62),(17,135),(7,255)):
                pg.draw.circle(image,(255,190 if radius>3 else 249,65 if radius>3 else 207,
                                      round(opacity*max(flash,power*.48))),ORIGIN,radius)
            if t<.09:
                radius=round(7+650*t)
                pg.draw.arc(image,(255,223,126,round(155*(1-t/.09))),
                            (ox-radius,oy-radius,radius*2,radius*2),math.pi/2,math.pi*1.5,2)
            for width,alpha in ((9,28),(5,90),(2,220)):
                pg.draw.line(image,(255,206,94,round(alpha*power)),(ox-66,oy),ORIGIN,width)
            surface_arcs(image,t,power)
            for birth,vx,vy,life,streak in particles:
                age=t-birth
                if not 0<=age<life:continue
                x=ox-vx*age;y=oy+vy*age+390*age*age
                tail=max(0.,age-streak)
                end=(round(ox-vx*tail),round(oy+vy*tail+390*tail*tail))
                fade=(1-age/life)**.6
                head=(round(x),round(y))
                pg.draw.line(image,(255,155,35,round(60*fade)),head,end,6 if fade>.5 else 3)
                pg.draw.line(image,(255,round(175+75*fade),round(45+145*fade),round(255*fade)),
                             head,end,3 if fade>.65 else 2 if fade>.3 else 1)
                if fade>.55:pg.draw.circle(image,(255,255,220,round(255*fade)),head,1)
            sheet.blit(image,(frame%COLUMNS*SIZE[0],frame//COLUMNS*SIZE[1]))
        self.images=(sheet,pg.transform.flip(sheet,True,False))

    def draw(self,canvas,x,y,elapsed,facing):
        if not 0<=elapsed<FRAMES/FPS:return
        frame=min(FRAMES-1,int(elapsed*FPS));w,h=SIZE
        area=pg.Rect(frame%COLUMNS*w,frame//COLUMNS*h,w,h)
        px,py=canvas.point((x,y));origin=ORIGIN[0]
        image=self.images[0]
        if facing<0:
            image=self.images[1];area.x=image.get_width()-area.right;origin=w-1-origin
        canvas.native.blit(image,(px-origin,py-ORIGIN[1]),area)
