"""Authored woodland and continuous natural banks, with a clear river corridor."""
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.rendering import pixel
from jumpingjack.gpu_render import SCALE
from jumpingjack.bavaria_levels import LEVELS
from jumpingjack.alpine_ravine import rooted,root_bed


class ForestLayer:
    def __init__(self,objects,numerator,river):
        self.objects=tuple(objects);self.numerator=numerator;self.ratio=numerator/25
        self.river=river
        self.images=tuple(dict.fromkeys(image for image,_x,_y in objects))

    def offset(self,camera):return pixel(camera*self.ratio)

    def draw(self,native,camera):
        offset=self.offset(camera)
        # Only the support below the actual bridge walk line is clipped. The
        # banks above it still carry roots on their own parallax plane. Camera
        # clipping uses the real bridge coordinates, not a moving scenery gap.
        left=max(0,min(1920,pixel(self.river[0]-camera)))
        right=max(0,min(1920,pixel(self.river[1]-camera)))
        regions=(pg.Rect(0,0,1920,930),pg.Rect(0,930,left,150),
                 pg.Rect(right,930,1920-right,150))
        for image,x,y in self.objects:
            bounds=pg.Rect(x-offset,y,*image.get_size())
            for region in regions:
                visible=bounds.clip(region)
                if visible.w and visible.h:
                    native.blit(image,visible.topleft,
                        (visible.x-bounds.x,visible.y-y,visible.w,visible.h))


class AlpineForest:
    def __init__(self,assets,outdoor,fit):
        source=load_image(assets/'bavaria-forest-09/natural-bank-v1.png').convert_alpha()
        # Keep a little transparent sky around the irregular grass contour,
        # rather than stretching the generator's large transparent top margin.
        start=max(0,source.get_bounding_rect(min_alpha=32).top-36)
        source=source.subsurface((0,start,source.get_width(),source.get_height()-start))
        width=1440;factor=width/source.get_width()
        bank=pg.transform.smoothscale(source,(width,round(source.get_height()*factor)))
        self.images=[];self.landmarks=[];self.terrain={};self.layers=[]
        a,b,_y=LEVELS[9].FLOORS[2]
        river=(a*SCALE,b*SCALE)
        layouts=(
            (6,848,908,7200,(('deep-grove',-180,2600,880,None),
                            ('retained-firs',3200,1400,500,outdoor[2]))),
            (12,865,925,11520,(('old-oak',-350,1850,1120,None),
                              ('clearing-beech',2850,1600,930,None),
                              ('alpine-outcrop',7350,2600,800,None),
                              ('retained-oak',7400,700,700,outdoor[1]))))
        for numerator,top,base,extent,layout in layouts:
            ground=pg.Surface((width,1080-top),pg.SRCALPHA).convert_alpha()
            ground.blit(bank,(0,0))
            face=bank.subsurface((0,bank.get_height()-70,width,70)).copy()
            for y in range(bank.get_height(),ground.get_height(),70):ground.blit(face,(0,y))
            # Filtering may round opaque interiors down to alpha 254. Preserve
            # the original fine contour, while restoring genuinely solid soil.
            solid=pg.mask.from_surface(ground,128).to_surface(
                setcolor=(0,0,0,255),unsetcolor=(0,0,0,0))
            ground.blit(solid,(0,0),special_flags=pg.BLEND_RGBA_MAX)
            if numerator==6:ground.fill((220,230,224),special_flags=pg.BLEND_RGB_MULT)
            tiles=(ground,pg.transform.flip(ground,True,False))
            terrain=tuple((tiles[(x//width)%2],x,top) for x in range(0,extent,width))
            self.terrain[numerator]=terrain;self.images.extend(tiles)
            objects=list(terrain)
            for name,x,max_width,max_height,source in layout:
                if source is None:
                    source=load_image(assets/f'bavaria-forest-09/{name}-v1.png').convert_alpha()
                    if source.get_at((0,0)).a>8:raise ValueError(f'{name}: transparent scenery required')
                image=fit(source,(max_width,max_height))
                baseline=image.get_bounding_rect(min_alpha=96).bottom
                y=base-baseline
                if name in ('old-oak','clearing-beech'):
                    image=root_bed(image,tiles,x,930-y)
                else:
                    image=rooted(image,ground)
                objects.append((image,x,y));self.images.append(image)
                self.landmarks.append((name,x,y,image.get_width(),image.get_height(),numerator))
            self.layers.append(ForestLayer(objects,numerator,river))
