"""Authored marble chambers with continuous foundations on each depth plane."""
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.rendering import ParallaxLayer,SceneryLayer

ROOMS=(('vestibule',0),('offerings',1640),('muses',3400),('helios',5040))
LEFT_INSETS={'helios':7}  # Exterior shadow before the actual stone pier.


class GreekGalleryScenery:
    def __init__(self,assets,gallery,near):
        self.rooms=ROOMS
        entrance=gallery.subsurface((0,0,1920,1080)).copy()
        objects=[(entrance,0,0)];self.images=[entrance]
        for name,x in ROOMS[1:]:
            image=load_image(assets/f'greece-gallery-07/{name}-v1.png').convert()
            image=pg.transform.smoothscale(image,(1920,1080))
            inset=LEFT_INSETS.get(name,0)
            if inset:image=image.subsurface((inset,0,1920-inset,1080)).copy()
            objects.append((image,x,0));self.images.append(image)
        # A near-plane column needs continuous masonry underneath it, also
        # where foreground pits expose the background. Only the material tiles.
        stone=gallery.subsurface((0,1000,gallery.get_width(),80))
        coping=gallery.subsurface((0,980,gallery.get_width(),20))
        plinth=pg.transform.smoothscale(stone,(1536,166))
        plinth.blit(pg.transform.smoothscale(coping,(1536,12)),(0,0))
        tiles=(plinth,pg.transform.flip(plinth,True,False));self.images.extend(tiles)
        self.foundation=tuple((tiles[(x//1536)%2],x,930) for x in range(0,12288,1536))
        # Keep one original entrance column, without the old looping panel.
        column=near.subsurface((2600,0,180,930)).copy();self.images.append(column)
        self.layers=(ParallaxLayer('gallery-far',gallery,2,25,False),
                     SceneryLayer('gallery-rooms',tuple(objects),6),
                     SceneryLayer('gallery-near',(*self.foundation,(column,780,0)),12))
        from jumpingjack.gallery_sunlight import GallerySunlight
        self.sunlight=GallerySunlight(objects,bake='sunlight-greek-gallery')
        self.images+=self.sunlight.images
