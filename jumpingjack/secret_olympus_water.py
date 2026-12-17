"""Prepared water-only motion on the garden's own architecture plane."""
import math
import pygame as pg
from jumpingjack import baked_art
from jumpingjack.rendering import pixel
from jumpingjack.gpu_render import SCALE

# Coordinates belong to the unchanged 2172 × 724 source painting. Mapping
# through fitted()'s actual crop prevents drift between water and masonry.
POOL=((472,418),(530,408),(650,402),(790,401),(970,401),(1090,403),
      (1220,409),(1325,419),(1370,431),(1390,449),(1310,457),
      (1160,462),(980,463),(800,459),(650,453),(540,443),(480,433))
FALLS=(
    ((1397,454),(1426,456),(1443,470),(1450,501),(1454,543),
     (1468,574),(1492,583),(1499,592),(1460,606),(1408,607),
     (1385,597),(1398,584),(1413,570),(1410,520),(1408,484)),
    ((1098,365),(1147,365),(1152,390),(1161,400),(1144,408),
     (1093,406),(1087,396),(1100,389)),
    ((1406,610),(1436,611),(1431,635),(1415,647),(1406,641)),
)
# Foreground bowls and living lily pads are not water reflections.
STILL=((560,414,117,43),(1174,413,116,44),(683,415,100,26),
       (1090,418,100,35))


def stream_frame(size,spans,progress):
    """Downstream threads accelerate into a rippling, foaming landing pool."""
    width,height=size;image=pg.Surface(size,pg.SRCALPHA)
    for strand in range(7):
        across=(strand+.6)/8
        for pulse in range(2):
            t=(progress+pulse*.5+strand*.137)%1
            depth=t**1.4
            head=round((.04+.80*depth)*height)
            length=5+round(17*depth)
            for step in range(length):
                y=head-step
                if not 0<=y<height or spans[y] is None:continue
                left,right=spans[y]
                x=round(left+(right-left)*across+1.3*math.sin(y*.06+strand*2))
                alpha=round(96*math.sin(math.pi*t)**.55*math.sin(math.pi*(step+1)/(length+1)))
                pg.draw.line(image,(192,239,247,alpha),(x,y),(x+1,y),1)
    # Expanding ellipses and short-lived spray sit within the painted foam.
    foot=min(height-1,round(height*.89));span=spans[foot]
    if span:
        center=(span[0]+span[1])/2
        for ring in range(3):
            t=(progress+ring/3)%1;radius=3+(span[1]-span[0])*.25*t
            pg.draw.arc(image,(213,249,250,round(90*math.sin(math.pi*t))),
                        (round(center-radius),foot,round(radius*2+1),4+round(5*t)),0,math.pi,1)
        for drop in range(5):
            t=(progress+drop*.2)%1;direction=-1 if drop%2 else 1
            x=round(center+direction*(3+15*t));y=round(foot-25*t*(1-t))
            pg.draw.line(image,(218,248,250,round(110*math.sin(math.pi*t))),
                         (x,y),(x,y+1),1)
    return image


BAKE='olympus-water'


class WaterPatch:
    @classmethod
    def baked(cls,atlas,data):
        """A patch read back from its baked atlas: x, y, w, h, frames, period, columns."""
        patch=cls.__new__(cls)
        patch.x,patch.y,width,height,patch.frames,patch.period,patch.columns=data
        patch.size=(width,height);patch.atlas=atlas;patch.images=[atlas]
        return patch

    def record(self):
        return [self.x,self.y,*self.size,self.frames,self.period,self.columns]

    def __init__(self,painting,bounds,origin,outline,*,fall=False,exclusions=()):
        sx=painting.get_width()/bounds.w;sy=painting.get_height()/bounds.h
        def point(x,y):return round((x-bounds.x)*sx),round((y-bounds.y)*sy)
        points=[point(x,y) for x,y in outline]
        area=pg.Rect(min(x for x,y in points)-2,min(y for x,y in points)-2,
                     max(x for x,y in points)-min(x for x,y in points)+5,
                     max(y for x,y in points)-min(y for x,y in points)+5)
        self.size=area.size;self.x=origin[0]+area.x;self.y=origin[1]+area.y
        mask=pg.Surface(area.size,pg.SRCALPHA).convert_alpha()
        pg.draw.polygon(mask,(255,255,255),[(x-area.x,y-area.y) for x,y in points])
        for x,y,w,h in exclusions:
            a,b=point(x,y),point(x+w,y+h)
            pg.draw.ellipse(mask,(255,255,255,0),(a[0]-area.x,a[1]-area.y,b[0]-a[0],b[1]-a[1]))
        # Feather inward, never out into stone or foliage. White RGB avoids
        # multiplying grey fringes into the painted reflections.
        soft=pg.transform.smoothscale(mask,(max(1,area.w//5),max(1,area.h//5)))
        soft=pg.transform.smoothscale(soft,area.size)
        mask.blit(soft,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        mask.fill((255,255,255),special_flags=pg.BLEND_RGB_MAX)
        if fall:
            for y in range(area.h):
                for x in range(area.w):
                    alpha=mask.get_at((x,y)).a
                    if not alpha:continue
                    r,g,b,_a=painting.get_at((area.x+x,area.y+y))
                    cool=min(1.,max(0.,(b-r+4)/12))*min(1.,max(0.,(g-r+2)/12))
                    if min(r,g,b)>235:cool=1.
                    mask.set_at((x,y),(255,255,255,round(alpha*cool)))
        self.mask=mask
        spans=[]
        if fall:
            for y in range(area.h):
                wet=[x for x in range(area.w) if mask.get_at((x,y)).a>45]
                spans.append((wet[0],wet[-1]) if wet else None)
        base=painting.subsurface(area).copy()
        base.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        self.frames=72 if fall else 24;self.period=1.6 if fall else 6.4
        columns=8 if fall else 4;self.columns=columns
        self.atlas=pg.Surface((area.w*columns,area.h*math.ceil(self.frames/columns)),pg.SRCALPHA).convert_alpha()
        for frame in range(self.frames):
            phase=math.tau*frame/self.frames
            image=pg.Surface(area.size,pg.SRCALPHA).convert_alpha()
            for y in range(area.h):
                depth=y/max(1,area.h-1)
                if fall:
                    # Downstream travelling folds, with a fixed lip and foot.
                    taper=math.sin(math.pi*depth)**.6
                    lift=round(3*taper*math.sin(phase*3-y*.09))
                    shift=round(.7*taper*math.sin(phase*2-y*.065))
                else:
                    lift=round(depth*math.sin(phase+y*.085))
                    shift=round((.9+2.3*depth)*(math.sin(phase-y*.067)+.3*math.sin(phase*2+y*.035)))
                row=max(0,min(area.h-1,y-lift))
                image.blit(base,(shift,y),(0,row,area.w,1))
            if fall:
                # Light streaks travel downstream along individual folds;
                # never pulse the whole waterfall with a single brightness.
                for y in range(area.h):
                    for x in range(area.w):
                        r,g,b,alpha=image.get_at((x,y))
                        if not alpha:continue
                        gain=.94+.12*(.5+.5*math.sin(phase*3-y*.15+x*.13))
                        image.set_at((x,y),(min(255,round(r*gain)),min(255,round(g*gain)),
                                            min(255,round(b*gain)),alpha))
                image.blit(stream_frame(area.size,spans,frame/self.frames),(0,0))
            image.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
            self.atlas.blit(image,(frame%columns*area.w,frame//columns*area.h))
        self.images=[self.atlas]

    def draw(self,native,offset,time):
        width,height=self.size;x=self.x-offset
        if x>=1920 or x+width<=0:return
        phase=(time%self.period)/self.period*self.frames;frame=int(phase)
        native.blit(self.atlas,(x,self.y),
                    (frame%self.columns*width,frame//self.columns*height,width,height))
        opacity=pixel((phase-frame)*255)
        if opacity:
            frame=(frame+1)%self.frames
            native.blit_faded(self.atlas,(x,self.y),
                (frame%self.columns*width,frame//self.columns*height,width,height),opacity)


class OlympusWater:
    def __init__(self,painting,bounds,origin):
        inputs=[list(painting.get_size()),list(bounds),list(origin)]
        baked=baked_art.load(BAKE,inputs)
        if baked is not None and len(baked[0])==len(FALLS)+1:
            patches=[WaterPatch.baked(atlas,data) for atlas,data in zip(*baked)]
            self.waterfalls=tuple(patches[:-1]);self.pool=patches[-1]
        else:
            self.waterfalls=tuple(WaterPatch(painting,bounds,origin,outline,fall=True) for outline in FALLS)
            self.pool=WaterPatch(painting,bounds,origin,POOL,exclusions=STILL)
            patches=(*self.waterfalls,self.pool)
            baked_art.record(BAKE,[patch.atlas for patch in patches],[patch.record() for patch in patches],inputs)
        self.sound_x=self.waterfalls[0].x+self.waterfalls[0].size[0]/2
        self.images=[image for patch in (*self.waterfalls,self.pool) for image in patch.images]

    def draw(self,native,camera,time):
        offset=pixel(camera*SCALE*.48)
        self.pool.draw(native,offset,time)
        for waterfall in self.waterfalls:waterfall.draw(native,offset,time)
