"""Manhattan parallax clipped to the lobby's individual glass panes."""
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel


class HallWindowView:
    VIEW_RATIO=.025
    VIEW_X=800
    # Glass interiors in new-york-hall-v1.png (2172 x 724). Keep all painted
    # frames, crossbars, rivets and reflections along the glass perimeter.
    COLUMNS=((1160,1200),(1204,1240),(1254,1292),(1296,1331),(1345,1383),(1387,1431))
    ROWS=((66,129),(133,215),(220,302),(308,389),(394,477),(482,592))

    def __init__(self,panorama,wall_size):
        self.image=pg.transform.smoothscale(panorama,(2800,1080))
        glaze=pg.Surface(self.image.get_size()).convert();glaze.fill((145,138,163));glaze.set_alpha(100)
        self.image.blit(glaze,(0,0))
        sx,sy=wall_size[0]/2172,wall_size[1]/724
        self.panes=tuple(pg.Rect(pixel(a*sx),pixel(c*sy),pixel(b*sx)-pixel(a*sx),pixel(d*sy)-pixel(c*sy))
                         for a,b in self.COLUMNS for c,d in self.ROWS)
        self.images=[self.image]

    def draw(self,native,camera,wall_offset,left=0,right=1920):
        viewport=pg.Rect(left,0,max(0,right-left),1080)
        view_x=self.VIEW_X-pixel(camera*SCALE*self.VIEW_RATIO)
        for pane in self.panes:
            visible=pane.move(-wall_offset,0).clip(viewport)
            if visible.w and visible.h:
                source=pg.Rect(visible.x-view_x,visible.y,visible.w,visible.h)
                native.blit(self.image,visible.topleft,source)
