"""Authored Art Deco bays with real openings for the independent city plane."""
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.royal_hall_scenery import open_glass
from jumpingjack.royal_hall_stone import seamless
from jumpingjack.art_deco_lights import LobbyLights
from jumpingjack.lobby_clock import LobbyClock


class ArtDecoHall:
    WALL_RATIO=.08
    VIEW_RATIO=.025
    # Pixel coordinates in east-v1.png (1672 x 941). Only the deliberately
    # magenta glazing is keyed; bronze frames, reflections and stone stay put.
    GLASS=((510,95,265,670),(975,95,275,670))
    PANELS=(('west-v1',0,948),('east-v1',1800,958))

    def __init__(self,assets,ground):
        self.far=pg.Surface((3720,1080),pg.SRCALPHA).convert_alpha()
        self.landmarks=(('vestibule',320),('elevators',1180),
                        ('clock',2050),('city-windows',2920),('service',3510))
        cornice=None;paving=None
        for name,x,walk_y in self.PANELS:
            source=load_image(assets/f'new-york-hall-15/{name}.png').convert_alpha()
            if name=='east-v1':source=open_glass(source,self.GLASS)
            source=pg.transform.smoothscale(source,(1920,1080))
            panel=pg.Surface((1920,1080),pg.SRCALPHA).convert_alpha()
            panel.blit(source,(0,930-walk_y))
            if cornice is None:
                # Preserve a common architectural datum across both rooms.
                cornice=panel.subsurface((0,0,1920,82)).copy()
                paving=source.subsurface((0,919,1920,25)).copy()
            else:panel.blit(cornice,(0,0))
            self.far.blit(panel,(x,0))
        # A single shallow pavement crosses the join. Its feathered rear edge
        # leaves all low plinths intact; no separate foreground architecture.
        tile=seamless(paving,(1440,38))
        fade=pg.Surface(tile.get_size(),pg.SRCALPHA);fade.fill((255,255,255,255))
        for y in range(12):pg.draw.line(fade,(255,255,255,round(255*y/11)),(0,y),(1439,y))
        tile.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        tiles=(tile,pg.transform.flip(tile,True,False))
        face=ground.subsurface((0,16,1440,150)).copy()
        face.fill((80,76,71),special_flags=pg.BLEND_RGB_MULT)
        for x in range(0,self.far.get_width(),1440):
            self.far.blit(tiles[(x//1440)%2],(x,892))
            self.far.blit(face,(x,930))
        openings=pg.mask.from_surface(self.far,254);openings.invert()
        # Back the antialiased boundary too. The opaque wall is drawn last,
        # so this two-pixel overlap never changes a frame or a mullion.
        self.panes=tuple(r.inflate(4,4) for r in openings.get_bounding_rects() if r.w*r.h>150)
        self.lights=LobbyLights(self.far)
        self.clock=LobbyClock(self.far)
        self.images=[self.far,ground,*self.lights.images,*self.clock.images]
