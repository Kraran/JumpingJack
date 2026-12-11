"""Authored level-one landmarks on the original absolute parallax planes."""
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.rendering import pixel,SceneryLayer
from jumpingjack.hollywood_art import supported_sprite


class EgyptScenery:
    """The Sphinx occurs once; ruins, sanctuary and pylon follow in world order."""
    def __init__(self,assets,original):
        far,middle,near=original
        # Retain the original Sphinx pixels and opening scale. The colonnade
        # on the right of the old looping panel belongs to the retired repeat.
        sphinx=middle.image.subsurface((0,0,1550,1080)).copy()
        material=load_image(assets/'sandstone.png').convert()
        material=pg.transform.smoothscale(material,(256,256))
        # Recessed foundations must not read as another playable floor in pits.
        material.fill((150,145,140),special_flags=pg.BLEND_RGB_MULT)
        self.images=[sphinx];self.landmarks=[('sphinx',0,1550)]
        objects=[(sphinx,0,0)]
        layouts=(('ruins',1250,1400,530),('sanctuary',2350,1400,700),('pharaohs',3520,1400,760))
        for name,x,width,height in layouts:
            source=load_image(assets/f'egypt-01/{name}-v1.png').convert_alpha()
            if source.get_at((0,0)).a:raise ValueError(f'{name}: transparent scenery required')
            bounds=source.get_bounding_rect(min_alpha=32)
            if not bounds.w or not bounds.h:raise ValueError(f'{name}: empty scenery')
            ratio=min(width/bounds.w,height/bounds.h)
            image=pg.transform.smoothscale(source.subsurface(bounds),(pixel(bounds.w*ratio),pixel(bounds.h*ratio)))
            image,baseline=supported_sprite(image,material,190)
            objects.append((image,x,950-baseline));self.images.append(image)
            self.landmarks.append((name,x,image.get_width()))
        primary=SceneryLayer('middle',tuple(objects),6)
        # Keep the original close ruins, but remove their regular looping
        # cadence. Only the entrance uses the tall palm/doorway combination.
        objects=[]
        for index,x in ((0,0),(1,2100),(2,4200)):
            image=near.image.subsurface((index*1080,0,1080,1080)).copy()
            objects.append((image,x,0));self.images.append(image)
        self.layers=(far,primary,SceneryLayer('near',tuple(objects),12))

    def draw(self,native,camera):
        for layer in self.layers:layer.draw(native,camera)
