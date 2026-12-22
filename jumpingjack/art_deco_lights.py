"""Electric sconces, bronze highlights and daylight in the Manhattan lobby."""
from math import sin

import pygame as pg

from jumpingjack.royal_hall_lights import Daylight,glow


def illuminated_glass(wall,area):
    """Keep the original bronze lattice dark between lit glass panels."""
    rect=pg.Rect(area)
    glass=pg.Surface(rect.size,pg.SRCALPHA).convert_alpha()
    for y in range(rect.h):
        for x in range(rect.w):
            r,g,b,_=wall.get_at((rect.x+x,rect.y+y))
            intensity=max(0,min(1,(r-180)/65,(g-92)/95))
            if intensity:glass.set_at((x,y),(255,241,172,round(235*intensity)))
    return glass


class LobbyLights:
    def __init__(self,wall):
        self.daylight=Daylight(((2538,132,294),(3076,132,294)),922)
        self.images=list(self.daylight.images)
        self.sources=[]
        halo=glow((290,338),(255,171,56))
        bronze=glow((126,112),(255,189,78))
        sheen=glow((152,50),(255,210,119))
        reflection=glow((174,34),(255,195,82))
        self.images.extend((halo,bronze,sheen,reflection))

        def pane(area,phase):
            image=illuminated_glass(wall,area)
            self.images.append(image)
            self.sources.append((image,area[0],area[1],phase,86,70))

        for i,(x,y) in enumerate(((1214,272),(1875,303),(2251,303),(3316,303))):
            phase=1.8*i
            pane((x-21,y-35,42,70),phase)
            self.sources.append((halo,x-145,y-169,phase,83,56))
            self.sources.append((reflection,x-87,896,phase,56,40))
        for x,phase in ((784,2.4),(1644,4.6)):
            pane((x-40,300,80,26),phase)
            self.sources.append((bronze,x-63,260,phase,92,69))
            self.sources.append((halo,x-145,245,phase,50,37))
            self.sources.append((reflection,x-87,896,phase,87,68))
        pane((234,496,146,391),3.7)
        pane((3491,124,62,54),1.2)
        self.sources.extend(((reflection,220,896,3.7,99,70),(bronze,3458,86,1.2,96,63)))
        for x in (63,546,1018,1413,1861,2250,2809,3364,3670):
            phase=x*.023
            bottom=852 if x<1800 else 866
            self.sources.append((sheen,x-76,bottom-25,phase,65,41))
            self.sources.append((reflection,x-87,896,phase,70,50))

    def draw(self,native,offset,left,right,time):
        for image,x,y,phase,mean,depth in self.sources:
            x-=offset
            start=max(0,left-x)
            end=min(image.get_width(),right-x)
            if end<=start:continue
            t=1.43*time+phase
            power=mean+depth*(.72*sin(t)+.2*sin(2.8*t)+.08*sin(6.7*t))
            native.blit_faded(image,(x+start,y),(start,0,end-start,image.get_height()),power)
        self.daylight.draw(native,-offset,0,time,left=left,right=right)
