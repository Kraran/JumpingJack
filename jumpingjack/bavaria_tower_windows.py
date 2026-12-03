"""Continuous alpine exterior behind the castle tower's lancet windows."""
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel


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
