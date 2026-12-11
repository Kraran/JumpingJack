"""Manhattan parallax clipped to the lobby's individual glass panes."""
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel


class HallWindowView:
    VIEW_RATIO=.025
    VIEW_X=800
    def __init__(self,panorama,panes):
        self.image=pg.transform.smoothscale(panorama,(2800,1080))
        glaze=pg.Surface(self.image.get_size()).convert();glaze.fill((145,138,163));glaze.set_alpha(100)
        self.image.blit(glaze,(0,0))
        self.panes=tuple(panes)
        self.images=[self.image]

    def draw(self,native,camera,wall_offset,left=0,right=1920):
        viewport=pg.Rect(left,0,max(0,right-left),1080)
        view_x=self.VIEW_X-pixel(camera*SCALE*self.VIEW_RATIO)
        for pane in self.panes:
            visible=pane.move(-wall_offset,0).clip(viewport)
            if visible.w and visible.h:
                source=pg.Rect(visible.x-view_x,visible.y,visible.w,visible.h)
                native.blit(self.image,visible.topleft,source)
