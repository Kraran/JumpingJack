"""Resident Olympus paintings; every structure and its rock share one plane."""
from functools import lru_cache
import json
import random
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.rendering import pixel
from jumpingjack.gpu_render import SCALE
from jumpingjack.quay_scenery import QuayLayer
from jumpingjack.quay_granite import joined
from jumpingjack.bavaria_art import fitted
from jumpingjack import secret_olympus_level as olympus
from jumpingjack.secret_olympus_water import OlympusWater
from jumpingjack.secret_olympus_fire import OlympusBraziers,clean_flame_background


def fractured_banks(image,rock,index,open_left=True,open_right=True):
    """Prepare chipped marble lips and individual limestone fracture faces."""
    width,height=image.get_size();profiles=[]
    shading=pg.Surface(image.get_size(),pg.SRCALPHA)
    for side,opened in enumerate((open_left,open_right)):
        rng=random.Random(80800+index*17+side*7)
        depths=[0,4,12,24,39,58,79,103,132,165,204,248,height-1]
        retreats=(0,0,3,9,5,21,34,25,53,42,71,61,87)
        offsets=[max(0,x+rng.randint(-11,14)) if n>2 else x for n,x in enumerate(retreats)]
        for n in range(3,len(depths)-1):depths[n]+=rng.randint(-5,5)
        if not opened:offsets=[0]*len(depths)
        points=[(x if side==0 else width-1-x,y) for x,y in zip(offsets,depths)]
        profiles.append(points)
        if not opened:continue
        inward=1 if side==0 else -1
        # Exposed limestone returns beneath the broken marble. This narrow
        # textured face blends inward through chipped joints, rather than
        # showing a flat ornamental fascia sliced vertically through space.
        stone=pg.Surface((160,height),pg.SRCALPHA).convert_alpha()
        stone.blit(rock,(-rng.randrange(rock.get_width()-160),0))
        face=pg.Surface(stone.get_size(),pg.SRCALPHA)
        edge=offsets[3:]
        outer=[(x,y) for x,y in zip(edge,depths[3:])]
        inner=[(x+10+round(22*min(1.,y/90))+rng.randint(-6,9),y)
               for x,y in outer]
        pg.draw.polygon(face,(255,255,255),outer+list(reversed(inner)))
        stone.blit(face,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        if side:stone=pg.transform.flip(stone,True,False)
        image.blit(stone,(0 if side==0 else width-160,0))
        # Small facets reveal the broken thickness without a dark cutout band.
        for n in range(1,len(points)-1):
            a,b=points[n],points[n+1];thickness=rng.randint(5,13)
            facet=(a,b,(b[0]+inward*thickness,b[1]-3),
                   (a[0]+inward*(thickness+4),max(0,a[1]-3)))
            pg.draw.polygon(shading,(76,66,54,30 if n%2 else 47),facet)
            if n%2:
                pg.draw.line(shading,(255,239,200,105),
                             (a[0]+inward*2,a[1]),(b[0]+inward*2,b[1]),1)
        # Branching cracks follow a few joints into the stone, never across
        # the walkable top. Their variation is fixed for each bank at load.
        for n in (3,6,9):
            x,y=points[n];reach=rng.randint(13,27)
            crack=[(x,y),(x+inward*reach,y-6),
                   (x+inward*(reach+12),y+3)]
            pg.draw.lines(shading,(91,76,55,80),False,crack,1)
    image.blit(shading,(0,0))
    mask=pg.Surface(image.get_size(),pg.SRCALPHA)
    pg.draw.polygon(mask,(255,255,255),profiles[0]+list(reversed(profiles[1])))
    image.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)


class SecretOlympusArt:
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        directory=assets/'secret-olympus-08'
        self.sky=pg.transform.smoothscale(load_image(directory/'celestial-sky-v1.png').convert(),(3240,1080))
        self.images=[self.sky];objects=[]
        for name,x,width,height in (('cloud-stairways',-80,3100,1000),
                                    ('ambrosia-gardens',3150,3500,1040),
                                    ('immortals-palace',7740,3500,1040)):
            source=load_image(directory/f'{name}-v2.png').convert_alpha()
            if name=='ambrosia-gardens':
                source=clean_flame_background(source,
                    load_image(directory/'braziers-cleanplate-v1.png').convert_alpha())
            image=fitted(source,(width,height))
            # Keep the entire rock foot. It may disappear behind the gameplay
            # terrace, but never scroll independently of its architecture.
            objects.append((image,x,1065-image.get_height()));self.images.append(image)
            if name=='ambrosia-gardens':
                self.water=OlympusWater(image,source.get_bounding_rect(min_alpha=32),
                                        (x,1065-image.get_height()))
                self.images+=self.water.images
                self.braziers=OlympusBraziers(assets,image,source.get_bounding_rect(min_alpha=32),
                                             (x,1065-image.get_height()))
                self.images+=self.braziers.images
        self.scenery=QuayLayer(objects,.48)
        source=load_image(directory/'marble-ground-v1.png').convert()
        self.ground=joined(pg.transform.smoothscale(source,(1536,480)))
        rock=pg.transform.smoothscale(self.ground.subsurface((0,235,1440,245)),(1440,300))
        self.floors={};self.ledges={};self.ledge_offsets={}
        for index,(a,b) in enumerate(olympus.FLOORS):
            width=pixel((b-a)*SCALE)
            image=pg.Surface((width,300),pg.SRCALPHA).convert_alpha()
            for x in range(0,width,1440):
                image.blit(self.ground,(x,0),(0,0,min(1440,width-x),300))
            # Only the face below the walking lip recedes: collision geometry
            # and the visible top endpoint remain exactly aligned.
            fractured_banks(image,rock,index,a!=0,b!=olympus.LENGTH+128)
            self.floors[a]=image;self.images.append(image)
        balconies=json.loads((directory/'balconies.json').read_text(encoding='utf-8'))
        for width in sorted({p[2] for p in olympus.LEDGES}):
            data=balconies[str(width)]
            image=load_image(directory/data['image']).convert_alpha()
            self.ledges[width]=image;self.ledge_offsets[width]=data['anchor_x'];self.images.append(image)

    def background(self,native,camera,time=0.):
        offset=pixel(camera*SCALE*.065)
        native.blit(self.sky,(0,0),(offset,0,1920,1080))
        self.scenery.draw(native,camera)
        self.water.draw(native,camera,time)
        self.braziers.draw(native,camera,time)

    def platform(self,native,platform,camera):
        left=pixel((platform.x-camera)*SCALE)
        if platform.ground:image=self.floors[int(platform.x)]
        else:
            image=self.ledges[int(platform.w)]
            left-=self.ledge_offsets[int(platform.w)]
        # Cull the entire decorated silhouette, including its little volutes.
        # Slab and rock share one resident image and this one camera offset.
        if left+image.get_width()<=0 or left>=1920:return
        native.blit(image,(left,pixel(platform.y*SCALE)))
