"""One continuous coast, with foreground geometry anchored in world space."""
import pygame as pg
from jumpingjack import malibu_level
from jumpingjack.gpu_render import SCALE
from jumpingjack.image_loading import load_image
from jumpingjack.malibu_sea import MalibuSea
from jumpingjack.malibu_walkways import MalibuWalkways
from jumpingjack.quay_granite import joined
from jumpingjack.rendering import pixel
from jumpingjack.secret_olympus_art import fractured_banks


class MalibuArt:
    PANORAMA_SIZE=(3780,1260)
    PANORAMA_TOP=120
    VIEW_WIDTH=1920

    def __init__(self,assets,hollywood):
        self.black=pg.Surface((1920,1080)).convert()
        self.black.fill((0,0,0))
        directory=assets/'malibu'
        coast=load_image(directory/'littoral-v2.jpg').convert()
        width,_=self.PANORAMA_SIZE
        panorama=pg.transform.smoothscale(coast,self.PANORAMA_SIZE)
        self.panorama=panorama.subsurface((0,self.PANORAMA_TOP,width,1080)).copy()
        self.parallax=(width-self.VIEW_WIDTH)/(malibu_level.LENGTH-self.VIEW_WIDTH/SCALE)
        self.sea=MalibuSea(self.panorama,self.PANORAMA_SIZE,self.PANORAMA_TOP)
        self.images=[self.panorama,self.black,self.sea.atlas]

        stone=load_image(directory/'gres-v2.jpg').convert()
        stone=joined(pg.transform.smoothscale(stone,(1536,300)))
        walkways=MalibuWalkways(directory/'bois-passerelles-v1.jpg')
        sidewalk=hollywood.materials[0][0]
        self.banks={}
        for index,(left,right) in enumerate(malibu_level.FLOORS):
            w=pixel((right-left)*SCALE)
            if 7380<=left<9950:
                piles=tuple(range(28,w-28,213))+(w-29,)
                bank=walkways.build(w,300,piles,0,left,raised=False)
            else:
                bank=pg.Surface((w,300),pg.SRCALPHA).convert_alpha()
                tile_width=stone.get_width()
                phase=pixel(left*SCALE)%tile_width
                for x in range(-phase,w,tile_width):
                    bank.blit(stone,(x,0))
                if right==malibu_level.LENGTH:
                    self.join_sidewalk(bank,sidewalk)
                fractured_banks(bank,stone,index+120,open_left=index>0,
                                open_right=index+1<len(malibu_level.FLOORS))
            self.banks[left]=bank
            self.images.append(bank)
        # A ledge can overhang a pit, but its piles must land on the bank.
        self.ledges={}
        for x,y,w in malibu_level.LEDGES:
            style=1 if x<4500 else 0 if x<10500 else 2
            depth=pixel(620*SCALE)-pixel(y*SCALE)
            piles=[]
            for left,right in malibu_level.FLOORS:
                start=max(x+14,left+16)
                end=min(x+w-14,right-16)
                span=end-start
                if span<=0:
                    continue
                count=1+int(span//115)
                for index in range(count):
                    anchor=start+span*(index+.5)/count
                    piles.append(pixel((anchor-x)*SCALE))
            supports=walkways.build(pixel(w*SCALE),depth,piles,style,x)
            self.ledges[x,y,w]=supports
            self.images.append(supports)

    @staticmethod
    def join_sidewalk(bank,sidewalk):
        """Carry the boulevard's coping into the sand at the entrance."""
        paving=pg.Surface(bank.get_size(),pg.SRCALPHA).convert_alpha()
        for x in range(0,bank.get_width(),sidewalk.get_width()):
            paving.blit(sidewalk,(x,0))
        height=bank.get_height()
        mask=pg.Surface(bank.get_size(),pg.SRCALPHA)
        for x in range(bank.get_width()):
            t=max(0.,min(1.,(x-120)/630))
            alpha=round(255*t*t*(3-2*t))
            pg.draw.line(mask,(255,255,255,alpha),(x,0),(x,height-1))
        paving.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        bank.blit(paving,(0,0))

    def background(self,native,cam,time):
        offset=pixel(cam*self.parallax)
        native.blit(self.panorama,(0,0),(offset,0,self.VIEW_WIDTH,1080))
        self.sea.draw(native,offset,time)

    def platform(self,canvas,platform,cam):
        x=pixel((platform.x-cam)*SCALE)
        y=pixel(platform.y*SCALE)
        width=pixel(platform.w*SCALE)
        if x>=1920 or x+width<=0:
            return
        if platform.ground:
            image=self.banks[platform.x]
        else:
            image=self.ledges[platform.x,platform.y,platform.w]
        left=max(0,x)
        right=min(1920,x+width)
        canvas.native.blit(image,(left,y),(left-x,0,right-left,image.get_height()))
