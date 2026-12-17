"""Prepared three-stage cave panorama, absolute parallax and natural ledges."""
import json
import random
from functools import lru_cache
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.quay_scenery import QuayLayer
from jumpingjack.quay_granite import joined
from jumpingjack.bavaria_art import fitted
from jumpingjack import secret_cave_level as cave
from jumpingjack.pit_darkness import PitDarkness
from jumpingjack.gallery_sunlight import GallerySunlight
from jumpingjack.secret_cave_water import CaveWaterfall,CaveLake


class SecretCaveArt:
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets,gate):return cls(assets,gate)

    def __init__(self,assets,gate):
        directory=assets/'secret-cave-03'
        names=('solar-cavern','underground-lake','buried-sanctuary')
        self.panorama=pg.Surface((6240,1080)).convert()
        for index,name in enumerate(names):
            source=load_image(directory/f'{name}-v1.png').convert()
            # Preserve the wide paintings' aspect ratio; trim the upper margin.
            factor=max(2400/source.get_width(),1080/source.get_height())
            image=pg.transform.smoothscale(source,(round(source.get_width()*factor),round(source.get_height()*factor)))
            crop_y=max(0,image.get_height()-1080)
            # Reveal the lake's waterfall to the left of the opaque passage;
            # keep the joins in place and the rock/water in the same panorama.
            crop_x=360 if index==1 else 0
            image=image.subsurface((crop_x,crop_y,2400-crop_x,1080)).copy()
            if index==1:
                self.waterfall=CaveWaterfall(image,factor,crop_y,crop_x)
                lake=(image,factor,crop_y,crop_x)
            self.panorama.blit(image,(index*1920,0))
        # A solid geological passage hides each join. Never crossfade through
        # stone, statues or water: that makes the chambers look translucent.
        for index in range(2):
            source=load_image(directory/f'cave-join-{index+1}-v1.png').convert_alpha()
            pier=fitted(source,(640,1280))
            self.panorama.blit(pier,((index+1)*1920-pier.get_width()//2,-100))
        self.lake=CaveLake(lake[0],self.panorama,*lake[1:])
        rock=load_image(directory/'cave-ground-v1.png').convert()
        self.ground=joined(pg.transform.smoothscale(rock,(1536,240)))
        apron=pg.Surface((1440,240),pg.SRCALPHA).convert_alpha()
        apron.blit(pg.transform.smoothscale(rock,(1440,90)),(0,0))
        apron.blit(self.ground,(0,90),(0,32,1440,150))
        fade=pg.Surface(apron.get_size(),pg.SRCALPHA);fade.fill((255,255,255,255))
        for y in range(24):pg.draw.line(fade,(255,255,255,round(255*y/24)),(0,y),(1439,y))
        apron.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        objects=[(apron,x,840) for x in range(-1440,12960,1440)]
        self.images=[self.panorama,self.ground,apron]
        self.images+=self.waterfall.images
        self.images+=self.lake.images
        self.sunlight=GallerySunlight(((self.panorama,0,0),),(((205,330,28,700),),),lean=180,
                                       bake='sunlight-secret-cave')
        self.images+=self.sunlight.images
        self.sanctuary_sunlight=GallerySunlight(((self.panorama,0,0),),
            (((5468,5525,-45,850),),),lean=-310,bake='sunlight-cave-sanctuary')
        self.images+=self.sanctuary_sunlight.images
        for name,x,width,height in (('calcite-outcrop',1300,1250,440),
                                    ('lake-rock-arch',5300,1700,530),
                                    ('horus-remains',9400,1350,470)):
            image=fitted(load_image(directory/f'{name}-v1.png').convert_alpha(),(width,height))
            objects.append((image,x,900-image.get_height()));self.images.append(image)
        self.near=QuayLayer(objects,.48)
        # Shade behind the banks, following the rock cutouts instead of a
        # rectangular darkness strip inside each opening.
        self.depth=PitDarkness.load().images[2];self.images.append(self.depth)
        self.exit=fitted(gate,(540,500));self.images.append(self.exit)
        self.floors={}
        for index,(a,b) in enumerate(cave.FLOORS):
            width=pixel((b-a)*SCALE)
            image=pg.Surface((width,240),pg.SRCALPHA).convert_alpha()
            for x in range(0,width,1440):
                image.blit(self.ground,(x,0),(0,0,min(1440,width-x),240))
            rng=random.Random(30100+index)
            profiles=[]
            for side in range(2):
                # The walking lip meets the collision edge exactly. Below it,
                # each face recedes in uneven geological ledges and fractures.
                depths=(0,8,26,50,78,110,148,195,239)
                offsets=(0,3,rng.randint(8,20),rng.randint(4,13),rng.randint(20,35),
                         rng.randint(12,25),rng.randint(35,60),rng.randint(20,40),rng.randint(35,68))
                if index==0 and side==0 or index==len(cave.FLOORS)-1 and side==1:
                    offsets=(0,)*len(depths)
                profiles.append([(offset if side==0 else width-1-offset,y)
                                 for y,offset in zip(depths,offsets)])
            left,right=profiles
            shading=pg.Surface(image.get_size(),pg.SRCALPHA)
            for side,points in enumerate(profiles):
                inward=12 if side==0 else -12
                pg.draw.polygon(shading,(47,35,22,35),points+[(x+inward,y) for x,y in reversed(points)])
                pg.draw.lines(shading,(69,49,29,45),False,points,1)
                # Short fractures turn into the bank rather than a long seam.
                for x,y in points[2:-1:2]:
                    pg.draw.lines(shading,(67,48,29,55),False,
                                  [(x,y),(x+inward,y-5),(x+inward*2,y+2)],1)
            image.blit(shading,(0,0))
            mask=pg.Surface(image.get_size(),pg.SRCALPHA)
            pg.draw.polygon(mask,(255,255,255,255),left+list(reversed(right)))
            image.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
            self.floors[a]=image;self.images.append(image)
        self.ledges={};self.ledge_offsets={};self.ledge_keys={}
        styles=('dry','wet','buried')
        cornices=json.loads((directory/'cornices.json').read_text(encoding='utf-8'))
        for style in styles:
            for width in sorted({p[2] for p in cave.LEDGES}):
                data=cornices[style][str(width)];key=(style,width)
                image=load_image(directory/data['image']).convert_alpha()
                self.ledges[key]=image;self.ledge_offsets[key]=data['anchor_x'];self.images.append(image)
        for x,_y,width in cave.LEDGES:
            style=next(style for style,(_name,a,b) in zip(styles,cave.SECTIONS) if a<=x<b)
            self.ledge_keys[x]=(style,width)

    def background(self,native,camera,time=0.):
        offset=pixel(camera*SCALE*.24)
        native.blit(self.panorama,(0,0),(offset,0,1920,1080))
        self.lake.draw(native,offset,time)
        self.waterfall.draw(native,offset,time)
        self.sunlight.draw(native,offset,time)
        self.sanctuary_sunlight.draw(native,offset,time)
        self.near.draw(native,camera)
        native.blit(self.depth,(0,pixel(cave.GROUND*SCALE)))
        x=pixel((cave.EXIT_X-camera)*SCALE)-self.exit.get_width()//2
        if x<1920 and x+self.exit.get_width()>0:native.blit(self.exit,(x,930-self.exit.get_height()))

    def platform(self,native,platform,camera):
        if platform.kind=='temple_ceiling':return
        left=pixel((platform.x-camera)*SCALE)
        top=pixel(platform.y*SCALE)
        if not platform.ground:
            key=self.ledge_keys[int(platform.x)];image=self.ledges[key]
            left-=self.ledge_offsets[key]
        else:image=self.floors[int(platform.x)]
        # One image and one camera offset keep the slab and rock inseparable.
        if left+image.get_width()<=0 or left>=1920:return
        native.blit(image,(left,top))
