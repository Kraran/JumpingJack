"""Soft ceiling shafts prepared once; deterministic light and drifting dust."""
import math
import pygame as pg
from jumpingjack import baked_art
from jumpingjack.rendering import pixel

PERIOD=8.
# Aperture edges and base in native room pixels, followed by shaft depth.
OPENINGS=(((400,740,205,680),),
          ((235,385,190,650),),
          ((425,530,160,650),(1030,1165,160,650),(1465,1555,160,650)),
          ((1160,1490,200,720),))


class GallerySunlight:
    def __init__(self,rooms,openings=OPENINGS,*,lean=-225,tint=(255,232,181),sway_range=90,bake=None):
        """bake: name of the saved shafts in assets/baked/, or None to always compute them."""
        self.images=[];self.shafts=[];self.lean=lean
        # A fifth coordinate overrides the common direction for individual windows.
        self.leans=[a[4] if len(a)==5 else lean for group in openings for a in group]
        # The shafts depend on the room layout only, never on the painted pixels.
        inputs=[[[image.get_width(),room_x] for image,room_x,_ in rooms],
                [[list(a) for a in apertures] for apertures in openings],lean,list(tint),sway_range]
        baked=baked_art.load(bake,inputs) if bake else None
        if baked is not None and len(baked[0])==3*len(baked[1])+1:
            images,shafts=baked
            for index,(x,top,left,right,depth) in enumerate(shafts):
                self.shafts.append((tuple(images[index*3:index*3+3]),x,top,left,right,depth))
            self.images=list(images);self.mote=images[-1]
            return
        self.compute(rooms,openings,lean,tint,sway_range)
        if bake:baked_art.record(bake,self.images,[list(shaft[1:]) for shaft in self.shafts],inputs)

    def compute(self,rooms,openings,lean,tint,sway_range):
        for room,((image,room_x,_),apertures) in enumerate(zip(rooms,openings)):
            limit=rooms[room+1][1]-room_x if room+1<len(rooms) else image.get_width()
            for aperture in apertures:
                left,right,top,depth=aperture[:4]
                lean=self.leans[len(self.shafts)]
                # Light leans left like the painted shafts; feather every edge
                # and terminate above the floor rather than lighting the pits.
                origin=max(0,left+min(0,lean)-75)
                width=min(limit-origin,right-origin+max(0,lean)+90)
                poses=[]
                # Three complete shafts: their origins coincide, while the
                # lower light fans sway. Crossfade resident poses at runtime.
                for sway in (-sway_range,0,sway_range):
                    texture=pg.Surface((width,depth),pg.SRCALPHA).convert_alpha()
                    for y in range(depth):
                        t=y/depth;center=(left+right)/2-origin+lean*t+sway*t
                        radius=(right-left)*.38+35*t
                        fade=min(1,y/28)*min(1,(1-t)*5)*(1-t)**.45
                        for x in range(max(0,int(center-radius)),min(width,int(center+radius)+1)):
                            u=(x-center)/radius
                            edge=max(0,1-u*u)**2
                            streak=.48+.52*(.5+.5*math.cos(u*math.pi*5))**3
                            texture.set_at((x,y),(*tint,round(145*fade*edge*streak)))
                    poses.append(texture);self.images.append(texture)
                self.shafts.append((tuple(poses),room_x+origin,top,left-origin,right-origin,depth))
        self.mote=pg.Surface((7,7),pg.SRCALPHA).convert_alpha()
        for y in range(7):
            for x in range(7):
                self.mote.set_at((x,y),(255,244,211,round(220*max(0,1-math.hypot(x-3,y-3)/3)**2)))
        self.images.append(self.mote)

    def draw(self,native,offset,time,*,strength=1.):
        phase=(time%PERIOD)/PERIOD*math.tau
        for index,(poses,x,y,left,right,depth) in enumerate(self.shafts):
            image=poses[0]
            screen=x-offset
            if screen>=1920 or screen+image.get_width()<=0:continue
            position=1+math.sin(phase+index*1.7)
            first=min(1,int(position));blend=position-first
            opacity=pixel(strength*(210+40*math.sin(phase*2+index)))
            native.blit_faded(poses[first],(screen,y),image.get_rect(),pixel(opacity*(1-blend)))
            native.blit_faded(poses[first+1],(screen,y),image.get_rect(),pixel(opacity*blend))
            for mote in range(9):
                t=((time%PERIOD)/PERIOD+mote/9+index*.137)%1
                # Motes fade in and out so the loop never visibly teleports.
                mx=(left+right)/2+self.leans[index]*t+math.sin(phase+mote*2.4)*((right-left)*.22)
                my=30+t*(depth-80)
                if 0<=mx<image.get_width()-7:
                    alpha=pixel(180*math.sin(t*math.pi)**2)
                    native.blit_faded(self.mote,(screen+mx,y+my),self.mote.get_rect(),alpha)
