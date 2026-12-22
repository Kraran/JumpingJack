"""Ordinary galvanized bins for Hollywood, using existing breakable physics."""
from jumpingjack.image_loading import load_image
from functools import lru_cache
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.vase import Vase,BREAK_FRAMES,BREAK_TIME
from jumpingjack.royal_barrel import CELL,ANCHOR

LEVELS=range(17,21)
# Native pixels from the collision line to the middle of the visible coping.
CONTACT_DEPTH=9


class HollywoodBin(Vase):
    kind='hollywood_bin'


class HollywoodBinSprites:
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        original=load_image(str(assets/'hollywood-metal-bin-intact-v1.png')).convert_alpha()
        self.atlas=load_image(str(assets/'hollywood-metal-bin-break-v1.png')).convert_alpha()
        w,h=original.get_size()
        self.intact=pg.transform.smoothscale(original,(w,h+CONTACT_DEPTH))
        # Keep the lid at jump height. Ease out the extra height as the bin splits.
        for i in range(6):
            frame=self.atlas.subsurface((i*CELL[0],0,*CELL))
            depth=round(CONTACT_DEPTH*(1-i/6))
            top=frame.get_bounding_rect().top
            body=frame.subsurface((0,top,CELL[0],ANCHOR[1]-top))
            extended=pg.transform.smoothscale(body,(CELL[0],body.get_height()+depth))
            frame.fill((0,0,0,0))
            frame.blit(extended,(0,top-depth))
        self.shadow=pg.Surface((76,12),pg.SRCALPHA)
        for i in range(10):
            pg.draw.ellipse(self.shadow,(29,15,8,14+17*i),(i*2,i//3,76-4*i,12-2*(i//3)))
        self.images=[self.intact,self.atlas,self.shadow]

    def draw(self,canvas,obstacle,camera,alpha=1):
        x=pixel((obstacle.center-camera)*SCALE)
        y=pixel(obstacle.floor*SCALE)+CONTACT_DEPTH
        age=obstacle.previous_age+(obstacle.age-obstacle.previous_age)*alpha
        canvas.native.blit_faded(self.shadow,(x-38,y-8),self.shadow.get_rect(),255-155*min(1,age/.25))
        if not obstacle.broken:
            canvas.native.blit(self.intact,(x-self.intact.get_width()//2,y-self.intact.get_height()))
        else:
            i=min(BREAK_FRAMES-1,round(age/BREAK_TIME*(BREAK_FRAMES-1)))
            canvas.native.blit(self.atlas,(x-ANCHOR[0],y-ANCHOR[1]),(i%8*CELL[0],i//8*CELL[1],*CELL))
