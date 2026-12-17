"""Authored Manhattan blocks on a continuous, shared sidewalk apron.

Architecture, supporting paving and joins are prepared before GPU preloading.
Only resident crops and blits are used during scrolling.
"""
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.quay_granite import joined
from jumpingjack.quay_scenery import QuayLayer
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.street_lights import LampLights,FIXTURES,facade_fixtures


def street_apron(paving,ground,ratio):
    top=835 if ratio==.24 else 864
    height=930-top
    surface=joined(pg.transform.smoothscale(paving,(1536,height))).convert_alpha()
    image=pg.Surface((1440,1080-top),pg.SRCALPHA).convert_alpha()
    image.blit(surface,(0,0))
    # No extra coping across the scenery planes: the actual foreground curb
    # remains the only bright playable edge. The quiet concrete continues down.
    image.blit(ground,(0,height),(0,32,1440,150))
    if ratio==.24:image.fill((231,235,239),special_flags=pg.BLEND_RGB_MULT)
    mask=pg.Surface(image.get_size(),pg.SRCALPHA);mask.fill((255,255,255,255))
    for y in range(20):pg.draw.line(mask,(255,255,255,round(255*y/20)),(0,y),(1439,y))
    image.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    return image,top


class StreetScenery:
    def __init__(self,assets,ground,rail,train,facades,fit,gateway,threshold):
        directory=assets/'new-york-street-14'
        paving=load_image(directory/'street-paving-v1.png').convert()
        self.images=[];self.landmarks=[];self.foundations={};self.supports={};self.lights=[]
        layers=[]
        for ratio,extent in ((.24,8640),(.48,12960)):
            tile,top=street_apron(paving,ground,ratio)
            self.images.append(tile)
            footing=tuple((tile,x,top) for x in range(-1440,extent,1440))
            self.foundations[ratio]=footing;objects=list(footing)
            if ratio==.24:
                # The original 980px span overlaps its neighbour by 20px,
                # including the leftmost clipped joint. Only one train exists.
                self.rail_base=875;self.rail_top=self.rail_base-rail.get_height()
                self.rail_spans=tuple((rail,x,self.rail_top) for x in range(-960,8640,960))
                objects.extend(self.rail_spans)
                self.train=(train,1300,self.rail_top-train.get_height()+4)
                objects.append(self.train)
                self.images.extend((rail,train))
            else:
                layouts=(('shops',80,2400,850,None),
                         ('limestone-corner',2050,780,730,facades[1]),
                         ('maintenance',3550,2400,690,None),
                         ('courtyards',6450,2700,850,None),
                         ('last-brick',9690,600,780,facades[0]),
                         ('gateway-annex',10450,950,640,facades[2]))
                self.smoke_emitters=[]
                for name,x,width,height,source in layouts:
                    if source is None:source=load_image(directory/f'{name}-v2.png').convert_alpha()
                    bounds=source.get_bounding_rect(min_alpha=32)
                    image=fit(source,(width,height));y=900-image.get_height()
                    # The supporting apron is fully opaque beneath the entire
                    # lower contour, not only the middle of a flat sprite box.
                    self.supports[name]=(image,x,y)
                    objects.append((image,x,y));self.images.append(image)
                    self.landmarks.append((name,x,y,image.get_width(),image.get_height(),ratio))
                    fixtures=facade_fixtures(name,source)
                    if fixtures:
                        lights=LampLights(source,image,fixtures,phase=len(self.lights)*1.71,
                                           bake=f'new-york-lamps-{name}')
                        self.lights.append((name,lights,x,y));self.images+=lights.images
                    if name=='maintenance':
                        # Rim centre in the untrimmed 1774x887 production sprite.
                        sx=image.get_width()/bounds.w;sy=image.get_height()/bounds.h
                        self.smoke_emitters.append((x+pixel((1084-bounds.x)*sx),y+pixel((87-bounds.y)*sy)))
                    elif name=='gateway-annex':
                        for mouth in (281,478,675):
                            self.smoke_emitters.append((x+pixel(mouth*image.get_width()/960),
                                                        y+pixel(8*image.get_height()/647)))
            layers.append(QuayLayer(objects,ratio))
        self.layers=tuple(layers)
        # A shallow foreground forecourt follows the doorway at speed 1. Its
        # lower support is hidden by the existing playable sidewalk at y=930.
        self.entrance_margin=300
        width=gateway.get_width()+2*self.entrance_margin
        self.entrance=pg.Surface((width,max(gateway.get_height(),threshold+150)),pg.SRCALPHA).convert_alpha()
        slab=joined(pg.transform.smoothscale(paving,(1536,64))).convert_alpha()
        mask=pg.Surface(slab.get_size(),pg.SRCALPHA);mask.fill((255,255,255,255))
        for y in range(16):pg.draw.line(mask,(255,255,255,round(255*y/16)),(0,y),(1439,y))
        slab.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        for x in range(0,width,1440):
            self.entrance.blit(slab,(x,threshold-64))
            self.entrance.blit(ground,(x,threshold),(0,32,1440,150))
        # Feather only the additional paving, never the existing gate itself.
        fade=pg.Surface(self.entrance.get_size(),pg.SRCALPHA);fade.fill((255,255,255,255))
        for x in range(self.entrance_margin):
            alpha=round(255*x/self.entrance_margin)
            pg.draw.line(fade,(255,255,255,alpha),(x,0),(x,fade.get_height()-1))
            pg.draw.line(fade,(255,255,255,alpha),(width-1-x,0),(width-1-x,fade.get_height()-1))
        self.entrance.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        self.entrance.blit(gateway,(self.entrance_margin,0))
        self.images.append(self.entrance)
        gate_source=load_image(assets/'new-york-gateway-v1.png').convert_alpha()
        self.gateway_lights=LampLights(gate_source,gateway,FIXTURES['gateway'],phase=2.3,
                                       bake='new-york-lamps-gateway')
        self.images+=self.gateway_lights.images

    def draw_lights(self,native,camera,time,left=0,right=1920):
        offset=pixel(camera*SCALE*.48)
        for _name,lights,x,y in self.lights:lights.draw(native,x-offset,y,time,left,right)

    def draw_entrance(self,native,camera,portal_x,gateway,threshold,time=0):
        left=pixel((portal_x-camera)*SCALE)-gateway.get_width()//2-self.entrance_margin
        width,height=self.entrance.get_size();begin=max(0,-left);end=min(width,1920-left)
        if end>begin:native.blit(self.entrance,(left+begin,930-threshold),(begin,0,end-begin,height))
        self.gateway_lights.draw(native,left+self.entrance_margin,930-threshold,time)
