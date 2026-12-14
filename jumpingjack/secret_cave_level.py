"""Optional A/B/C cave beneath level 03; campaign numbering stays unchanged."""
LENGTH=13200
START=(160.,620.)
GROUND=620
CHECKPOINTS=()
ENTRY=(3500,3740)
RETURN=(3810.,620.)
EXIT_X=13020
BEETLES=VULTURES=CROCODILES=GYROSPHERES=HOPLITES=VASES=()
MEDALLIONS=((2820.,145.),(7380.,145.),(11750.,145.))
MEDALLION=MEDALLIONS[0]
FLOORS=((0,1600),(1840,3300),(3540,5150),(5390,7000),
        (7240,8850),(9090,10700),(10940,LENGTH+128))
LEDGES=((500,490,240),(1100,405,240),
        (2010,490,180),(2260,355,300),(2530,220,140),(2770,190,100),
        (3860,490,240),(4370,360,240),(4950,480,240),
        (5700,480,240),(6150,355,240),(6640,490,180),(6880,350,300),
        (7120,215,120),(7330,190,100),
        (7800,470,240),(8350,335,240),(9510,480,240),(10030,350,240),
        (11080,490,180),(11230,355,300),(11470,220,140),(11700,190,100),
        (12300,480,240))
SPIKED=()
SECTIONS=(('A',0,4400),('B',4400,8800),('C',8800,LENGTH))


def _scorpions():
    result=[]
    for index,(left,right) in enumerate(FLOORS):
        positions=(900,1350) if index==0 else tuple(left+x for x in
                    ((300,800,1350,1750) if index==6 else (400,850,1250)))
        result.extend((x,max(left+80,x-75),min(right-80,x+75),620,-1) for x in positions)
    result.extend(((2490,2430,2510,355,-1),(7100,7030,7150,350,-1),(11460,11390,11500,355,-1)))
    return tuple(result)


SCORPIONS=_scorpions()


def entry_cover(platform_type):
    return platform_type(ENTRY[0],GROUND,ENTRY[1]-ENTRY[0],140,True,kind='secret_rubble')


def build(platform_type):
    platforms=[platform_type(a,GROUND,b-a,140,True,kind='cave_floor') for a,b in FLOORS]
    platforms += [platform_type(x,y,w,32,kind='cave_ledge') for x,y,w in LEDGES]
    platforms.append(platform_type(0,-300,LENGTH+128,300,True,kind='temple_ceiling'))
    gems=[(a+120+60*i,570) for a,b in FLOORS for i in range(8)]
    gems += [(x+w*f,y-42) for x,y,w in LEDGES for f in (.28,.72)]
    return platforms,gems
