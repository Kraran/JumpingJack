"""Lighting for the outdoor backlot and indoor soundstage, in fitted image coordinates."""
from math import sin

import pygame as pg

from jumpingjack.art_deco_lights import illuminated_glass
from jumpingjack.cockpit_instruments import CockpitInstruments
from jumpingjack.royal_hall_lights import glow


# Lantern centres and glazed openings on each painted facade.
FACADES={
    'saloon':(((296,458),(530,458)),
              ((208,433,61,146),(350,438,125,83),(559,433,61,146))),
    'western-pair':(((293,532),(487,532),(1090,524),(1344,524)),
                    ((184,506,60,150),(353,524,65,112),(532,506,60,150),
                     (1044,251,61,112),(1186,251,61,112),(1326,251,61,112))),
    'flowered-facade':(((231,508),(528,508)),((269,184,68,80),(433,184,68,80))),
    'mediterranean-gate':(((780,326),),()),
}


def projector_beam():
    # A soft-edged cone aimed down and left from the lens.
    beam=pg.Surface((256,128),pg.SRCALPHA)
    for x in range(256):
        distance=1-x/255
        center=12+distance*62
        radius=6+distance*47
        for y in range(int(center-radius),int(center+radius)+1):
            alpha=max(0,1-((y-center)/radius)**2)**2*(1-distance)**2
            beam.set_at((x,y),(255,236,163,round(210*alpha)))
    return pg.transform.smoothscale(beam,(768,384)).convert_alpha()


class BacklotLights:
    def __init__(self,studios):
        self.sets=[];self.gate=[]
        lamp=glow((166,186),(255,164,45))
        core=glow((41,56),(255,243,156))
        lens=glow((214,206),(255,208,92))
        beam=projector_beam()
        shade=glow((138,53),(255,223,116))
        spill=glow((287,271),(255,166,43))
        self.images=[lamp,core,lens,beam,shade,spill]
        origins={name:(x,y) for name,x,y,*_ in studios.landmarks[18]}
        for name,(lamps,windows) in FACADES.items():
            left,top=origins[name]
            for x,y in lamps:
                phase=(left+x)*.017
                self.sets.extend(((lamp,left+x-83,top+y-93,phase,108,76),
                                  (core,left+x-20,top+y-28,phase,125,95)))
            for area in windows:
                glass=illuminated_glass(studios.backlot_images[name],area)
                self.images.append(glass)
                x,y=left+area[0],top+area[1]
                self.sets.append((glass,x,y,x*.009,86,66))

        self.stage_wall=[];self.stage_sets=[]
        stage={name:(x,y) for name,x,y,*_ in studios.landmarks[19]}
        for group,(x,y) in ((self.sets,origins['projector']),(self.stage_sets,stage['projector'])):
            group.extend(((beam,x+132-768,y+50-36,2.4,109,63),
                          (lens,x+132-107,y+50-103,2.4,152,78)))
        x,y=origins['reverse-workshop']
        for group,cx,cy,phase in ((self.sets,x+2055,y+255,.6),(self.sets,x+1827,y+530,3.8),
                                  (self.sets,x+2167,y+527,1.9),(self.gate,380,227,4.7)):
            group.extend(((shade,cx-69,cy-26,phase,148,72),
                          (spill,cx-143,cy-44,phase,94,58)))
        self._soundstage(studios,stage,lamp,core,spill)

    def _soundstage(self,studios,stage,lamp,core,spill):
        reflection=glow((385,46),(255,169,66))
        dial=glow((42,38),(255,211,91))
        star=glow((19,19),(185,218,255))
        street=glow((71,83),(255,177,49))
        self.images.extend((reflection,dial,star,street))

        # The wall repeats behind the sets. Its open doors must stay transparent.
        for _,left,top in studios.layers[19][0].objects:
            for x in (855,1992):
                cx=left+x;phase=cx*.008
                self.stage_wall.extend(((spill,cx-143,top+177,phase,101,74),
                                        (core,cx-20,top+258,phase,135,88),
                                        (reflection,cx-192,top+834,phase,70,53)))
            self.stage_wall.append((reflection,left+2224,top+836,left*.001,83,42))

        group=self.stage_sets
        x,y=stage['palace']
        for cx in (354,586):
            group.extend(((lamp,x+cx-83,y+223,cx*.01,111,85),
                          (core,x+cx-20,y+288,cx*.01,132,90)))
        for area in ((215,199,89,174),(405,194,122,177),(633,200,84,170)):
            glass=illuminated_glass(studios.backlot_images['palace'],area)
            self.images.append(glass)
            group.append((glass,x+area[0],y+area[1],area[0]*.017,91,72))

        x,y=stage['starship']
        self.cockpit=CockpitInstruments(x,y)
        self.images.extend(self.cockpit.images)
        for cx,cy in ((350,151),(586,148),(1157,148),(1396,171),(1471,213)):
            group.append((lamp,x+cx-83,y+cy-93,cx*.012,85,58))
        for cx,cy in ((495,364),(519,364),(601,364),(636,364),(787,337),(889,337),
                      (1063,364),(1095,364),(1127,364),(1260,359)):
            group.append((dial,x+cx-21,y+cy-19,cx*.047,102,92))
        # Glints sit on the painted stars, leaving the cockpit ribs unlit.
        for cx,cy in ((89,79),(164,19),(300,56),(357,82),(444,62),(474,100),
                      (555,140),(709,28),(737,53),(801,91),(927,134),(971,93)):
            group.append((star,x+340+cx-9,y+155+cy-9,cx*.035,98,97))

        x,y=stage['miniature-city']
        for cx,cy in ((197,404),(312,398),(564,412),(806,416),(1414,412),(1570,409)):
            group.append((street,x+cx-35,y+cy-41,cx*.017,136,104))
        for cx,cy in ((219,340),(267,322),(520,281),(578,222),(608,125),(632,211),
                      (665,286),(786,306),(827,283),(1420,314),(1460,224),(1503,285)):
            group.append((dial,x+cx-21,y+cy-19,cx*.031,91,84))

    @staticmethod
    def draw(native,sources,left,top,time):
        for image,x,y,phase,mean,depth in sources:
            x+=left
            if x>=1920 or x+image.get_width()<=0:continue
            t=time*(1.65+.32*sin(phase))+phase
            pulse=.73*sin(t)+.19*sin(t*2.7)+.08*sin(t*6.3)
            native.blit_faded(image,(x,y+top),image.get_rect(),mean+depth*pulse)
