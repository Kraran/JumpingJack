"""Title sky and sunlight, drawn behind both the interface and the wind portrait."""
from math import cos, sin, tau
import pygame as pg

# Sky contours in half-HD coordinates, including clearance for 48 px of drift.
# The Egyptian sky is already a separate plane behind the Sphinx.
SKIES=(
    ((58,0),(960,0),(960,325),(58,325)),
    ((416,0),(960,0),(960,233),(765,222),(720,202),(714,128),(634,80),
     (454,80),(338,161),(234,166),(234,140),(384,128),(416,59)),
    ((58,0),(960,0),(960,146),(571,80),(500,80),(455,129),(340,127),(58,129)),
    ((58,0),(960,0),(960,252),(700,246),(620,220),(562,81),(504,81),
     (477,176),(433,248),(58,275)),
    ((216,0),(960,0),(960,133),(686,143),(674,36),(604,35),(589,133),(210,155)),
)
WIND=(5.4,4.2,5.1,4.6,3.8)


def sky_layers(source,world):
    """Keep the original pixels over the moving sky along a soft, fixed horizon."""
    points=SKIES[world]
    height=2*max(y for _,y in points)+24
    # SDL textures created from opaque RGB surfaces can ignore alpha modulation.
    sky=source.subsurface((0,0,1920,height)).convert_alpha()
    horizon=sky.copy()
    mask=pg.Surface((120,height//16),pg.SRCALPHA)
    mask.fill('white')
    pg.draw.polygon(mask,(255,255,255,0),[(round(x/8),round(y/8)) for x,y in points])
    horizon.blit(pg.transform.smoothscale(mask,sky.get_size()),(0,0),special_flags=pg.BLEND_RGBA_MULT)
    return sky,horizon


def glow(size,color):
    image=pg.Surface((128,128),pg.SRCALPHA)
    image.fill((*color,0))
    for r in range(64,0,-1):
        pg.draw.circle(image,(*color,round(255*(1-(r/65)**2)**4)),(64,64),r)
    return pg.transform.smoothscale(image,size)


def sunbeams():
    # A softly feathered fan, expanding down and to the left from the sun.
    image=pg.Surface((300,160),pg.SRCALPHA)
    image.fill((255,235,174,0))
    for y in range(160):
        t=y/160
        for slope,width in ((.93,.11),(1.2,.045),(1.43,.18),(1.7,.06)):
            x=292-160*t*slope
            radius=4+width*160*t
            for i in range(max(0,int(x-radius)),min(300,int(x+radius)+1)):
                intensity=max(0,1-((x-i)/radius)**2)**2*sin(t*tau/2)
                alpha=max(image.get_at((i,y)).a,round(255*intensity))
                image.set_at((i,y),(255,235,174,alpha))
    return pg.transform.smoothscale(image,(1200,640))


class TitleAtmosphere:
    def __init__(self,source,world):
        self.world=world
        self.sky,self.horizon=sky_layers(source,world)
        self.halo=glow((700,540),(255,181,99) if world>=3 else (255,223,150))
        self.spark=glow((42,42),(255,242,179))
        self.dot=glow((12,12),(255,247,198))
        self.streak=glow((46,6),(255,255,235))
        self.beams=sunbeams() if world in (0,2) else None
        self.images=[self.sky,self.horizon,self.halo,self.spark,self.dot,self.streak]
        if self.beams:self.images.append(self.beams)

    def clouds(self,canvas,t):
        # A second pass travelling at the same speed takes over before wrapping.
        # Blend adjacent texels to keep subpixel motion smooth at low wind speeds.
        x=(t*WIND[self.world])%72
        n=int(x)
        area=self.sky.get_rect()
        canvas.blit(self.sky,(n,0))
        canvas.blit_faded(self.sky,(n+1,0),area,255*(x-n))
        if x<24:
            a=(1+cos(tau*x/48))*.5
            w=x-n
            canvas.blit_faded(self.sky,(n+72,0),area,255*a*(1-w)/(1-a*w))
            canvas.blit_faded(self.sky,(n+73,0),area,255*a*w)
        canvas.blit(self.horizon,(0,0))

    def lights(self,canvas,t):
        def shine(sprite,x,y,alpha):
            if alpha>=1:
                canvas.blit_faded(sprite,(2*x-sprite.get_width()/2,2*y-sprite.get_height()/2),
                                  sprite.get_rect(),alpha)

        def glint(x,y,opacity):
            shine(self.spark,x,y,opacity*.7)
            shine(self.streak,x,y,opacity)
            shine(self.dot,x,y,opacity)

        def reflections(x,y,w,h):
            for i in range(18):
                phase=t*(.39+.03*(i%7))+i*.618
                strength=max(0,sin(phase*tau))**4
                shine(self.streak,x+w*sin(i*7.7)+3*sin(phase),y+h*cos(i*2.7),185*strength)

        if self.world==0:
            shine(self.halo,574,218,40+20*sin(.58*t))
            shine(self.beams,620+13*sin(.26*t),133,30+15*cos(.57*t))
            for i in range(22):
                u=(i*.618+t*(.034+.004*(i%5)))%1
                shine(self.dot,408+290*u,252+134*sin(i*4.1)+12*cos(t*.62+i),155*sin(u*tau/2)**2)
        elif self.world==1:
            shine(self.halo,620,170,32+19*sin(.61*t))
            reflections(800,325,43,12)
            reflections(918,361,25,11)
            for i,(x,y) in enumerate(((565,113),(485,122),(637,155))):
                glint(x,y,235*max(0,cos(.73*t+i*2.1))**20)
        elif self.world==2:
            shine(self.halo,941,157,58+24*cos(.53*t))
            shine(self.beams,671+10*sin(t*.24),292,56+25*sin(.52*t))
            reflections(897,351,26,13)
            shine(self.halo,511,250,27+19*sin(.52*t-.7))
        elif self.world==3:
            shine(self.halo,895,288,52+19*sin(.59*t))
            reflections(895,378,18,22)
            for i,(x,y) in enumerate(((482,305),(512,274),(528,316),(508,357),
                                      (497,381),(482,391),(526,239),(501,248),(547,413))):
                shine(self.dot,x,y,194*max(0,sin(.8*t+i*2.4))**3)
            glint(516,104,144*max(0,cos(t*2.1))**8)
        else:
            shine(self.halo,937,179,73+25*sin(.55*t))
            shine(self.halo,558+89*sin(.43*t),225,35+18*cos(.69*t))
            for i,(x,y) in enumerate(((440,204),(477,205),(526,206),(589,211),(658,214))):
                glint(x,y,215*max(0,cos(.65*t-.5*i))**29)
            shine(self.dot,616,57,195*max(0,cos(2.4*t))**8)
