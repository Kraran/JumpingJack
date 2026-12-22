"""Title and character selection share the same wind animation."""
import pygame as pg
from jumpingjack.image_loading import load_image

FRAMES=96
COLUMNS=12
PERIOD_MS=4000
CELL=(216,400)
# Source rectangle in the portrait and destination within the cell.
PATCHES=(((144,-8,104,56),(0,0)),((144,48,104,56),(104,0)),((-24,104,216,344),(0,56)))


class WindPortrait:
    def __init__(self,assets,name,portrait,small):
        self.still=portrait
        self.small=small
        self.layouts=[]
        for image in (portrait,small):
            bounds=image.get_rect()
            layout=[]
            for (x,y,w,h),(dx,dy) in PATCHES:
                # Round shared edges once so adjacent pieces meet at either size.
                sx=bounds.w/portrait.get_width();sy=bounds.h/portrait.get_height()
                left,top=round(x*sx),round(y*sy)
                area=pg.Rect(left,top,round((x+w)*sx)-left,round((y+h)*sy)-top)
                image.fill((0,0,0,0),bounds.clip(area))
                layout.append((area,(dx,dy,w,h)))
            self.layouts.append(layout)
        self.atlas=load_image(assets/f'{name}-wind-v1.png').convert_alpha()
        if self.atlas.get_size()!=(COLUMNS*CELL[0],FRAMES//COLUMNS*CELL[1]):
            raise ValueError(f'Invalid wind atlas for {name}')

    def draw(self,canvas,ms,anchor=(970,670),*,small=False):
        image=self.small if small else self.still
        rect=image.get_rect(midbottom=canvas.point(anchor))
        canvas.native.blit(image,rect)
        frame=ms%PERIOD_MS*FRAMES//PERIOD_MS
        u=frame%COLUMNS*CELL[0];v=frame//COLUMNS*CELL[1]
        for area,(dx,dy,w,h) in self.layouts[small]:
            canvas.native.blit(self.atlas,area.move(rect.topleft),(u+dx,v+dy,w,h))
