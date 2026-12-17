"""Preloaded scintillation confined to painted lamp glass, never window panes."""
import math
import pygame as pg
from jumpingjack import baked_art

FRAMES=96
COLUMNS=8
PERIOD=4.8
# Bulb/glass ellipses in the production illustrations, before fitting/cropping.
# No whole window or shopfront is included in these very small masks.
FIXTURES={
    'shops':((215,760,9,7),(343,733,7,5),(557,759,9,6),(697,741,7,5),
             (841,760,9,6),(1126,763,9,7),(1227,748,7,5),(1355,763,9,7)),
    'maintenance':((447,496,18,6),(696,496,17,6),(1149,496,20,6)),
    'courtyards':((315,673,8,7),(455,657,17,8),(685,656,8,7),
                  (795,654,12,8),(1612,651,17,9)),
    'gateway':((120,925,23,43),(770,925,23,43),(444,1001,22,44),
               (444,1139,13,22),(300,1142,5,29),(343,1195,4,17),
               (588,1142,5,29),(546,1195,4,17)),
}


class LampLights:
    def __init__(self,source,fitted,fixtures,phase=0,bake=None):
        """bake: name of the saved atlases in assets/baked/, or None to always compute them."""
        inputs=[list(source.get_size()),list(fitted.get_size()),[list(f) for f in fixtures],phase]
        baked=baked_art.load(bake,inputs) if bake else None
        if baked is not None and len(baked[0])==len(baked[1])==len(fixtures):
            self.images=list(baked[0]);self.areas=[pg.Rect(area) for area in baked[1]]
            self.lamps=list(zip(self.images,self.areas))
            return
        self.compute(source,fitted,fixtures,phase)
        if bake:baked_art.record(bake,self.images,[list(area) for area in self.areas],inputs)

    def compute(self,source,fitted,fixtures,phase):
        bounds=source.get_bounding_rect(min_alpha=32)
        sx=fitted.get_width()/bounds.w;sy=fitted.get_height()/bounds.h
        self.images=[];self.lamps=[];self.areas=[]
        for index,(cx,cy,rx,ry) in enumerate(fixtures):
            cx=(cx-bounds.x)*sx;cy=(cy-bounds.y)*sy
            rx=max(2,rx*sx);ry=max(2,ry*sy)
            area=pg.Rect(math.floor(cx-rx),math.floor(cy-ry),math.ceil(rx*2)+2,math.ceil(ry*2)+2)
            area=area.clip(fitted.get_rect())
            if not area.w or not area.h:raise ValueError('Lamp outside its illustration')
            pixels=[]
            for y in range(area.h):
                for x in range(area.w):
                    distance=((area.x+x-cx)/rx)**2+((area.y+y-cy)/ry)**2
                    color=fitted.get_at((area.x+x,area.y+y))
                    # Preserve dark cages, mounts and adjacent masonry. Only
                    # the warm bright glass inside the hand-placed ellipse moves.
                    if distance>=1 or color.a<180 or color.r<175 or color.g<115 or color.b>color.r*.93:continue
                    opacity=round(255*min(1,(1-distance)*5))
                    pixels.append((x,y,color,opacity))
            if not pixels:raise ValueError(f'No luminous glass in lamp {index}: {tuple(area)}')
            atlas=pg.Surface((area.w*COLUMNS,area.h*(FRAMES//COLUMNS)),pg.SRCALPHA).convert_alpha()
            for frame in range(FRAMES):
                angle=frame/FRAMES*math.tau+phase+index*1.173
                pulse=.5+.3*math.sin(angle)+.14*math.sin(angle*3+.4)+.06*math.sin(angle*7+.9)
                brightness=.82+.28*pulse
                ox=(frame%COLUMNS)*area.w;oy=(frame//COLUMNS)*area.h
                for x,y,color,opacity in pixels:
                    atlas.set_at((ox+x,oy+y),(min(255,round(color.r*brightness+8*pulse)),
                        min(255,round(color.g*brightness+5*pulse)),
                        min(255,round(color.b*brightness+2*pulse)),opacity))
            self.images.append(atlas);self.lamps.append((atlas,area));self.areas.append(area)

    def draw(self,native,left,top,time,clip_left=0,clip_right=1920):
        frame=math.floor((time%PERIOD)/PERIOD*FRAMES+1e-8)%FRAMES
        for atlas,area in self.lamps:
            dest=area.move(left,top)
            visible=dest.clip(pg.Rect(clip_left,0,clip_right-clip_left,1080))
            if not visible.w or not visible.h:continue
            native.blit(atlas,visible.topleft,((frame%COLUMNS)*area.w+visible.x-dest.x,
                (frame//COLUMNS)*area.h+visible.y-dest.y,visible.w,visible.h))


def facade_fixtures(name,source):
    if name in FIXTURES:return FIXTURES[name]
    w,h=source.get_size()
    if name=='limestone-corner':return tuple((w*x,h*.75,w*.014,h*.016) for x in (.067,.363,.647,.933))
    if name=='last-brick':return ((w*.602,h*.806,w*.03,h*.013),)
    return ()
