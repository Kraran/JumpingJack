"""Rocky castle approach: a distinct walk line and rooted parallax scenery."""
from jumpingjack.image_loading import load_image
from functools import lru_cache
import math
import pygame as pg


@lru_cache(maxsize=1)
def load_ground(assets):
    source=load_image(str(assets/'bavaria-castle-approach-ground-v1.png')).convert()
    source=pg.transform.smoothscale(source,(1536,240))
    tile=source.subsurface((0,0,1440,240)).copy()
    for x in range(96):
        column=source.subsurface((1440+x,0,1,240)).copy()
        column.set_alpha(round(255*(1-x/95)));tile.blit(column,(x,0))
    return tile


class CastleApproach:
    def __init__(self,assets):
        self.ground=load_ground(assets)
        self.lip=self.ground.subsurface((0,0,1440,32)).copy()
        self.backing=pg.transform.smoothscale(self.ground.subsurface((0,32,1440,208)),(720,180))
        source=load_image(str(assets/'bavaria-castle-foundations-v1.png')).convert_alpha()
        self.mounds=[]
        for index in range(3):
            top=round(index*source.get_height()/3);bottom=round((index+1)*source.get_height()/3)
            cell=source.subsurface((0,top,source.get_width(),bottom-top))
            bounds=max(pg.mask.from_surface(cell,64).get_bounding_rects(),key=lambda r:r.w*r.h)
            self.mounds.append(cell.subsurface(bounds).copy())
        self.images=[self.ground,self.lip]

    def bank(self,width,height,origin=0,soft_sides=False):
        image=pg.Surface((width,height),pg.SRCALPHA).convert_alpha()
        for x in range(0,width,720):
            for y in range(0,height,180):image.blit(self.backing,(x,y))
        mask=pg.Surface((width,height),pg.SRCALPHA);mask.fill((255,255,255,255))
        for x in range(width):
            phase=(x+origin)*math.tau/8640
            top=16+8*math.sin(phase*5)+6*math.sin(phase*11)+3*math.sin(phase*23)
            pg.draw.line(mask,(255,255,255,0),(x,0),(x,math.floor(top)))
            for y in range(math.floor(top)+1,math.ceil(top)+16):
                alpha=round(255*(y-top)/16)
                mask.set_at((x,y),(255,255,255,alpha))
            if soft_sides:
                alpha=round(255*min(1.,x/32,(width-1-x)/32))
                pg.draw.line(mask,(255,255,255,alpha),(x,math.ceil(top)+16),(x,height-1))
        image.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        return image

    def rock_footing(self,prop,height):
        """Continue each rock column into the bank, including its raised ends."""
        footing=pg.Surface((prop.get_width(),height),pg.SRCALPHA).convert_alpha()
        bounds=pg.mask.from_surface(prop,180)
        backing=self.backing.convert_alpha()
        shift=footing.get_shifts()[3];rgb=0xffffffff^footing.get_masks()[3]
        alpha_bits=[(a<<shift)-0x100000000 if a<<shift&0x80000000 else a<<shift for a in range(256)]
        with pg.PixelArray(backing) as source,pg.PixelArray(footing) as target:
            for x in range(prop.get_width()):
                bottom=next((y for y in range(prop.get_height()-1,int(prop.get_height()*.65),-1)
                             if bounds.get_at((x,y))),None)
                if bottom is None:continue
                for y in range(max(0,bottom-10),height):
                    alpha=255 if y>=bottom-2 else round(255*(y-bottom+10)/8)
                    target[x,y]=(source[x%720,y%180]&rgb)|alpha_bits[alpha]
        return footing

    def make_plane(self,outdoor,numerator,variant,fit):
        plane=pg.Surface((2880,1080),pg.SRCALPHA).convert_alpha()
        far=numerator==6;base=865 if far else 915;height=460 if far else 710
        bank_y=895 if far else 925
        plane.blit(self.bank(2880,1080-bank_y,variant*2880),(0,bank_y))
        main=variant if far else 3+variant
        other=5 if variant!=1 else 0
        for slot,(index,x,max_width,max_height) in enumerate(((main,150,900,height),(other,1910,500,height*.6))):
            prop=fit(outdoor[index],(max_width,max_height))
            width=prop.get_width()+180;left=x-90;top=base-28
            # A softened continuous footing extends below every prop's full
            # footprint; the irregular outcrop then embeds its old flat plinth.
            plane.blit(self.bank(width,1080-top,variant*2880+left,True),(left,top))
            prop_y=base-prop.get_height()+8
            if index==5:
                plane.blit(self.rock_footing(prop,1080-prop_y),(x,prop_y))
            plane.blit(prop,(x,prop_y))
            masonry=index in (3,4)
            mound=pg.transform.smoothscale(self.mounds[(variant+slot)%3],
                                          (width,210 if masonry else 145))
            plane.blit(mound,(left,base-(85 if masonry else 48)))
        # Quiet cool shadows distinguish these decorative planes from the
        # warmer, sharper playable footing, without tinting transparent sky.
        plane.fill((183,202,195) if far else (220,228,223),special_flags=pg.BLEND_RGB_MULT)
        return plane
