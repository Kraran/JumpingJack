"""Authored temple chambers; no room, giant column or vase loops during play."""
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.rendering import ParallaxLayer,SceneryLayer

ROOMS=(('reliefs',1520),('niches',3296),('sanctum',4800))
# The generated room frames include a dark exterior inset before the first
# stone pier. It is not a gap between rooms and must not enter the assembly.
LEFT_FRAME_INSET=16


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
