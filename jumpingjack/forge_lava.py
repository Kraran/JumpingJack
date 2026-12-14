"""Native coordinates on the Forges painting and the packed animation sheet."""
from jumpingjack.image_loading import load_image

CELL=(300,376)
COUNT=80
# Temple steps, upper curtain, lower curtain, river below the bridge.
PATCHES=((2128,272,92,84,144,0),(2088,348,56,152,144,84),
         (2036,484,92,252,0,0),(1930,730,300,124,0,252))


class ForgeLava:
    def __init__(self,directory):
        self.atlas=load_image(directory/'lava.png').convert_alpha()
        self.frames=[]
        for i in range(COUNT):
            left=i%10*CELL[0]
            top=i//10*CELL[1]
            self.frames.append(tuple((x,y,(left+u,top+v,w,h)) for x,y,w,h,u,v in PATCHES))

    def draw(self,native,offset,time):
        if offset+1920<=1930:return
        for x,y,area in self.frames[int(time*40)%COUNT]:
            native.blit(self.atlas,(x-offset,y),area)
