"""Resident painted waterfall frames, attached to the distant cave panorama."""
import math
import pygame as pg
from jumpingjack import baked_art
from jumpingjack.rendering import pixel

FRAMES=48
PERIOD=1.6


def baked_patch(patch,name,inputs,compute,*extra):
    """Fill patch (atlas, x, y, size and extra attributes) from its bake, or compute and record it."""
    baked=baked_art.load(name,inputs)
    if baked is not None and len(baked[0])==1:
        patch.atlas=baked[0][0];values=baked[1]
        patch.x,patch.y=values[:2];patch.size=tuple(values[2:4])
        for attribute,value in zip(extra,values[4:]):setattr(patch,attribute,value)
    else:
        compute()
        values=[patch.x,patch.y,*patch.size,*(getattr(patch,attribute) for attribute in extra)]
        baked_art.record(name,[patch.atlas],values,inputs)
    patch.images=[patch.atlas]


class CaveWaterfall:
    def __init__(self,painting,scale,crop_y,crop_x):
        baked_patch(self,'secret-cave-waterfall',[list(painting.get_size()),scale,crop_y,crop_x],
                    lambda:self.compute(painting,scale,crop_y,crop_x),'sound_x')

    def compute(self,painting,scale,crop_y,crop_x):
        # Original lake illustration: water only, from the fixed lip to the
        # splash. Restrict pale/cool pixels as well, preserving the rock face.
        channel=((1328,315),(1355,312),(1356,355),(1357,410),(1353,463),
                 (1347,493),(1361,505),(1380,513),(1366,523),(1300,524),
                 (1280,517),(1299,504),(1310,491),(1317,449),(1318,408),(1322,360))
        points=[(round(x*scale)-crop_x,round(y*scale)-crop_y) for x,y in channel]
        area=pg.Rect(min(x for x,y in points)-3,min(y for x,y in points)-2,
                     max(x for x,y in points)-min(x for x,y in points)+7,
                     max(y for x,y in points)-min(y for x,y in points)+10)
        base=painting.subsurface(area).copy()
        mask=pg.Surface(area.size,pg.SRCALPHA)
        pg.draw.polygon(mask,(255,255,255,255),[(x-area.x,y-area.y) for x,y in points])
        pixels=[]
        for y in range(area.h):
            for x in range(area.w):
                if not mask.get_at((x,y)).a:continue
                r,g,b,_a=base.get_at((x,y))
                cool=max(0,min(1,(b-r-12)/42))*max(0,min(1,(b-105)/75))
                alpha=round(235*cool*min(1,y/6))
                if alpha:pixels.append((x,y,alpha))
        self.atlas=pg.Surface((area.w*8,area.h*6),pg.SRCALPHA).convert_alpha()
        ix=round(1328*scale)-crop_x-area.x;iy=round(514*scale)-crop_y-area.y
        for frame in range(FRAMES):
            phase=math.tau*frame/FRAMES;image=pg.Surface(area.size,pg.SRCALPHA)
            for x,y,alpha in pixels:
                pulse=.5+.5*math.sin(phase*3-y*.18+x*.12)
                gain=.76+.46*pulse+.035*math.sin(phase*5-y*.31+x*.27)
                r,g,b,_a=base.get_at((x,y))
                image.set_at((x,y),(min(255,round(r*gain)),min(255,round(g*gain)),
                                   min(255,round(b*gain)),alpha))
            for mote in range(7):
                t=(frame/FRAMES+mote/7)%1;direction=-1 if mote%2 else 1
                x=round(ix+direction*(5+24*t));y=round(iy-28*t*(1-t))
                pg.draw.line(image,(177,230,239,round(115*math.sin(math.pi*t))),
                             (x,y),(x,y+2))
            for ring in range(2):
                t=(frame/FRAMES+ring*.5)%1;radius=8+round(31*t)
                pg.draw.arc(image,(131,210,229,round(80*math.sin(math.pi*t))),
                            (ix-radius,iy+3,radius*2,5+round(4*t)),0,math.pi,1)
            self.atlas.blit(image,(frame%8*area.w,frame//8*area.h))
        self.x=1920+area.x;self.y=area.y;self.size=area.size
        self.sound_x=self.x+ix
        self.images=[self.atlas]

    def draw(self,native,offset,time):
        width,height=self.size;x=self.x-offset
        if x>=1920 or x+width<=0:return
        phase=(time%PERIOD)/PERIOD*FRAMES;frame=int(phase)
        native.blit(self.atlas,(x,self.y),(frame%8*width,frame//8*height,width,height))
        opacity=pixel((phase-frame)*255)
        if opacity:
            frame=(frame+1)%FRAMES
            native.blit_faded(self.atlas,(x,self.y),(frame%8*width,frame//8*height,width,height),opacity)


class CaveLake:
    FRAMES=16
    PERIOD=6.4
    AMPLITUDE=1.25

    def __init__(self,painting,panorama,scale,crop_y,crop_x):
        baked_patch(self,'secret-cave-lake',[list(painting.get_size()),list(panorama.get_size()),scale,crop_y,crop_x],
                    lambda:self.compute(painting,panorama,scale,crop_y,crop_x))

    def compute(self,painting,panorama,scale,crop_y,crop_x):
        # A still-water margin surrounds the banks and islands. The small
        # displacement moves painted reflections, never a shoreline or rock.
        outline=((455,548),(623,535),(697,530),(770,535),(843,539),(905,536),
                 (942,500),(998,486),(1098,486),(1147,502),(1200,526),
                 (1385,530),(1455,532),(1473,547),(1507,569),(1540,585),
                 (1580,608),(1615,625),(1650,645),(1660,675),(1640,709),
                 (1580,726),(1470,743),(1330,747),(1185,745),(1050,750),
                 (920,746),(790,750),(650,742),(515,747),(430,733),(360,738),
                 (295,724),(260,695),(235,657),(260,638),(307,628),
                 (350,615),(401,604),(419,582),(445,570))
        mask=pg.Surface(painting.get_size(),pg.SRCALPHA).convert_alpha()
        pg.draw.polygon(mask,(255,255,255,255),
                        [(round(x*scale)-crop_x,round(y*scale)-crop_y) for x,y in outline])
        area=mask.get_bounding_rect();mask=mask.subsurface(area).copy()
        # Feather inward, then clip to the exact water outline again.
        soft=pg.transform.smoothscale(mask,(max(1,area.w//12),max(1,area.h//12)))
        soft=pg.transform.smoothscale(soft,area.size)
        mask.blit(soft,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        for y in range(area.h):
            for x in range(area.w):
                if not mask.get_at((x,y)).a:continue
                px,py=area.x+x,area.y+y
                if painting.get_at((px,py))!=panorama.get_at((1920+px,py)):
                    # The opaque cave passage is baked into the panorama.
                    # Its silhouette must also occlude the moving lake.
                    mask.set_at((x,y),(255,255,255,0))
        # Alpha alone fades the water; grey mask RGB would darken its border.
        mask.fill((255,255,255),special_flags=pg.BLEND_RGB_MAX)
        base=painting.subsurface(area).convert_alpha()
        base.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        padding=6;source=pg.Surface((area.w+padding*2,area.h),pg.SRCALPHA).convert_alpha()
        source.blit(base,(padding,0))
        for x,sample in ((0,0),(area.w+padding,area.w-1)):
            edge=base.subsurface((sample,0,1,area.h))
            source.blit(pg.transform.scale(edge,(padding,area.h)),(x,0))
        self.atlas=pg.Surface((area.w,area.h*self.FRAMES),pg.SRCALPHA).convert_alpha()
        for frame in range(self.FRAMES):
            phase=math.tau*frame/self.FRAMES
            image=pg.Surface(area.size,pg.SRCALPHA).convert_alpha()
            for y in range(area.h):
                depth=y/max(1,area.h-1)
                shift=round(self.AMPLITUDE*(.6+2.2*depth)*(math.sin(phase-y*.057)+.35*math.sin(phase*2+y*.029)))
                lift=round(self.AMPLITUDE*depth*math.sin(phase+y*.064))
                row=max(0,min(area.h-1,y+lift))
                image.blit(source,(0,y),(padding+shift,row,area.w,1))
            image.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
            self.atlas.blit(image,(0,frame*area.h))
        self.x=1920+area.x;self.y=area.y;self.size=area.size
        self.images=[self.atlas]

    def draw(self,native,offset,time):
        width,height=self.size;x=self.x-offset
        if x>=1920 or x+width<=0:return
        phase=(time%self.PERIOD)/self.PERIOD*self.FRAMES;frame=int(phase)
        native.blit(self.atlas,(x,self.y),(0,frame*height,width,height))
        opacity=pixel((phase-frame)*255)
        if opacity:
            native.blit_faded(self.atlas,(x,self.y),
                              (0,((frame+1)%self.FRAMES)*height,width,height),opacity)
