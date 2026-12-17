"""Small warm emission atlases, confined to the gate's four painted lamps."""
import math
import pygame as pg
from jumpingjack import baked_art

FRAMES=64
PERIOD=3.2
CELL_COLUMNS=8
# Original gateway coordinates: glass panes, centre and local wall glow radius.
LAMPS=(
    (((526,651),(557,651),(552,688),(531,688)),(543,669),54),
    (((981,651),(1011,651),(1006,688),(986,688)),(997,669),54),
    (((673,737),(687,737),(684,754),(676,754)),(680,746),26),
    (((851,737),(865,737),(861,754),(854,754)),(858,746),26))


BAKE='bavaria-gate-lights'


class CastleGateLights:
    def __init__(self,source,gateway):
        """source: the original gateway illustration, or a callable returning it.
        It is only read when the baked atlases are missing."""
        baked=baked_art.load(BAKE,inputs=list(gateway.get_size()))
        if baked is not None and len(baked[0])==len(LAMPS):
            self.images,areas=baked[0],[pg.Rect(area) for area in baked[1]]
            self.areas=areas;self.lamps=list(zip(self.images,areas))
        else:self.compute(source() if callable(source) else source,gateway)

    def compute(self,source,gateway):
        bounds=source.get_bounding_rect(min_alpha=32)
        sx=gateway.get_width()/bounds.w;sy=gateway.get_height()/bounds.h
        self.lamps=[];self.images=[];self.areas=[]
        for index,(glass,center,radius) in enumerate(LAMPS):
            cx=round((center[0]-bounds.x)*sx);cy=round((center[1]-bounds.y)*sy)
            radius=round(radius*min(sx,sy))
            area=pg.Rect(cx-radius,cy-radius,radius*2+1,radius*2+1)
            pane=pg.Surface(area.size,pg.SRCALPHA)
            points=[(round((x-bounds.x)*sx)-area.x,round((y-bounds.y)*sy)-area.y) for x,y in glass]
            pg.draw.polygon(pane,(255,255,255,255),points)
            atlas=pg.Surface((area.w*CELL_COLUMNS,area.h*(FRAMES//CELL_COLUMNS)),pg.SRCALPHA).convert_alpha()
            for frame in range(FRAMES):
                phase=frame/FRAMES*math.tau+index*.93
                strength=.72+.22*math.sin(phase)+.09*math.sin(phase*3+.4)+.045*math.sin(phase*7+.8)
                spread=.94+.06*math.sin(phase)
                image=pg.Surface(area.size,pg.SRCALPHA)
                for y in range(area.h):
                    for x in range(area.w):
                        distance=math.hypot((x-radius)/radius,(y-radius)/(radius*1.12))
                        glow=max(0,1-distance/spread)**2
                        core=0.
                        if pane.get_at((x,y)).a:
                            core=.55+.45*max(0,1-abs(x-radius)/max(1,radius*.25))
                        # RGB contains the emission intensity; opaque nonblack
                        # pixels give the same additive light on CPU and GPU.
                        r=round(strength*(42*glow+64*core))
                        g=round(strength*(23*glow+48*core))
                        b=round(strength*(5*glow+14*core))
                        if r:image.set_at((x,y),(r,g,b,255))
                flame_x=radius+round(math.sin(phase*3)*min(sx,sy)*1.6)
                flame_y=radius+round(math.sin(phase*2)*min(sx,sy)*1.3)
                flame=pg.Surface(area.size,pg.SRCALPHA)
                height=max(3,round((9 if index<2 else 4)*sy*(.9+.25*math.sin(phase*3))))
                pg.draw.polygon(flame,(round(100*strength),round(81*strength),round(35*strength),255),
                    ((flame_x,flame_y-height//2),(flame_x+2,flame_y+height//2),(flame_x-2,flame_y+height//2)))
                flame.blit(pane,(0,0),special_flags=pg.BLEND_RGBA_MULT)
                # The pane mask only affects the tiny hot core, never the grille.
                for y in range(area.h):
                    for x in range(area.w):
                        color=flame.get_at((x,y))
                        if color.a and color.r:
                            old=image.get_at((x,y))
                            image.set_at((x,y),(max(old.r,color.r),max(old.g,color.g),max(old.b,color.b),255))
                atlas.blit(image,((frame%CELL_COLUMNS)*area.w,(frame//CELL_COLUMNS)*area.h))
            self.lamps.append((atlas,area));self.areas.append(area);self.images.append(atlas)
        baked_art.record(BAKE,self.images,[list(area) for area in self.areas],list(gateway.get_size()))


    def draw(self,native,left,top,time):
        frame=int((time%PERIOD)/PERIOD*FRAMES)
        for atlas,area in self.lamps:
            x=left+area.x;y=top+area.y
            if x+area.w<=0 or x>=1920 or y+area.h<=0 or y>=1080:continue
            native.blit_additive(atlas,(x,y),
                ((frame%CELL_COLUMNS)*area.w,(frame//CELL_COLUMNS)*area.h,area.w,area.h))
