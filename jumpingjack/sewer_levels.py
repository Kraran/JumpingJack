"""The four East River sewer routes and their finite energy budgets."""
from dataclasses import dataclass
from jumpingjack.new_york_levels import LEVELS as CITY

ENTRY_LEFT=CITY[13].FLOORS[-2][1]
ENTRY_RIGHT=CITY[13].FLOORS[-1][0]
ENTRY_CAMERA=(ENTRY_LEFT+ENTRY_RIGHT)/2-640
DESCENT_EXIT_X=1296.
TITLES=('LE PUITS DES QUAIS','LE GRAND COLLECTEUR','LA STATION DES POMPES','LE PUITS DU MONTE-CHARGE')
EN_TITLES=('THE QUAY SHAFT','THE MAIN SEWER','THE PUMPING STATION','THE FREIGHT SHAFT')
EMPTY=()


def title(stage,language):
    return (TITLES if language=='fr' else EN_TITLES)[stage-1]


@dataclass(frozen=True)
class SewerLevel:
    stage:int
    LENGTH:int
    HEIGHT:int
    START:tuple
    FLOORS:tuple
    LEDGES:tuple
    CROCODILES:tuple
    GYROSPHERES:tuple
    GEMS:tuple
    HOPLITES:tuple=()
    MEDALLIONS:tuple=()
    SPIKED:tuple=()
    SCORPIONS:tuple=()
    TITAN_INDEX:int|None=None
    CHECKPOINTS=BEETLES=VULTURES=TORCHES=EMPTY
    PROP_KIND='tank'

    @property
    def VASES(self):
        return {
            1:((510,1500),(990,2200),(540,2900),(1000,4170),(650,5410),(690,6255)),
            2:((920,620),(2510,620),(3900,620),(4990,480),(6220,485),(6780,440)),
            3:((890,620),(2490,620),(3460,470),(4140,620),(5440,620),(6280,485)),
            4:((590,6255),(630,5410),(280,4170),(740,2900),(770,1500)),
        }[self.stage]
    MEDALLION=(0,0)
    LAYOUT_VERSION=1

    @property
    def vertical(self):return self.stage in (1,4)

    @property
    def BASE_Y(self):return self.HEIGHT-100

    def camera_target(self,y):
        lead=432
        # Blend the entrance framing into the normal tower lead.
        if self.stage==1:lead=620-188*max(0,min(1,(y-880)/320))
        return max(0,min(self.HEIGHT-720,y-lead))

    def progress(self,y):
        if self.stage==1:return max(0,min(100,round((y-620)/(self.BASE_Y-620)*100)))
        return max(0,min(100,round((self.BASE_Y-y)/(self.BASE_Y-self.LEDGES[-1][1])*100)))

    def completed(self,hero):
        if not hero.grounded:return False
        if self.stage==1:return hero.y==self.BASE_Y and hero.x>=DESCENT_EXIT_X
        if self.stage==4:
            x,y,w=self.LEDGES[-1]
            return hero.y==y and abs(hero.x-(x+w/2))<59
        return hero.x>=self.LENGTH+44

    def build(self,kind):
        floors=[kind(a,y,b-a,140,True,kind='sewer_floor') for a,b,y in self.FLOORS]
        if self.vertical:
            floors.append(kind(0,-400,64,self.HEIGHT+450,True,kind='sewer_wall'))
            right_height=self.BASE_Y+260 if self.stage==1 else self.HEIGHT+450
            floors.append(kind(1216,-400,64,right_height,True,kind='sewer_wall'))
        floors += [kind(x,y,w,32,kind='city_steel',spiked=(x,y,w) in self.SPIKED)
                   for x,y,w in self.LEDGES]
        if self.vertical:
            floors += [kind(x,y,w,32,kind='city_steel',spiked=True) for x,y,w in self.SPIKED]
        return floors,list(self.GEMS)


def crocodile(x,y,left,right,facing=-1):
    return (x,max(left+64,x-90),min(right-64,x+90),left,right,y,facing)


def tower(stage):
    from jumpingjack.hades_levels import LEVELS as HADES
    height=7200
    # The approved tower's physically audited span sequence supplies jump
    # distances. The shafts select different portions and are traversed in
    # opposite directions.
    spine=list(HADES[4].LEDGES[:-4])
    if stage==4:
        ledges=tuple((1280-x-w,y+600,w) for x,y,w in spine)
        ledges+=((815,1050,300),(395,900,360),
                 (64,750,300),(445,610,300),(824,470,360),(510,327,240))
        start=(280.,height-100.)
    else:
        ledges=tuple((x,y+600,w) for x,y,w in spine[:-1])
        # A catching shelf directly below the quay mouth.
        ledges+=((400,1230,480),)
        start=(640.,1230.)
    if stage==1:
        crocs=(crocodile(730,height-100,480,980,-1),)
        floor_right=1360
    else:
        crocs=(crocodile(910,height-100,660,1216,-1),)
        floor_right=1280
    side=64 if stage==1 else 976
    spiked=tuple((side,y,180) for y in ((1710,3200,4500,5620) if stage==1 else (1800,3140,4700,5840)))
    site_indices=(1,8,16,23,30,38)
    gems=tuple((ledges[i][0]+ledges[i][2]*.5,ledges[i][1]-45) for i in site_indices)
    gyros=((635.,3690.),(872.,2470.)) if stage==1 else ((575.,5100.),(685.,1710.),(968.,245.))
    patrols=(7,21) if stage==1 else (14,34)
    scorpions=tuple((x+w/2,x+64,x+w-64,y,(-1 if i%2==0 else 1))
                   for i,(x,y,w) in enumerate(ledges[index] for index in patrols))
    return SewerLevel(stage,1280,height,start,((0,floor_right,height-100),),ledges,crocs,gyros,gems,
                      SPIKED=spiked,SCORPIONS=scorpions,TITAN_INDEX=2 if stage==4 else None)


def horizontal(stage):
    length=7080 if stage==2 else 7780
    banks=((0,1390),(1600,2740),(2970,4270),(4500,5580),(5800,length+128))
    floors=tuple((a,b,620) for a,b in banks)
    ledges=tuple((b-45,515,300) for _,b in banks[:-1])
    ledges+=((440,485,300),(1010,398,240),(1970,470,300),(2430,365,240),
             (3350,470,360),(3980,375,240),(4900,480,300),(5340,365,240),
             (6070,485,300),(6600,440,360))
    # The outer banks stay open while threats occupy separated patrol areas.
    crocs=tuple(crocodile(a+offset,620,max(a,a+offset-245),min(b,a+offset+250))
                for i,(a,b) in enumerate(banks)
                for offset in ((520,1100) if i==0 else (225,635,955) if i in (2,4) else (230,780)))
    guards=();medals=()
    if stage==3:
        crocs+=tuple(crocodile(x,620,x-140,x+200,1) for x in (3570,5240))
        guards=((6830,6770,6950,6540,7150,620,-1),
                (7080,6860,7150,6670,7280,620,-1),
                (7390,7240,7460,7090,7570,430,-1))
        ledges=ledges[:-1]+((6720,515,240),(7090,430,480))
        medals=((7215.,387.),(7335.,365.),(7455.,387.))
    relocated=(520,2380,3925) if stage==2 else (520,2380,5280)
    crocs=tuple(croc for croc in crocs if croc[0] not in relocated)
    perches=(ledges[4],ledges[6],ledges[8 if stage==2 else 10])
    removed=(1100,3195,4730,6755) if stage==2 else (1830,3605,3570)
    crocs=tuple(croc for croc in crocs if croc[0] not in removed)
    crocs+=tuple(crocodile(x+w/2,y,x,x+w,1 if i%2 else -1)
                 for i,(x,y,w) in enumerate(perches))
    spiked=tuple(ledges[i] for i in ((5,9,11) if stage==2 else (5,7,11)))
    ground_gems=tuple((a+d,575) for a,b in banks for d in (310,780) if a+d<b-40)
    ledge_gems=tuple((x+w/2,y-42) for x,y,w in ledges[:14 if stage==3 else 11])
    gems=ground_gems+ledge_gems
    if stage==3:gems+=((6490,574),(6670,574))
    gems+=((610,575),(1850,575),(3460,575),(5520,575))
    gyros=((2490.,330.),(5150.,435.)) if stage==2 else ((2540.,280.),(6060.,350.))
    return SewerLevel(stage,length,720,(160.,620.),floors,ledges,crocs,gyros,gems,guards,medals,spiked)


LEVELS={1:tower(1),2:horizontal(2),3:horizontal(3),4:tower(4)}
