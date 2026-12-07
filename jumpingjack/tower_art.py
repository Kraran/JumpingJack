"""Absolute vertical parallax and a translated gameplay canvas, all preloaded."""
from jumpingjack.image_loading import load_image
from functools import lru_cache
import pygame as pg
from jumpingjack.gpu_render import SCALE,DesignCanvas
from jumpingjack.rendering import pixel
from jumpingjack import tower_level as tower


class VerticalNative:
    def __init__(self,native,offset):self.native=native;self.offset=pixel(offset*SCALE)
    def blit(self,image,dest,area=None):
        if isinstance(dest,pg.Rect):dest=dest.move(0,-self.offset)
        else:dest=(dest[0],dest[1]-self.offset,*dest[2:])
        return self.native.blit(image,dest,area)
    def blit_faded(self,image,dest,area,opacity):
        return self.native.blit_faded(image,(dest[0],dest[1]-self.offset),area,opacity)
    def rect(self,color,rect,width=0):return self.native.rect(color,pg.Rect(rect).move(0,-self.offset),width)
    def raster(self,key,size,paint,position):
        return self.native.raster(key,size,paint,(position[0],position[1]-self.offset))
    def get_width(self):return self.native.get_width()
    def get_height(self):return self.native.get_height()


class VerticalCanvas(DesignCanvas):
    def __init__(self,native,offset):super().__init__(VerticalNative(native,offset))


class TowerArt:
    FAR_NAMES=('night-openings','royal-reliefs','statue-niches','scarab-panels','original')
    @classmethod
    @lru_cache(maxsize=2)
    def load(cls,assets):return cls(assets)
    def __init__(self,assets):
        stone=pg.transform.smoothscale(load_image(str(assets/'sandstone.png')).convert(),(256,256))
        sources=[]
        for name in self.FAR_NAMES:
            filename='tower-interior-v1.png' if name=='original' else f'tower-interior-{name}-v1.png'
            source=load_image(str(assets/filename)).convert()
            # Uniformly fit each wall in a shorter register so all five
            # compositions are visible during the actual 14,400-unit ascent.
            scale=min(1920/source.get_width(),1120/source.get_height())
            panel=pg.transform.smoothscale(source,(pixel(source.get_width()*scale),pixel(source.get_height()*scale)))
            far=pg.Surface((1920,1120)).convert()
            for y in range(0,1120,256):
                for x in range(0,1920,256):far.blit(stone,(x,y))
            far.blit(panel,((1920-panel.get_width())//2,(1120-panel.get_height())//2))
            far.fill((144,146,153),special_flags=pg.BLEND_RGB_MULT)
            sources.append(far)
        # Every join continues the preceding module before blending to the
        # next one, so decoration changes never expose a hard horizontal cut.
        band=96;period=sources[0].get_height()-band;self.far_variants=[]
        for index,far in enumerate(sources):
            previous=sources[index-1]
            image=pg.Surface((1920,period)).convert();image.blit(far,(0,0),(0,0,1920,period))
            for y in range(band):
                row=previous.subsurface((0,period+y,1920,1)).copy()
                head=far.subsurface((0,y,1920,1)).copy()
                alpha=round(255*y/(band-1));row.fill((255-alpha,)*3,special_flags=pg.BLEND_RGB_MULT)
                head.fill((alpha,)*3,special_flags=pg.BLEND_RGB_MULT)
                row.blit(head,(0,0),special_flags=pg.BLEND_RGB_ADD);image.blit(row,(0,y))
            self.far_variants.append(image)
        self.far=self.far_variants[-1]
        stone.fill((136,125,108),special_flags=pg.BLEND_RGB_MULT);self.stone=stone
        self.middle=self.make_side_piers(assets)
        self.wall_edges=self.make_wall_edges()
        from jumpingjack.temple_art import TempleArt
        gate=TempleArt.load(assets).gate
        self.exit=pg.transform.smoothscale(gate,(420,390))
        self.images=[*self.far_variants,self.middle,self.stone,self.exit,*self.wall_edges]

    @staticmethod
    def make_side_piers(assets):
        source=load_image(str(assets/'tower-interior-v1.png')).convert()
        width=180;full_height=960;band=72;period=full_height-band
        middle=pg.Surface((1920,period),pg.SRCALPHA).convert_alpha()
        for side,left in enumerate((84,1656)):
            # Engaged shafts remain continuous instead of showing another
            # plane's masonry through a translucent rectangular overlay.
            crop=(0 if side==0 else source.get_width()-144,128,144,768)
            strip=pg.transform.smoothscale(source.subsurface(crop),(width,full_height))
            strip.fill((164,156,144),special_flags=pg.BLEND_RGB_MULT)
            pillar=strip.subsurface((0,0,width,period)).copy()
            for y in range(band):
                tail=strip.subsurface((0,period+y,width,1)).copy()
                head=strip.subsurface((0,y,width,1)).copy();alpha=round(255*y/(band-1))
                tail.fill((255-alpha,)*3,special_flags=pg.BLEND_RGB_MULT)
                head.fill((alpha,)*3,special_flags=pg.BLEND_RGB_MULT)
                tail.blit(head,(0,0),special_flags=pg.BLEND_RGB_ADD);pillar.blit(tail,(0,y))
            for offset in range(64):
                alpha=round(150*(1-offset/63)**2)
                x=left+width+offset if side==0 else left-1-offset
                pg.draw.line(middle,(18,12,7,alpha),(x,0),(x,period-1))
            middle.blit(pillar,(left,0))
        return middle

    @staticmethod
    def make_wall_edges():
        edge=pg.Surface((60,1),pg.SRCALPHA).convert_alpha()
        for x in range(60):
            if x<16:color=(242,209,154,round(45*(1-abs(x-8)/8)))
            elif x<24:color=(37,25,14,round(150*(x-15)/8))
            else:color=(16,11,6,round(120*(1-(x-24)/35)**2))
            edge.set_at((x,0),color)
        return edge,pg.transform.flip(edge,True,False)

    @staticmethod
    def vertical_tiles(native,image,camera,ratio):
        offset=pixel(camera*SCALE*ratio)%image.get_height()
        y=-offset
        while y<1080:native.blit(image,(0,y));y+=image.get_height()

    def background(self,canvas,camera):
        self.vertical_variants(canvas.native,self.far_variants,camera,.18)
        self.vertical_tiles(canvas.native,self.middle,camera,.42)
        if camera<720:
            canvas.native.blit(self.exit,(pixel(tower.SUMMIT[0]*SCALE)-210,
                                         pixel((tower.SUMMIT[1]-camera)*SCALE)-390))

    @staticmethod
    def vertical_variants(native,images,camera,ratio):
        period=images[0].get_height();offset=pixel(camera*SCALE*ratio)
        index=offset//period;y=-(offset%period)
        while y<1080:
            native.blit(images[index%len(images)],(0,y));index+=1;y+=period

    def structure(self,canvas,platform,camera):
        # Limit source and destination to the visible portion of this tall wall.
        left=pixel(platform.x*SCALE);right=pixel((platform.x+platform.w)*SCALE)
        top=max(pixel(platform.y*SCALE),pixel(camera*SCALE))
        bottom=min(pixel((platform.y+platform.h)*SCALE),pixel(camera*SCALE)+1080)
        if bottom<=top:return
        first=top//256*256
        for y in range(first,bottom,256):
            a=max(top,y);height=min(bottom,y+256)-a
            for x in range(left,right,256):
                width=min(256,right-x)
                canvas.native.blit(self.stone,(x,a),(0,a-y,width,height))
        if platform.kind=='tower_wall':
            side=int(platform.x>0)
            x=left-36 if side else right-24
            canvas.native.blit(self.wall_edges[side],pg.Rect(x,top,60,bottom-top))
