"""Unified royal architecture, retained murals and a separate alpine exterior."""
import math
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.rendering import SceneryLayer,pixel
from jumpingjack.royal_hall_lights import HallLights

ROOMS=(('knights',0),('music',1180),('swan',1800),('royal',3100))
PANELS=(('west-v2',0,941),('east-v2',1800,931))
# Source-pixel regions containing intentionally magenta glass only. The matte
# never searches murals, blue decoration or shaded architectural supports.
GLASS={'west-v2':((580,290,90,365),(755,150,220,505)),
       'east-v2':((125,155,175,475),(870,155,175,475))}


def open_glass(source,regions):
    raw=bytearray(pg.image.tobytes(source,'RGBA'));width=source.get_width()
    for left,top,w,h in regions:
        for y in range(top,top+h):
            for x in range(left,left+w):
                i=(y*width+x)*4;r,g,b=raw[i:i+3]
                matte=max(0.,min(1.,(min(r,b)-g-25)/230))
                if not matte:continue
                alpha=1-matte
                if alpha<.04:raw[i:i+4]=bytes((0,0,0,0));continue
                # Remove the key colour from antialiased edge pixels too.
                raw[i:i+4]=bytes((max(0,min(255,round((r-255*matte)/alpha))),
                                  max(0,min(255,round(g/alpha))),
                                  max(0,min(255,round((b-255*matte)/alpha))),round(alpha*255)))
    return pg.image.frombytes(bytes(raw),source.get_size(),'RGBA').convert_alpha()


class RoyalHallScenery:
    WALL_RATIO=.08
    VIEW_RATIO=.025

    def __init__(self,assets,ground):
        self.rooms=ROOMS;self.images=[]
        self.landmarks=(('knight-fresco',180,2),('organ-and-king',1300,2),
                        ('swan-fresco',2240,2),('royal-antechamber',3260,2))
        self.far=pg.Surface((3720,1080),pg.SRCALPHA).convert_alpha()
        cornice=None;floor_source=None
        for name,x,walk_y in PANELS:
            source=load_image(assets/f'bavaria-halls-11/{name}.png').convert_alpha()
            opened=open_glass(source,GLASS[name])
            opened=pg.transform.smoothscale(opened,(1920,1080))
            panel=pg.Surface((1920,1080),pg.SRCALPHA).convert_alpha()
            panel.blit(opened,(0,930-walk_y))
            if cornice is None:
                cornice=panel.subsurface((0,0,1920,88)).copy()
                floor_source=panel.subsurface((0,875,1920,50)).copy()
            else:panel.blit(cornice,(0,0))
            # Common coping and foundation keep room joins and pit views solid.
            for bx in range(0,1920,ground.get_width()):
                panel.blit(ground,(bx,930),(0,0,min(ground.get_width(),1920-bx),150))
            self.far.blit(panel,(x,0))
        # A single pavement material crosses both authored rooms. Feather its
        # rear edge into the painted floor, avoiding a vertical colour seam.
        paving=pg.transform.smoothscale(floor_source,(1536,65))
        fade=pg.Surface(paving.get_size(),pg.SRCALPHA);fade.fill((255,255,255,255))
        for row in range(16):pg.draw.line(fade,(255,255,255,round(255*row/15)),(0,row),(1535,row))
        paving.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        paving_tiles=(paving,pg.transform.flip(paving,True,False))
        for x in range(0,self.far.get_width(),1536):self.far.blit(paving_tiles[(x//1536)%2],(x,865))
        outside=load_image(assets/'bavaria-tower-exterior-v1.png').convert()
        outside=pg.transform.smoothscale(outside,(3000,3000))
        self.exterior=outside.subsurface((0,850,3000,1080)).copy()
        self.images.extend((self.far,self.exterior))
        self.lights=HallLights()
        self.images.extend(self.lights.images)
        # Only quiet floor grain uses the intermediate/near planes. Architecture
        # attached to the wall travels with it; no detached front arches.
        layers=[]
        for n,y,height,strength,extent in ((6,882,48,42,7680),(12,908,36,60,12288)):
            tile=pg.transform.smoothscale(floor_source,(1536,height))
            mask=pg.Surface(tile.get_size(),pg.SRCALPHA)
            for row in range(height):
                alpha=round(strength*math.sin(math.pi*row/(height-1))**2)
                pg.draw.line(mask,(255,255,255,alpha),(0,row),(1535,row))
            tile.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
            tiles=(tile,pg.transform.flip(tile,True,False));self.images.extend(tiles)
            layers.append(SceneryLayer(f'royal-floor-{n}',
                tuple((tiles[(x//1536)%2],x,y) for x in range(0,extent,1536)),n))
        self.layers=tuple(layers)
        openings=pg.mask.from_surface(self.far,1);openings.invert()
        self.panes=tuple(r for r in openings.get_bounding_rects() if r.w*r.h>150)

    def draw(self,native,camera,time=0):
        native.blit(self.exterior,(-pixel(camera*self.VIEW_RATIO),0))
        offset=pixel(camera*self.WALL_RATIO)
        native.blit(self.far,(-offset,0))
        self.lights.draw(native,offset,time)
