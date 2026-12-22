"""Authored loading yards rooted in a shared, feathered granite apron."""
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.quay_granite import load_ground,apron
from jumpingjack.quay_lights import QuayLights

PLINTH_TRIM={'original-warehouse':.14,'sawtooth-warehouse':.12,
             'metal-transit-shed':.10,'dock-cargo':.17,'cargo-gantry':.115,'water-tower':.08}


class QuayLayer:
    def __init__(self,objects,ratio):
        self.objects=tuple(objects);self.ratio=ratio
        self.images=tuple(dict.fromkeys(image for image,_,_ in objects))

    def offset(self,camera):return pixel(camera*SCALE*self.ratio)

    def draw(self,native,camera,left=0,right=1920):
        offset=self.offset(camera)
        for image,x,y in self.objects:
            screen=x-offset
            begin=max(0,left-screen);end=min(image.get_width(),right-screen)
            if end>begin:native.blit(image,(screen+begin,y),(begin,0,end-begin,image.get_height()))


class QuayScenery:
    def __init__(self,assets,props,fit):
        ground=load_ground(assets)
        paving=load_image(assets/'new-york-quays-13/granite-paving-v1.png').convert()
        self.images=[];self.landmarks=[];self.foundations={};layers=[]
        self.lights=QuayLights()
        for ratio,base,extent,layout in (
            (.24,875,7680,(('original-warehouse',350,1100,680,props[0]),
                          ('sawtooth-warehouse',2100,1360,570,None),
                          ('metal-transit-shed',4150,1300,520,None))),
            (.48,890,12288,(('dock-cargo',1300,620,230,None),
                           ('cargo-gantry',5600,1100,780,None),
                           ('water-tower',8600,700,700,props[5])))):
            floor,top=apron(paving,ground,ratio)
            tiles=(floor,pg.transform.flip(floor,True,False));self.images.extend(tiles)
            foundation=tuple((tiles[(x//1440)%2],x,top) for x in range(0,extent,1440))
            objects=list(foundation)
            for name,x,width,height,source in layout:
                if source is None:
                    source=load_image(assets/f'new-york-quays-13/{name}-v1.png').convert_alpha()
                    if source.get_at((0,0)).a>8:raise ValueError(f'{name}: transparent scenery required')
                image=fit(source,(width,height))
                # Remove only the decorative tall front face. The building's
                # loading sill, steel pads and pallet remain complete.
                keep=round(image.get_height()*(1-PLINTH_TRIM[name]))
                image=image.subsurface((0,0,image.get_width(),keep)).copy()
                y=base-image.get_height()+3
                shadow=pg.Surface((image.get_width(),14),pg.SRCALPHA).convert_alpha()
                for inset,alpha in ((0,8),(3,12),(6,18)):
                    pg.draw.ellipse(shadow,(18,24,28,alpha),(inset,2+inset//3,max(1,image.get_width()-inset*2),10-inset))
                objects.append((shadow,x,base-6));self.images.append(shadow)
                objects.append((image,x,y));self.images.append(image)
                self.landmarks.append((name,x,y,image.get_width(),image.get_height(),ratio))
                self.lights.add(name,image,x,y,ratio)
            self.foundations[ratio]=foundation
            layers.append(QuayLayer(objects,ratio))
        self.layers=tuple(layers)
        self.images.extend(self.lights.images)
