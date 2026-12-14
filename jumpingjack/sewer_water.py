"""Water reflections and drain outflows, fitted to the sewer paintings."""
import math
import pygame as pg
from jumpingjack.rendering import pixel


# Points use the 836 × 471 reference proofs. Leave still water against
# the granite feet so the displaced strips never move the masonry.
WATERLINES={
    2:((0,350),(200,350),(221,325),(293,325),(311,350),(477,350),
       (505,323),(635,323),(657,350),(759,350),(772,325),(814,325),(836,350)),
    3:((0,398),(100,398),(120,385),(401,385),(421,354),(440,285),
       (465,263),(495,253),(521,274),(533,346),(548,385),(836,385)),
}
OUTFLOWS={
    2:((268,290,18,29),(591,281,34,41),(788,290,18,28)),
    3:((40,354,55,43),),
}
PERIOD=4.
PHASES=96


class SewerWater:
    def __init__(self,painting,stage):
        width,height=painting.get_size()
        sx,sy=width/836,height/471
        edge=[(round(x*sx),round(y*sy)) for x,y in WATERLINES[stage]]
        self.top=min(y for _,y in edge)
        depth=height-self.top
        mask=pg.Surface((width,depth),pg.SRCALPHA).convert_alpha()
        pg.draw.polygon(mask,'white',[(x,y-self.top) for x,y in edge]+[(width,depth),(0,depth)])
        mask=pg.transform.smoothscale(pg.transform.smoothscale(mask,(width//8,depth//8)),mask.get_size())
        self.water=painting.subsurface((0,self.top,width,depth)).convert_alpha()
        self.water.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        self.bands=[]
        for frame in range(PHASES):
            phase=math.tau*frame/PHASES
            bands=[]
            for y in range(0,depth,5):
                near=(y+self.top)/height
                swell=math.sin(2*phase-y*.084)+.48*math.sin(3*phase+y*.037)
                shift=round((1.1+4*max(0.,(near-.55)/.45))*swell)
                end=min(y+5,depth)
                if bands and bands[-1][0]==shift:
                    old_shift,start,_=bands[-1]
                    bands[-1]=(old_shift,start,end)
                else:bands.append((shift,y,end))
            self.bands.append(tuple(bands))
        self.outflows=[]
        self.images=[self.water]
        for x,y,w,h in OUTFLOWS[stage]:
            w,h=round(w*sx),round(h*sy)
            atlas=self.outflow_atlas(w,h)
            self.outflows.append((round(x*sx)-w//2,round(y*sy),w,h,atlas))
            self.images.append(atlas)

    @staticmethod
    def outflow_atlas(width,height):
        atlas=pg.Surface((width*16,height),pg.SRCALPHA).convert_alpha()
        for frame in range(16):
            for strand in range(12):
                age=(frame/16+strand*.381966)%1
                y=round(age*(height-1))
                across=(strand%6+.5)/6-.5
                x=round(width*(.5+across*(.5+age*.48)))
                opacity=round(80*math.sin(math.pi*age))
                length=min(height-1-y,max(2,round(height*.17*(1-age*.5))))
                sway=round(across*length*.33)
                pg.draw.aaline(atlas,(177,207,191,opacity),(frame*width+x,y),
                               (frame*width+x+sway,y+length))
        return atlas

    def draw(self,native,offset,time):
        frame=int((time/PERIOD%1)*PHASES)
        width=self.water.get_width()
        for shift,y,end in self.bands[frame]:
            if not shift:
                continue
            left=max(0,shift-offset)
            right=min(1920,width+shift-offset)
            if right>left:
                source=(left+offset-shift,y,right-left,end-y)
                native.blit(self.water,(left,self.top+y),source)
        for index,(x,y,w,h,atlas) in enumerate(self.outflows):
            frame=pixel(time*(18+index*2)+index*5)%16
            native.blit(atlas,(x-offset,y),(frame*w,0,w,h))
