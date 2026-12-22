"""Authored temple chambers; no room, giant column or vase loops during play."""
import math
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.rendering import ParallaxLayer,SceneryLayer
from jumpingjack.gallery_sunlight import GallerySunlight,PERIOD

ROOMS=(('reliefs',1520),('niches',3296),('sanctum',4800))
# The generated room frames include a dark exterior inset before the first
# stone pier. It is not a gap between rooms and must not enter the assembly.
LEFT_FRAME_INSET=16

# Native wall coordinates after cropping: left, right, sill, reach, horizontal drift.
# The relief wall hides the rest of the far panorama even at the initial camera.
HALL_LIGHT=(((410,474,248,275,-160),(504,591,248,350,-164),(1154,1237,248,300,-145)),)
ROOM_LIGHT=(((243,347,283,265,-158),(1005,1094,283,242,-194),(1148,1235,283,252,31)),
            ((391,497,254,260,-220),(963,1047,254,198,-121),(1453,1504,254,238,-39)),
            ((545,654,278,275,222),(873,984,278,235,144)))


class TempleScenery:
    def __init__(self,assets,far,middle,near):
        self.rooms=(('hypostyle',0),*ROOMS)
        self.images=[];objects=[(middle,0,0)]
        for name,x in ROOMS:
            image=load_image(assets/f'temple-03/{name}-v1.png').convert()
            image=pg.transform.smoothscale(image,(1920,1080))
            image=image.subsurface((LEFT_FRAME_INSET,0,1920-LEFT_FRAME_INSET,1080)).copy()
            self.images.append(image);objects.append((image,x,0))
        # The opaque room walls cover the old far-hall motifs as the player
        # advances. Their piers overlap into the preceding room: no timed
        # scene switch or transparent crossfade through solid architecture.
        self.layers=(ParallaxLayer('temple-far',far,2,25),
                     SceneryLayer('temple-middle',tuple(objects),6),
                     SceneryLayer('temple-near',((near,0,0),),12))
        self.hall_light=TempleLight(((far,0,0),),HALL_LIGHT,tint=(255,209,132),
                                    sway_range=42,bake='sunlight-temple-hall')
        self.room_light=TempleLight(objects[1:],ROOM_LIGHT,tint=(255,218,148),
                                    sway_range=44,bake='sunlight-temple-rooms')

    def draw(self,native,camera,time):
        far,middle,near=self.layers
        far.draw(native,camera)
        if middle.offset(camera)<ROOMS[0][1]:
            self.hall_light.draw(native,far.offset(camera),time,strength=.55)
        middle.draw(native,camera)
        self.room_light.draw(native,middle.offset(camera),time,strength=.57)
        near.draw(native,camera)


class TempleLight(GallerySunlight):
    """Keep the warm highlights inside the slits, never across their stone bars."""
    def __init__(self,rooms,openings,**kwargs):
        super().__init__(rooms,openings,**kwargs)
        self.windows=[]
        for (wall,x,_),group in zip(rooms,openings):
            for left,right,sill,_,_ in group:
                light=pg.Surface((right-left,52),pg.SRCALPHA).convert_alpha()
                for col in range(light.get_width()):
                    for row in range(52):
                        green=wall.get_at((left+col,sill-51+row)).g
                        if green>112:light.set_at((col,row),(255,244,193,min(255,(green-112)*5)))
                self.images.append(light)
                self.windows.append((light,x+left,sill-51))

    def draw(self,native,offset,time,*,strength):
        phase=math.tau*(time%PERIOD)/PERIOD
        for index,(image,x,y) in enumerate(self.windows):
            left=x-offset
            if left>=1920 or left+image.get_width()<=0:continue
            opacity=76+60*math.sin(phase*2+index)
            native.blit_faded(image,(left,y),image.get_rect(),opacity)
        super().draw(native,offset,time,strength=strength)
