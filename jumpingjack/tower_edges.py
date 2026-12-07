"""Long steel shaft piers with preloaded variants and inward contact shadows."""
from jumpingjack.image_loading import load_image
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel


class TowerEdges:
    FACE=96
    SHADOW=18
    PERIOD=896

    def __init__(self,assets,faces=None):
        if faces is None:
            source=load_image(str(assets/'new-york-tower-piers-v1.png')).convert_alpha()
            faces=[]
            for i in range(3):
                cell=source.subsurface((i*source.get_width()//3,0,source.get_width()//3,source.get_height()))
                bounds=cell.get_bounding_rect(min_alpha=220)
                if not bounds.w:raise ValueError('Empty skyscraper pier')
                faces.append(pg.transform.smoothscale(cell.subsurface(bounds).convert(),(self.FACE,960)))
        width=self.FACE+self.SHADOW
        self.atlas=pg.Surface((width*2,self.PERIOD*3),pg.SRCALPHA).convert_alpha()
        self.areas={}
        for i,face in enumerate(faces):
            joined=face.subsurface((0,0,self.FACE,self.PERIOD)).copy()
            for y in range(64):
                row=faces[i-1].subsurface((0,self.PERIOD+y,self.FACE,1)).copy()
                row.set_alpha(round(255*(1-y/63)));joined.blit(row,(0,y))
            panel=pg.Surface((width,self.PERIOD),pg.SRCALPHA).convert_alpha()
            panel.blit(joined,(0,0))
            for x in range(self.SHADOW):
                opacity=round(110*(1-x/(self.SHADOW-1))**2)
                pg.draw.line(panel,(10,15,20,opacity),(self.FACE+x,0),(self.FACE+x,self.PERIOD-1))
            for right in (False,True):
                area=pg.Rect(int(right)*width,i*self.PERIOD,width,self.PERIOD)
                self.atlas.blit(pg.transform.flip(panel,True,False) if right else panel,area)
                self.areas[i,right]=area
        self.images=[self.atlas]

    def draw(self,canvas,platform,camera,top=None):
        right=platform.x>640
        x=pixel(platform.x*SCALE)-(self.SHADOW if right else 0)
        world_top=pixel(platform.y*SCALE);visible=pixel(camera*SCALE)
        if top is not None:world_top=max(world_top,pixel(top*SCALE))
        end=min(pixel((platform.y+platform.h)*SCALE),visible+1080)
        index=max(0,(visible-world_top)//self.PERIOD)
        y=world_top+index*self.PERIOD
        while y<end:
            top=max(y,visible);bottom=min(y+self.PERIOD,end)
            if bottom>top:
                area=self.areas[index%3,right].copy();area.y+=top-y;area.h=bottom-top
                canvas.native.blit(self.atlas,(x,top),area)
            y+=self.PERIOD;index+=1
