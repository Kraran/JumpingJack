"""One distant city plane, seen through every tower register's glass panes."""
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.tower_lights import CityLights


class TowerWindowView:
    VIEW_RATIO=.06
    WALL_RATIO=.24
    PERIOD=1120

    def __init__(self,panorama):
        scale=max(1920/panorama.get_width(),2560/panorama.get_height())
        fitted=pg.transform.smoothscale(panorama,(round(panorama.get_width()*scale),
                                                round(panorama.get_height()*scale)))
        self.image=fitted.subsurface((0,0,1920,2560)).copy()
        # A quiet blue-violet glazing keeps platforms and enemies prominent.
        glaze=pg.Surface(self.image.get_size()).convert();glaze.fill((119,126,157));glaze.set_alpha(45)
        self.image.blit(glaze,(0,0));self.images=[self.image]

        def grid(columns,rows,sx,sy):
            return tuple(pg.Rect(pixel(a*sx),pixel(c*sy),pixel(b*sx)-pixel(a*sx),pixel(d*sy)-pixel(c*sy))
                         for a,b in columns for c,d in rows)
        # Coordinates describe only the painted glass, before the source sheets
        # are scaled. Crossbars, stepped crowns and perimeter trim stay intact.
        steel=grid(((233,268),(274,309),(426,462),(467,502)),
                   ((325,412),(420,535)),1920/724,1280/724)
        stepped=[]
        for x in (0,193,386):
            stepped+=grid(((153+x,188+x),),((110,166),),1920/724,1280/724)
            stepped+=grid(((130+x,148+x),(193+x,211+x)),
                          ((140,164),),1920/724,1280/724)
            stepped+=grid(((113+x,148+x),(153+x,188+x),(193+x,228+x)),
                          ((171,269),(276,374),(382,476),(484,573)),1920/724,1280/724)
        rectangular=grid(((295,348),(354,408),(414,468),(475,529),
                          (718,773),(780,833),(841,894),(901,955),
                          (1148,1200),(1207,1260),(1267,1321),(1328,1380)),
                         ((179,301),(310,444),(453,598),(607,795)),1920/1672,1280/941)
        self.panes=(steel,tuple(pg.Rect(1920-p.right,p.y,p.w,p.h) for p in steel),
                    tuple(stepped),rectangular,(),())
        # No window crosses the 160px blended join at either end of a register.
        assert all(160<=p.top<p.bottom<=self.PERIOD for panes in self.panes for p in panes)
        self.lights=CityLights(self.image,self.panes)
        self.images.append(self.lights.glint)

    def visible_panes(self,camera):
        offset=pixel(camera*SCALE*self.WALL_RATIO)
        tile=offset//self.PERIOD;y=-(offset%self.PERIOD)
        viewport=pg.Rect(0,0,1920,1080)
        while y<1080:
            for pane in self.panes[tile%len(self.panes)]:
                visible=pane.move(0,y).clip(viewport)
                if visible.w and visible.h:yield visible
            tile+=1;y+=self.PERIOD

    def draw(self,native,camera,time=0):
        view_offset=pixel(camera*SCALE*self.VIEW_RATIO)
        for visible in self.visible_panes(camera):
            native.blit(self.image,visible.topleft,
                        (visible.x,visible.y+view_offset,visible.w,visible.h))
            self.lights.draw(native,visible,view_offset,time)
