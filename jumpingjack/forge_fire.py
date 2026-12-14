"""Resident flames anchored to the Hades paintings."""
import pygame as pg
from jumpingjack.image_loading import load_image


# Each group shares one sheet. Coordinates are centres at the top of
# the stone lip, with the smaller fires recessed behind the masonry.
FIRES=(
    (144,120,255,((1233,539),)),
    (64,70,200,((1198,540),(1275,542),(911,611),(1692,788))),
    (42,43,215,((179,354),(683,483),(2196,268))),
    (30,32,175,((205,564),(618,484),(550,711),(1339,578),(2789,346),(2881,358))),
    (22,25,109,((331,412),(373,410),(501,370),(334,614),(1982,306),
                (2469,585),(3042,448))),
    (12,15,85,((544,349),(2011,299),(2301,618),(2564,240),(2609,231),(2637,227))),
)


class ForgeFire:
    sheet_name='forge-fire.png'
    groups=FIRES
    rate=52

    def __init__(self,directory):
        sheet=load_image(directory/self.sheet_name).convert()
        self.images=[]
        self.fires=[]
        for w,h,strength,sites in self.groups:
            atlas=sheet
            if sheet.get_size()!=(12*w,10*h):
                atlas=pg.transform.smoothscale(sheet,(12*w,10*h))
                atlas.fill((strength,)*3,special_flags=pg.BLEND_RGB_MULT)
            self.images.append(atlas)
            cells=tuple((i%12*w,i//12*h,w,h) for i in range(120))
            for x,y in sites:
                self.fires.append((atlas,cells,x-w//2,y-h,w,self.rate+x%17,y%120))

    def draw(self,native,offset,time,*,vertical_offset=0):
        for atlas,cells,x,y,w,rate,phase in self.fires:
            left=x-offset
            top=y-vertical_offset
            if -w<left<1920 and -cells[0][3]<top<1080:
                native.blit_additive(atlas,(left,top),cells[(int(time*rate)+phase)%120])


class NecropolisFire(ForgeFire):
    sheet_name='necropolis-fire.png'
    groups=(
        (144,162,255,((925,518),(2949,446))),
        (72,89,214,((136,468),(1962,360))),
        (60,66,182,((2710,706),(3269,293),(3426,583))),
        (32,38,151,((477,461),(634,395),(1809,800),(377,482))),
        (14,19,100,((437,650),(494,656))),
    )
    rate=41

    def __init__(self,directory,painting):
        super().__init__(directory)
        # Reduce the stationary violet brush strokes beneath the moving
        # plumes, retaining the soft light on the surrounding marble.
        for _,cells,x,y,w,_,_ in self.fires:
            h=cells[0][3]
            for row in range(h):
                z=1-row/h
                for col in range(w):
                    r,g,b,_=painting.get_at((x+col,y+row))
                    edge=min(1.,row/10,max(0.,(.45-abs(col/w-.5)-.16*z)*9))
                    fade=edge*min(1.,max(0.,(b-g-48)/68),max(0.,(b-103)/83))
                    if fade:
                        painting.set_at((x+col,y+row),tuple(round(c-fade*max(0,c-base))
                                                            for c,base in zip((r,g,b),(66,28,95))))


class TartarusBraziers(ForgeFire):
    sheet_name='necropolis-fire.png'
    groups=((130,160,205,((738,365),(1208,365),(460,793),
                         (1425,933),(1443,1381),(422,1547))),)
    rate=40

    def __init__(self,directory,painting):
        super().__init__(directory)
        # Reduce the painted flame cores while leaving the violet light on
        # the rock and the lit rim of each bronze bowl.
        for _,cells,x,y,w,_,_ in self.fires:
            height=cells[0][3]
            for row in range(height):
                for col in range(w):
                    r,g,b,_=painting.get_at((x+col,y+row))
                    edge=min(1.,row/20,max(0.,(.48-abs(col/w-.5))*9))
                    fade=edge*min(1.,max(0.,(b-84)/110),max(0.,(b-g+r*.25-36)/65))
                    if fade:
                        painting.set_at((x+col,y+row),tuple(round(c-fade*max(0,c-base))
                                                            for c,base in zip((r,g,b),(70,32,89))))
