"""Local wall time on the Art Deco clock, independent of the run timer."""
from math import cos,sin,tau
from time import localtime

import pygame as pg


X,Y=2063,274


def restore_dial(wall):
    # The painted hands point at ten and two. Back those sectors with the
    # corresponding lower marble and indices, leaving the brass rim intact.
    face=wall.subsurface((X-108,Y-108,217,217)).copy()
    for y in range(-92,33):
        for x in range(-104,105):
            radius=x*x+y*y
            if radius>=104**2:continue
            color=face.get_at((108+x,108+y))
            if y<0 and -y<1.38*abs(x) and (abs(x)<64 or y<-16):
                color=face.get_at((108+x,108-y))
            if radius<34**2:
                # Blend clean marble across the old counterweights and shadow.
                marble=face.get_at((108+x,151+y//2))
                color=color.lerp(marble,min(1,(34-radius**.5)/10))
            wall.set_at((X+x,Y+y),color)


def hand_frame(angle,length,width,tail,second):
    # Render only the bounding rectangle of each pose, at triple resolution.
    dx,dy=sin(angle),-cos(angle)
    points=[(dx*r,dy*r) for r in (-tail,length)]
    x,y=(round(min(axis))-9 for axis in zip(*points))
    w,h=(round(abs(a-b))+20 for a,b in zip(*points))
    image=pg.Surface((w*3,h*3),pg.SRCALPHA)
    def point(r,side=0,drop=0):
        return round((dx*r-dy*side-x)*3),round((dy*r+dx*side-y+drop)*3)
    def blade(color,half,drop=0):
        pg.draw.polygon(image,color,[point(r,s,drop) for r,s in
            ((-tail,-half*.72),(0,-half),(length-8,-half*.52),(length,0),
             (length-8,half*.52),(0,half),(-tail,half*.72))])
    blade((20,10,5,170),width+1,3)
    blade((88,34,8),width+.6)
    blade((237,57,39) if second else (222,143,51),width)
    pg.draw.line(image,(255,161,93) if second else (255,228,147),
                 point(-tail+1,-width*.4),point(length-4,-width*.26),2 if second else 5)
    if second:
        pg.draw.circle(image,(249,67,41),point(-tail+4),12)
        pg.draw.circle(image,(72,34,19),point(-tail+4),6)
    return pg.transform.smoothscale(image,(w,h)),x,y


class LobbyClock:
    def __init__(self,wall):
        hub=wall.subsurface((X-10,Y-10,21,21)).copy()
        restore_dial(wall)
        self.hub=pg.Surface((21,21),pg.SRCALPHA).convert_alpha()
        pg.draw.circle(self.hub,'white',(10,10),9)
        self.hub.blit(hub,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        self.hands=[]
        self.images=[self.hub]
        for count,length,width,tail in ((720,65,5,14),(360,91,3.6,17),(60,101,1.35,25)):
            poses=[]
            for i in range(count):
                poses.append(hand_frame(tau*i/count,length,width,tail,count==60))
            # Pack by height to limit unused texture space.
            areas=[None]*count
            x=y=row=0
            for i in sorted(range(count),key=lambda j:poses[j][0].get_height(),reverse=True):
                sprite,ox,oy=poses[i]
                if x+sprite.get_width()>2048:x=0;y+=row;row=0
                areas[i]=(sprite.get_rect(topleft=(x,y)),ox,oy)
                x+=sprite.get_width()
                row=max(row,sprite.get_height())
            atlas=pg.Surface((2048,y+row),pg.SRCALPHA).convert_alpha()
            for (sprite,_,_),(rect,_,_) in zip(poses,areas):atlas.blit(sprite,rect)
            self.images.append(atlas)
            self.hands.append((atlas,areas))

    def draw(self,native,offset,left,right):
        center=X-offset
        if center+108<=left or center-108>=right:return
        now=localtime()
        indices=(((now.tm_hour%12)*60+now.tm_min+(now.tm_sec>=30))%720,
                 (now.tm_min*6+(now.tm_sec+5)//10)%360,now.tm_sec%60)
        for (atlas,areas),index in zip(self.hands,indices):
            area,x,y=areas[index]
            self._blit(native,atlas,area,center+x,Y+y,left,right)
        self._blit(native,self.hub,self.hub.get_rect(),center-10,Y-10,left,right)

    @staticmethod
    def _blit(native,image,area,x,y,left,right):
        start=max(0,left-x)
        end=min(area.w,right-x)
        if end>start:native.blit(image,(x+start,y),(area.x+start,area.y,end-start,area.h))
