"""Alpine exterior, lancet windows and lanterns of the castle tower."""
from math import cos,sin
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.royal_hall_lights import Daylight,FRAMES,flame_atlas,glow


class BavariaTowerWindows:
    WALL_RATIO=.08
    VIEW_RATIO=.025

    def __init__(self,panorama,wall):
        self.period=wall.get_height()
        scale=max(1920/panorama.get_width(),2048/panorama.get_height())
        view=pg.transform.smoothscale(panorama,(round(panorama.get_width()*scale),
                                              round(panorama.get_height()*scale)))
        self.image=view.subsurface(((view.get_width()-1920)//2,0,1920,2048)).copy()
        glaze=pg.Surface(self.image.get_size()).convert();glaze.fill((125,143,164));glaze.set_alpha(35)
        self.image.blit(glaze,(0,0));self.images=[self.image]
        # Source coordinates follow the opening, inside the stone reveals.
        outlines=(
            ((356,335),(371,341),(382,350),(390,360),(395,371),(398,383),
             (398,665),(313,665),(313,383),(316,371),(321,360),(329,350),(342,340)),
            ((836,322),(859,332),(870,342),(877,352),(882,362),(886,383),
             (886,665),(787,665),(787,383),(791,362),(797,352),(804,342),(815,332)),
            ((1316,335),(1332,342),(1344,351),(1352,361),(1357,373),(1360,384),
             (1360,665),(1274,665),(1274,384),(1277,373),(1281,361),(1289,351),(1301,342)))
        mask=pg.Surface((1672,941),pg.SRCALPHA);mask.fill((255,255,255,255))
        self.panes=[]
        for outline in outlines:
            pg.draw.polygon(mask,(255,255,255,0),outline)
            xs=[p[0] for p in outline];ys=[p[1] for p in outline]
            self.panes.append(pg.Rect(pixel(min(xs)*1920/1672),pixel(min(ys)*1280/941),
                pixel(max(xs)*1920/1672)-pixel(min(xs)*1920/1672)+2,
                pixel(max(ys)*1280/941)-pixel(min(ys)*1280/941)+2).inflate(6,6))
        mask=pg.transform.smoothscale(mask,(1920,1280))
        self.wall=wall.convert_alpha()
        self.wall.blit(mask,(0,0),(0,0,1920,self.period),special_flags=pg.BLEND_RGBA_MULT)
        windows=tuple((pane.centerx,pane.top+65,pane.w-8) for pane in self.panes)
        self.daylight=Daylight(windows,1070)
        self.halo=glow((304,332),(255,158,46))
        self.glass=glow((44,66),(255,234,143))
        self.flames=pg.transform.smoothscale(flame_atlas(),(36*12,48*8))
        self.images.extend([self.halo,self.glass,self.flames,*self.daylight.images])

    def draw_wall(self,native,camera,boundary,time):
        # Wall and light sources must use exactly the same rounded tile origin.
        offset=pixel(camera*SCALE*self.WALL_RATIO)%self.period
        for y in range(-offset,1080,self.period):
            begin=max(y,boundary)
            end=min(y+self.period,1080)
            if end<=begin:continue
            native.blit(self.wall,(0,begin),(0,begin-y,1920,end-begin))
            self.daylight.draw(native,0,y,time)
            if y+840<boundary or y+505>=1080:continue
            for i,x in enumerate((188,1733)):
                phase=time*(4.1+i*.36)+i*2.7
                power=93+30*sin(phase)+19*cos(2.31*phase)+12*sin(3.7*phase)
                native.blit_faded(self.halo,(x-152,y+506),self.halo.get_rect(),power)
                native.blit_faded(self.glass,(x-22,y+639),self.glass.get_rect(),power*1.6)
                frame=(int(time*(45+4*i))+i*37)%FRAMES
                native.blit_faded(self.flames,(x-18,y+642),
                                  (frame%12*36,frame//12*48,36,48),225)

    def visible_panes(self,camera):
        from jumpingjack.bavaria_tower import SUMMIT
        boundary=max(0,min(1080,pixel((SUMMIT[1]+32-camera)*SCALE)))
        if boundary:yield pg.Rect(0,0,1920,boundary)
        offset=pixel(camera*SCALE*self.WALL_RATIO)%self.period
        for y in range(-offset,1080,self.period):
            for pane in self.panes:
                visible=pane.move(0,y).clip(pg.Rect(0,boundary,1920,1080-boundary))
                if visible.w and visible.h:yield visible

    def draw(self,native,camera):
        offset=pixel(camera*SCALE*self.VIEW_RATIO)
        native.blit(self.image,(0,0),(0,offset,1920,1080))
