"""Coastal carpentry assembled on the collision plane at load time."""
from dataclasses import dataclass
import math
import random

import pygame as pg

from jumpingjack.image_loading import load_image
from jumpingjack.rendering import pixel


@dataclass(frozen=True)
class Finish:
    rim:tuple
    metal:tuple
    footing:tuple


FINISHES=(
    Finish((223,180,118),(81,77,69),(148,106,65)),
    Finish((225,204,167),(96,87,68),(195,151,108)),
    Finish((210,218,180),(66,90,81),(168,156,132)),
)


class MalibuWalkways:
    def __init__(self,path):
        atlas=load_image(path).convert()
        width,height=atlas.get_size()
        self.wood=[atlas.subsurface((0,height*row//3+8,width,height//3-16))
                   for row in range(len(FINISHES))]

    @staticmethod
    def timber(texture,rng,width,height,tint):
        """Sample independent grain for each timber, following its long axis."""
        span=min(texture.get_width(),max(48,width*3))
        depth=min(texture.get_height(),max(24,height*3))
        source=texture.subsurface((rng.randrange(texture.get_width()-span+1),
                                  rng.randrange(texture.get_height()-depth+1),span,depth))
        image=pg.transform.smoothscale(source,(width,height))
        image.fill(tint,special_flags=pg.BLEND_RGB_MULT)
        return image

    def build(self,width,height,piles,style,seed,*,raised=True):
        rng=random.Random(seed)
        texture=self.wood[style]
        finish=FINISHES[style]
        image=pg.Surface((width,height),pg.SRCALPHA).convert_alpha()
        depth=48 if raised else 45
        top=depth-6
        foot=height-12

        def brace(a,b):
            dx,dy=b[0]-a[0],b[1]-a[1]
            length=math.hypot(dx,dy)
            plank=self.timber(texture,rng,pixel(length)+8,13,(139,137,123))
            beam=pg.transform.rotate(plank.convert_alpha(),-math.degrees(math.atan2(dy,dx)))
            image.blit(beam,beam.get_rect(center=((a[0]+b[0])//2,(a[1]+b[1])//2)))

        for index,(left,right) in enumerate(zip(piles,piles[1:])):
            a,b=(left,right) if (index+seed)%2 else (right,left)
            brace((a,top),(b,foot-22))
            if style==0 and right-left>=100:
                brace((b,top),(a,foot-22))
        for edge,pile in ((12,piles[0]),(width-13,piles[-1])):
            if abs(edge-pile)>55:
                brace((edge,top),(pile,foot-40))

        for x in piles:
            if raised:
                pg.draw.polygon(image,finish.footing,((x-17,height-1),(x-14,height-8),
                                (x+12,height-10),(x+18,height-1)))
            pole_height=height-top-(4 if raised else 0)
            pole=self.timber(texture,rng,pole_height,21,(182,179,164))
            pole=pg.transform.rotate(pole,90)
            image.blit(pole,(x-10,top))
            pg.draw.line(image,(73,56,40),(x+10,top),(x+10,top+pole_height-1),2)
            for y in (top+14,foot-28):
                pg.draw.rect(image,finish.metal,(x-12,y,25,7),border_radius=2)
                pg.draw.line(image,(171,159,127),(x-10,y),(x+9,y))
                pg.draw.circle(image,(200,190,154),(x+3,y+3),2)

        # A crisp walking lip matches the hitbox. The fascia is chamfered only
        # below it, with overlapping planks and darker end grain.
        fascia=pg.Surface((width,depth),pg.SRCALPHA).convert_alpha()
        for x in range(0,width,245):
            w=min(245,width-x)
            fascia.blit(self.timber(texture,rng,w,depth,(224,216,197)),(x,0))
        mask=pg.Surface(fascia.get_size(),pg.SRCALPHA)
        pg.draw.polygon(mask,'white',((0,0),(width-1,0),(width-1,depth-10),
                        (width-10,depth-1),(10,depth-1),(0,depth-10)))
        fascia.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        image.blit(fascia,(0,0))
        pg.draw.line(image,finish.rim,(0,0),(width-1,0),3)
        pg.draw.line(image,(87,65,46),(1,11),(width-2,11),2)
        pg.draw.line(image,(83,62,47),(10,depth-2),(width-11,depth-2),3)
        for x in range(18,width-9,46):
            seam=x+rng.randint(-6,6)
            pg.draw.line(image,(107,81,56),(seam,4),(seam-2,10))
            pg.draw.circle(image,(102,85,61),(seam+5,7),1)
        for x in piles:
            pg.draw.rect(image,finish.metal,(x-8,16,17,depth-19),border_radius=3)
            for y in (20,depth-7):
                pg.draw.circle(image,(48,55,48),(x+1,y+1),3)
                pg.draw.circle(image,(208,190,150),(x,y),2)
        return image
