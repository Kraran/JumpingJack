"""Four optional Hades stages, using existing hero and enemy models."""
from dataclasses import dataclass

TITLES=('LES RIVES DU STYX','LES FORGES DES DAMNÉS','LA NÉCROPOLE DES OMBRES','LA TOUR DU TARTARE')


@dataclass(frozen=True)
class HadesLevel:
    stage:int
    LENGTH:int
    HEIGHT:int
    START:tuple
    FLOORS:tuple
    LEDGES:tuple
    CHECKPOINTS:tuple
    MEDALLION:tuple
    HOPLITES:tuple=()
    SCORPIONS:tuple=()
    GYROSPHERES:tuple=()
    LINTELS:tuple=()
    BEETLES=VULTURES=CROCODILES=SPIKED=TORCHES=()
    PROP_KIND='reliquary'

    @property
    def VASES(self):
        return {
            1:((670,490),(2200,620),(3680,620),(4880,485),(5220,620),(6780,620)),
            2:((750,490),(2360,620),(4040,620),(5420,485),(5720,620),(7350,620)),
            3:((610,490),(2040,620),(2980,490),(4520,490),(5930,480)),
            4:((620,5940),(630,5100),(1000,3570),(630,2560),(620,1455)),
        }[self.stage]
    GROUND=620
    LAYOUT_VERSION=1

    @property
    def MEDALLIONS(self):return (self.MEDALLION,)

    @property
    def BASE_Y(self):return self.HEIGHT-100

    @property
    def SUMMIT(self):
        x,y,w=self.LEDGES[-1]
        return (x+w/2,y)

    def camera_target(self,y):return max(0.,min(self.HEIGHT-720,y-720*.60))

    def progress(self,y):return max(0,min(100,round((self.BASE_Y-y)/(self.BASE_Y-self.SUMMIT[1])*100)))

    def completed(self,hero):
        return hero.grounded and abs(hero.y-self.SUMMIT[1])<2 and abs(hero.x-self.SUMMIT[0])<54

    def build(self,kind):
        if self.stage==4:
            platforms=[kind(0,self.BASE_Y,1280,100,True,kind='hades_floor'),
                       kind(0,-300,80,self.HEIGHT+400,True,kind='hades_wall'),
                       kind(1200,-300,80,self.HEIGHT+400,True,kind='hades_wall')]
        else:
            platforms=[kind(a,620,b-a,140,True,kind='hades_floor') for a,b in self.FLOORS]
            platforms.append(kind(0,-300,self.LENGTH+128,300,True,kind='temple_ceiling'))
        platforms += [kind(x,y,w,32,kind='hades_ledge') for x,y,w in self.LEDGES]
        platforms += [kind(x,y,w,32,True,kind='hades_lintel') for x,y,w in self.LINTELS]
        gems=[(a+100+60*i,570) for a,b in self.FLOORS for i in range(max(0,int((b-a-180)//120)))] if self.stage!=4 else [(180+i*60,self.BASE_Y-45) for i in range(10)]
        gems += [(x+w*f,y-42) for x,y,w in self.LEDGES for f in (.28,.72)]
        return platforms,gems


def horizontal(stage):
    floors=((0,1320),(1540,2800),(3020,4300),(4520,5900),(6120,7328))
    ledges=((520,490,300),(1010,370,240),(1730,485,300),(2240,350,240),
            (3180,490,240),(3470,355,240),(3760,220,180),(4100,490,180),
            (4730,485,300),(5240,350,240),(6220,480,300),(6660,350,240))
    length=7200;medal=(3850.,175.);lintels=()
    if stage==2:
        length=7600;floors=((0,1440),(1660,3120),(3340,4800),(5020,6480),(6700,7728))
        ledges=((600,490,300),(1120,370,240),(1850,485,300),(2410,350,240),
                (3510,490,240),(3800,355,240),(4090,220,180),(4600,490,180),
                (5270,485,300),(5810,350,240),(6860,480,300),(7200,350,240))
        medal=(4180.,175.)
    elif stage==3:
        floors=((0,1180),(1380,2540),(2740,3940),(4140,5360),(5560,6460),(6660,7328))
        ledges=((460,490,300),(960,370,240),(1580,485,300),(2150,350,240),
                (2860,490,240),(3150,355,240),(3440,220,180),(3760,490,180),
                (4400,490,240),(4700,405,360),(5780,480,300),(6740,350,240))
        medal=(3530.,175.);lintels=((4780,528,240),)
    soldiers=[];scorpions=[]
    for index,(a,b) in enumerate(floors):
        for offset in ((780,1080) if index==0 else (420,900)):
            x=min(b-100,a+offset)
            if stage==2:scorpions.append((x,x-90,min(b-60,x+90),620,-1))
            else:soldiers.append((x,x-90,min(b-60,x+90),a,b,620,-1))
    x,y,w=ledges[3] if stage==2 else ledges[5]
    soldiers.append((x+w/2,x+60,x+w-60,x,x+w,y,-1))
    gyros=((2480.,280.),(5050.,300.),(6490.,270.)) if stage==3 else ()
    if stage==3:
        # Near the midpoint, between the two patrols on the central bank.
        checkpoints=((3450.,620.),)
    else:
        checkpoints=((floors[2][0]+150.,620.),(floors[-1][0]+200.,620.))
    return HadesLevel(stage,length,720,(160.,620.),floors,ledges,
                      checkpoints,medal,
                      tuple(soldiers),tuple(scorpions),gyros,lintels)


def tower():
    # Short central steps alternate with
    # longer galleries so the player can cross the shaft in either direction.
    route=(
        (80,6370,360),(560,6220,240),(920,6095,280),(470,5940,300),(80,5800,240),
        (450,5655,480),(140,5535,180),(450,5375,360),(960,5240,240),(450,5100,360),
        (80,4945,240),(440,4810,420),(980,4680,220),(570,4525,280),(80,4400,360),
        (590,4245,300),(1000,4120,200),(430,3975,420),(80,3840,240),(440,3700,240),
        (820,3570,360),(380,3410,300),(80,3290,180),(400,3145,240),(780,3000,420),
        (460,2845,180),(80,2710,260),(480,2560,300),(910,2430,240),(300,2300,480),
        (900,2160,300),(540,2005,220),(80,1875,360),(580,1725,180),(890,1600,300),
        (470,1455,300),(80,1320,300),(510,1170,240),(880,1045,300),(270,900,480),
        # The last two balconies offer a choice of approaches to the threshold.
        (900,750,240),(480,610,300),(80,465,280),(910,460,240),(497,318,300),
    )
    soldiers=[]
    for i in (5,11,17,24,32,39):
        x,y,w=route[i]
        facing=1 if route[i-1][0]>x else -1
        soldiers.append((x+w/2,x+90,x+w-90,x,x+w,y,facing))
    alcove=(80,route[36][1]-170,180)
    all_ledges=route[:-1]+(alcove,)+route[-1:]
    checkpoints=tuple((x+w-90.,float(y)) for x,y,w in (route[14],route[29]))
    gyros=tuple((float(x),route[i][1]-60.) for i,x in
                ((3,210),(9,1060),(21,160),(27,1050),(36,1040)))
    return HadesLevel(4,1280,6600,(280.,6500.),((0,1280),),all_ledges,
                      checkpoints,(170.,alcove[1]-45),tuple(soldiers),(),
                      gyros)


LEVELS={1:horizontal(1),2:horizontal(2),3:horizontal(3),4:tower()}
