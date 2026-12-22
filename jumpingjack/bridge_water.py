"""Preloaded alpine stream: moving reflections and foam, fixed stone banks."""
import math
import pygame as pg
from jumpingjack import baked_art
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel


class BridgeWater:
    FRAMES=64
    PERIOD=3.2
    TOP=86
    HEIGHT=64
    END_CAP=96

    @staticmethod
    def surface_height(x,phase):
        # Unequal wavelengths prevent a repeated scallop under each arch.
        return (7+3.4*math.sin(x*.027-phase)+2.1*math.sin(x*.061+phase*2)
                +.9*math.sin(x*.127-phase*3))

    BAKE='bavaria-bridge-water'

    def __init__(self,structure,texture):
        """texture: the stream material, or a callable returning it. It is only
        read when the baked mask and frames are missing."""
        self.width=structure.get_width()
        baked=baked_art.load(self.BAKE,inputs=list(structure.get_size()))
        if baked is not None and len(baked[0])==2:
            self.mask,self.atlas=baked[0];self.images=[self.atlas]
        else:self.compute(structure,texture() if callable(texture) else texture)

    def compute(self,structure,texture):
        # One continuous river crosses all three differently carved modules.
        tile=pg.transform.smoothscale(texture,(903,self.HEIGHT)).convert_alpha()
        joined=tile.subsurface((0,0,855,self.HEIGHT)).copy()
        for x in range(48):
            column=tile.subsurface((855+x,0,1,self.HEIGHT)).copy()
            column.set_alpha(round(255*(1-x/47)));joined.blit(column,(x,0))
        base=pg.Surface((self.width,self.HEIGHT),pg.SRCALPHA).convert_alpha()
        for x in range(0,self.width,855):base.blit(joined,(x,0))
        shade=pg.Surface(base.get_size(),pg.SRCALPHA)
        for y in range(24):pg.draw.line(shade,(8,25,27,round(48*(1-y/24))),(0,y),(self.width-1,y))
        base.blit(shade,(0,0));self.base=base
        mask=pg.Surface(base.get_size(),pg.SRCALPHA).convert_alpha()
        mask.fill((255,255,255,0))
        for y in range(self.HEIGHT):
            for x in range(self.width):
                opacity=max(0,255-2*structure.get_at((x,self.TOP+y)).a)
                if x<self.END_CAP or x>=self.width-self.END_CAP:opacity=0
                mask.set_at((x,y),(255,255,255,opacity))
        self.mask=mask
        # Soft reflections of the stone supports stay anchored as the river flows.
        piers=pg.mask.from_surface(mask,120)
        shadow=piers.to_surface(setcolor=(4,20,24,0),unsetcolor=(4,20,24,178))
        shadow=pg.transform.smoothscale(pg.transform.smoothscale(shadow,(114,5)),base.get_size())
        edge_row=self.HEIGHT-12
        edges=[x for x in range(1,self.width-1)
               if (mask.get_at((x,edge_row)).a>128)!=(mask.get_at((x-1,edge_row)).a>128)]
        self.atlas=pg.Surface((self.width,self.HEIGHT*self.FRAMES),pg.SRCALPHA).convert_alpha()
        for frame in range(self.FRAMES):
            phase=frame/self.FRAMES*math.tau
            image=pg.Surface(base.get_size(),pg.SRCALPHA).convert_alpha()
            for y in range(self.HEIGHT):
                shift=round(4*math.sin(phase+y*.23)+2*math.sin(phase*2-y*.16))
                row=max(0,min(self.HEIGHT-1,y+round(math.sin(phase+y*.21))))
                for left in (shift-self.width,shift,shift+self.width):
                    image.blit(base,(left,y),(0,row,self.width,1))
            image.blit(shadow,(0,0))
            foam=pg.Surface(base.get_size(),pg.SRCALPHA).convert_alpha()
            # Travelling crests advance one spacing per cycle: the loop closes
            # continuously instead of reversing or jumping back upstream.
            spacing=171
            for row in (20,31,42,54,61):
                for index in range(self.width//spacing):
                    x=round((index*spacing+phase/math.tau*spacing+row*13)%self.width)
                    length=round(20+7*math.sin(row+phase))
                    pg.draw.line(foam,(205,239,242,45),(x,row),(x+length,row-1),1)
            for edge in edges:
                radius=round(13+3*math.sin(phase+edge*.07))
                pg.draw.arc(foam,(215,240,231,105),(edge-radius,edge_row-6,radius*2,11),.12,math.pi-.12,1)
                pg.draw.arc(foam,(190,227,223,58),(edge-radius-6,edge_row+2,radius*2+12,9),math.pi+.12,math.tau-.12,1)
            # Soft, moving upper contour with occasional broken crest glints.
            # It is baked into each frame; no surface work happens during play.
            surface=pg.Surface(base.get_size(),pg.SRCALPHA)
            surface.fill((255,255,255,255))
            for x in range(self.width):
                edge=self.surface_height(x,phase)
                first=math.floor(edge)
                pg.draw.line(surface,(255,255,255,0),(x,0),(x,first))
                for y in range(first+1,first+4):
                    opacity=round(255*max(0.,min(1.,(y-edge)/3)))
                    surface.set_at((x,y),(255,255,255,opacity))
                if math.sin(x*.11-phase*2)+.45*math.sin(x*.039+phase)>.95:
                    foam.set_at((x,first+3),(183,220,216,62))
            image.blit(foam,(0,0))
            image.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
            image.blit(surface,(0,0),special_flags=pg.BLEND_RGBA_MULT)
            self.atlas.blit(image,(0,frame*self.HEIGHT))
        self.images=[self.atlas]
        baked_art.record(self.BAKE,(self.mask,self.atlas),inputs=list(structure.get_size()))

    def sample(self,time):
        phase=(time/self.PERIOD%1)*self.FRAMES
        frame=int(phase)
        return frame,(frame+1)%self.FRAMES,phase-frame

    def draw(self,canvas,platform,camera,time):
        left=pixel((platform.x-camera)*SCALE)
        right=pixel((platform.x+platform.w-camera)*SCALE)
        visible_left=max(0,left+self.END_CAP);visible_right=min(1920,right-self.END_CAP)
        if visible_right<=visible_left:return
        top=pixel(platform.y*SCALE)+self.TOP
        frame,following,weight=self.sample(time)
        for tile in range((right-left+self.width-1)//self.width):
            origin=left+tile*self.width
            a=max(visible_left,origin);b=min(visible_right,origin+self.width)
            if b<=a:continue
            area=(a-origin,frame*self.HEIGHT,b-a,self.HEIGHT)
            canvas.native.blit(self.atlas,(a,top),area)
            if weight:
                area=(a-origin,following*self.HEIGHT,b-a,self.HEIGHT)
                canvas.native.blit_faded(self.atlas,(a,top),area,round(weight*255))
