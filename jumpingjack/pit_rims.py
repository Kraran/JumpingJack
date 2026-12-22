"""Deterministic chipped pit faces, preloaded once and independent of collisions."""
from jumpingjack.image_loading import load_image
from dataclasses import dataclass
from functools import lru_cache
import random
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.campaign import PLAYABLE_LEVELS
from jumpingjack.pit_darkness import pit_regions
from jumpingjack.alpine_ground import load_ground
from jumpingjack.street_ground import load_ground as load_street_ground
from jumpingjack.castle_approach_art import load_ground as load_approach_ground
from jumpingjack.royal_hall_stone import load_ground as load_hall_ground
from jumpingjack.quay_granite import load_ground as load_quay_ground
from jumpingjack.art_deco_ground import load_ground as load_art_deco_ground


@dataclass(frozen=True)
class Rim:
    x: float
    y: float
    direction: int
    material: str
    variant: int


class PitRims:
    WIDTH=64
    HEIGHT=240
    ANCHOR=32
    VARIANTS=4

    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets,build):return cls(assets,build)

    def __init__(self,assets,build):
        source=load_image(str(assets/'sandstone.png')).convert()
        stone=pg.transform.smoothscale(source,(256,256))
        temple=stone.copy();temple.fill((165,151,126),special_flags=pg.BLEND_RGB_MULT)
        egypt=pg.transform.smoothscale(source,(512,512)).subsurface((0,0,128,128))
        egypt=pg.transform.smoothscale(egypt,(192,192))
        marble=pg.Surface((540,150)).convert();marble.fill((194,185,163))
        for row in range(3):
            for column in range(-1,4):
                rect=pg.Rect(column*180+(90 if row%2 else 0),row*50,180,50)
                shade=(row*7+column*3)%13
                pg.draw.rect(marble,(218-shade,211-shade,190-shade),rect.inflate(-2,-2))
                pg.draw.line(marble,(236,229,207),rect.topleft,rect.topright)
        materials=load_image(str(assets/'bavaria-materials-v1.png')).convert()
        w=materials.get_width()/3;h=materials.get_height()/2
        rock=load_ground(assets)
        castle=pg.transform.smoothscale(materials.subsurface((round(w),0,round(w),round(h))),(360,180))
        city=load_image(str(assets/'new-york-materials-v1.png')).convert()
        city_tiles=[pg.transform.smoothscale(city.subsurface((round(i*city.get_width()/3),0,
                    round((i+1)*city.get_width()/3)-round(i*city.get_width()/3),city.get_height())),(360,180)) for i in range(3)]
        city_tiles[1]=load_street_ground(assets)
        city_tiles[2]=load_art_deco_ground(assets)
        quay=load_quay_ground(assets)
        quay_body=quay.subsurface((0,16,quay.get_width(),quay.get_height()-16)).copy()
        sources={'egypt':egypt,'temple':temple,'marble':marble,'rock':rock,'castle':castle,
                 'quay':quay_body,'concrete':city_tiles[1],'city_stone':city_tiles[2],
                 'castle_approach':load_approach_ground(assets),'royal_hall':load_hall_ground(assets)}
        film=load_image(str(assets/'hollywood-materials-v1.png')).convert()
        for i in range(4):
            a=round(i*film.get_width()/4);b=round((i+1)*film.get_width()/4)
            tile=film.subsurface((a,round(film.get_height()*.24),b-a,round(film.get_height()*.76)))
            sources[f'film_{i}']=pg.transform.smoothscale(tile,(540,220))
        self.atlas=pg.Surface((self.WIDTH*self.VARIANTS*2,self.HEIGHT*len(sources)),pg.SRCALPHA).convert_alpha()
        self.areas={}
        for row,(material,texture) in enumerate(sources.items()):
            for variant in range(self.VARIANTS):
                image=self.make_face(texture,material,row*101+variant*37+717)
                for column,direction in enumerate((1,-1)):
                    area=pg.Rect((variant*2+column)*self.WIDTH,row*self.HEIGHT,self.WIDTH,self.HEIGHT)
                    self.atlas.blit(image if direction==1 else pg.transform.flip(image,True,False),area)
                    self.areas[material,variant,direction]=area
        self.images=[self.atlas]
        self.edges={}
        excluded={'temple_ceiling','tower_wall','tower_ceiling','greek_ceiling','bavarian_ceiling','bavarian_wall','city_wall','city_ceiling'}
        for level in PLAYABLE_LEVELS:
            platforms,_=build(level)
            grounds=[p for p in platforms if p.ground and p.kind not in excluded]
            material='quay' if level==13 else 'concrete' if level==14 else 'city_stone' if level>=15 else 'egypt' if level==1 else 'temple' if level==3 else 'marble' if level<=8 else 'rock' if level==9 else 'castle_approach' if level==10 else 'castle'
            edges=[]
            if level==11:material='royal_hall'
            if level>=17:material=f'film_{level-17}'
            for left,right in pit_regions(platforms,level):
                for x,direction in ((left,1),(right,-1)):
                    support=next(p for p in grounds if abs((p.x+p.w if direction==1 else p.x)-x)<.01)
                    y=support.height_at(x) if hasattr(support,'height_at') else support.y
                    variant=(round(x)*17+level*11+direction)%self.VARIANTS
                    if level==9:variant=(len(edges)//2+direction)%self.VARIANTS
                    edges.append(Rim(x,y,direction,material,variant))
            self.edges[level]=tuple(edges)

    @classmethod
    def limestone_face(cls,texture,seed):
        """Short broken shelves between longer, weathered vertical seams."""
        rng=random.Random(seed)
        image=pg.Surface((cls.WIDTH,cls.HEIGHT),pg.SRCALPHA).convert_alpha()
        y=0
        edge=0
        while y<cls.HEIGHT:
            length=rng.randint(16,35)
            drift=rng.uniform(-7,6)
            for _ in range(min(length,cls.HEIGHT-y)):
                edge+=drift/length+rng.uniform(-1,1)
                edge=max(-14,min(10,edge))
                boundary=cls.ANCHOR+round(edge)
                for x in range(max(boundary,cls.ANCHOR)+1):
                    color=texture.get_at(((x+seed*3)%texture.get_width(),y%texture.get_height()))
                    # Keep the lit face soft and gradually darken its bevel.
                    shade=.93+.07*rng.random()
                    if x>=boundary-4:shade*=.94-.08*min(5,x-boundary+4)
                    if x>=boundary:shade*=max(.05,1-y/140)
                    alpha=round(255*min(1,x/15))
                    image.set_at((x,y),(*(round(c*shade) for c in color[:3]),alpha))
                y+=1
            edge+=rng.choice((-1,1))*rng.randint(4,10)
        return image

    @classmethod
    def make_face(cls,texture,material,seed):
        if material=='rock':return cls.limestone_face(texture,seed)
        rng=random.Random(seed)
        image=pg.Surface((cls.WIDTH,cls.HEIGHT),pg.SRCALPHA).convert_alpha()
        # Connected angular breaks rather than a repeating sawtooth. Small
        # chips at the walking lip keep the actual takeoff boundary readable.
        knots=[(0,6),(10,8)]
        while knots[-1][0]<cls.HEIGHT:
            knots.append((knots[-1][0]+rng.randint(12,28),rng.randint(-7,12)))
        segment=0
        for y in range(cls.HEIGHT):
            while knots[segment+1][0]<y:segment+=1
            a,b=knots[segment:segment+2];blend=(y-a[0])/(b[0]-a[0])
            offset=round(a[1]+(b[1]-a[1])*blend)
            boundary=cls.ANCHOR+offset
            for x in range(12,boundary+1):
                texture_y=y if material in ('concrete','castle_approach','royal_hall','city_stone') else y+seed
                color=texture.get_at(((x+seed*3)%texture.get_width(),texture_y%texture.get_height()))
                fade=min(1.,(x-12)/11)
                # Gentle side shading gives the broken stone actual relief.
                shade=1. if x<cls.ANCHOR-3 else .87 if x<boundary-2 else .58
                image.set_at((x,y),(round(color.r*shade),round(color.g*shade),round(color.b*shade),round(255*fade)))
            if boundary<cls.ANCHOR:
                for x in range(boundary,cls.ANCHOR+1):
                    image.set_at((x,y),(19,17,14,round(170+75*y/cls.HEIGHT)))
        for y in (7,38,87,145,196):
            start=cls.ANCHOR-rng.randint(2,7)
            points=[(start-13,y),(start-5,y+3),(start-2,y+11),(start+1,y+15)]
            pg.draw.lines(image,(30,26,20,110),False,points,1)
        return image

    def draw(self,canvas,level,camera):
        for edge in self.edges.get(level,()):
            anchor=self.ANCHOR if edge.direction==1 else self.WIDTH-1-self.ANCHOR
            left=pixel((edge.x-camera)*SCALE)-anchor
            if left+self.WIDTH<=0 or left>=1920:continue
            area=self.areas[edge.material,edge.variant,edge.direction]
            canvas.native.blit(self.atlas,(left,pixel(edge.y*SCALE)),area)
