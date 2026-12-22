"""Optional Olympus above 08: cloud stairs, ambrosia gardens, immortal palace."""
LENGTH=13200
START=(160.,620.)
GROUND=620
CHECKPOINTS=()
ENTRY=(10440,10680)
RETURN=(10680.,295.)
EXIT_X=13020
BEETLES=VULTURES=CROCODILES=SCORPIONS=SPIKED=()
PROP_KIND='amphora'
VASES=((620,490),(1050,620),(2430,620),(3980,490),(4540,620),
       (5820,480),(6390,620),(8240,620),(9630,480),(10090,620),
       (11530,620),(12420,480))
GYROSPHERES=((4120.,300.),(8150.,280.),(12200.,300.))
MEDALLIONS=((2820.,145.),(7520.,145.),(11870.,145.))
MEDALLION=MEDALLIONS[0]
SECTIONS=(('A',0,4400),('B',4400,8800),('C',8800,LENGTH))
FLOORS=((0,1600),(1840,3300),(3540,5150),(5390,7000),
        (7240,8850),(9090,10700),(10940,LENGTH+128))
LEDGES=((500,490,240),(1100,405,240),
        (2010,490,180),(2260,355,300),(2530,220,140),(2770,190,100),
        (3860,490,240),(4370,360,240),(4950,480,240),
        (5700,480,240),(6150,355,240),(6640,490,180),(6880,350,300),
        (7120,215,120),(7470,190,100),
        (7800,470,240),(8350,335,240),(9510,480,240),(10030,350,240),
        (11080,490,180),(11230,355,300),(11470,220,140),(11820,190,100),
        (12300,480,240))
MEDAL_ROUTES=((1840,(2010,2260,2530,2770)),(5390,(6640,6880,7120,7470)),
              (10940,(11080,11230,11470,11820)))


def _guards():
    guards=[]
    for index,(left,right) in enumerate(FLOORS):
        positions=(850,1250) if index==0 else (left+350,left+800,left+1200)
        if index==6:positions+=(left+1750,)
        for n,x in enumerate(positions):
            guards.append((x,x-90,min(right-60,x+90),left,right,GROUND,-1 if n%2==0 else 1))
    guards.extend(((2460,2300,2490,2260,2560,355,-1),
                   (7050,6950,7120,6880,7180,350,-1),
                   (11420,11290,11470,11230,11530,355,-1)))
    return tuple(guards)


HOPLITES=_guards()


def seal_platforms(platforms):
    """Remove the optional upper launch ledge, retaining the ordinary 08 route."""
    return [p for p in platforms if (p.x,p.y,p.w)!=(10440,0,240)]


def build(platform_type):
    platforms=[platform_type(a,GROUND,b-a,140,True,kind='olympus_floor') for a,b in FLOORS]
    platforms += [platform_type(x,y,w,32,kind='olympus_ledge') for x,y,w in LEDGES]
    gems=[(a+120+60*i,570) for a,b in FLOORS for i in range(8)]
    gems += [(x+w*f,y-42) for x,y,w in LEDGES for f in (.28,.72)]
    return platforms,gems
