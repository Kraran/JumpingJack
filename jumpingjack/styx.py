"""Styx reflections and spectral fires, in native coordinates of background-1."""
import math
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.portable_data import ASSETS_DIR


# Stay inside the waterline, leaving room for the largest wave displacement.
RIVER=((765,713),(930,714),(1150,726),(1240,719),(1390,719),(1478,708),
       (1375,683),(1280,640),(1258,637),(1263,631),(1480,619),(1857,620),
       (1850,671),(2010,681),(2410,684),(2750,685),(2950,708),(3320,729),
       (3240,767),(3390,786),(3330,831),(3200,845),(3170,839),(3060,863),
       (3025,893),(2975,902),(2890,942),(2700,934),(2490,950),(2320,913),
       (2210,930),(2120,895),(2000,895),(1900,940),(1710,937),(1620,941),
       (1530,899),(1440,890),(1320,862),(1280,894),(1200,899),(1158,882),
       (1065,805),(950,812),(910,756),(815,723))


def wave_bands(height,phase):
    """Combine adjacent scanlines displaced by the same part of a wave."""
    bands=[]
    for y in range(height):
        depth=y/height
        ripple=phase*2-y*(.19-.00019*y)
        dx=round((2+4*depth)*(math.sin(ripple)+.45*math.sin(3*phase+.071*y)))
        dy=round((.85+1.5*depth)*math.sin(2*phase-.073*y+.55*math.sin(ripple)))
        if bands and bands[-1][:2]==(dx,dy):
            continue
        bands.append((dx,dy,y))
    return tuple((dx,y+dy,(0,y,2700,end-y)) for (dx,dy,y),end in
                 zip(bands,[b[2] for b in bands[1:]]+[height]) if dx or dy)


class Styx:
    def __init__(self,painting):
        # Feather only the wet pixels. A single resident patch supplies all
        # wave phases, avoiding dozens of copies of the panoramic painting.
        area=pg.Rect(740,610,2700,350)
        mask=pg.Surface(area.size,pg.SRCALPHA)
        pg.draw.polygon(mask,'white',[(x-area.x,y-area.y) for x,y in RIVER])
        mask=pg.transform.smoothscale(pg.transform.smoothscale(mask,(135,35)),area.size)
        mask.fill('white',special_flags=pg.BLEND_RGB_MAX)
        self.water=painting.subsurface(area).convert_alpha()
        self.water.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        self.waves=[wave_bands(area.h,math.tau*i/240) for i in range(240)]
        near=load_image(ASSETS_DIR/'hades/styx-fire.png').convert()
        far=pg.transform.smoothscale(near,(12*78,10*79))
        self.fires=(SpectralFire(painting,239,692,near),
                    SpectralFire(painting,2495,428,far),
                    SpectralFire(painting,2912,427,far))
        self.images=[self.water,near,far]

    def draw(self,native,offset,time):
        for dx,y,source in self.waves[int(time*60)%240]:
            native.blit(self.water,(740+dx-offset,610+y),source)
        for i,fire in enumerate(self.fires):
            fire.draw(native,offset,time*(1+i*.09)+i*.43)


class SpectralFire:
    def __init__(self,painting,x,y,atlas):
        self.atlas=atlas
        w,h=atlas.get_width()//12,atlas.get_height()//10
        self.pos=(x-w//2,y-h)
        self.size=(w,h)
        # Separate the luminous part of the original brush strokes from
        # the masonry. The unchanged bowl rim anchors the moving flame.
        patch=painting.subsurface((*self.pos,w,h))
        light=pg.Surface(self.size).convert()
        for row in range(h):
            z=1-row/h
            for col in range(w):
                r,g,b,_=patch.get_at((col,row))
                edge=min(1.,row/12,max(0.,(.48-abs(col/w-.5)-.20*z)*7))
                # The columns also catch turquoise light. Keep their neutral
                # highlights in place and preserve the ambient glow below.
                chroma=max(0.,min(g,b)-r-42)
                core=max(0.,min(g,b)-198)
                glow=edge*min(1.,chroma/75+core/45)
                if glow:
                    light.set_at((col,row),(round(max(0,r-52)*glow*min(1.,core/45)),
                                            round(max(0,g-97)*glow),round(max(0,b-97)*glow)))
        patch.blit(light,(0,0),special_flags=pg.BLEND_RGB_SUB)

    def draw(self,native,offset,time):
        x,y=self.pos
        w,h=self.size
        if x+w<=offset or x>=offset+1920:return
        i=int(time*60)%120
        native.blit_additive(self.atlas,(x-offset,y),(i%12*w,i//12*h,w,h))
