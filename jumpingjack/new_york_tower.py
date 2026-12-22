"""Independent deterministic vertical route through Manhattan's steel crown."""
import random

ID=16
TITLE='LA COURONNE DE MANHATTAN'
WIDTH=LENGTH=1280
HEIGHT=14400
BASE_Y=HEIGHT-100
START=(400.,float(BASE_Y))
LAYOUT_VERSION=2
RNG_SEED=161316
SECTIONS=(('Escaliers de maintenance',0,31),('Mezzanines du puits central',32,63),
          ('Charpente et couronnement',64,95))
HORIZONTAL_ROWS={15,31,47,63,79,87}


def make_city_layout():
    # Authored runs, reversals and six two-piece horizontal landings. Unlike the
    # temple/castle generator, every storey has its own architectural rhythm.
    blocks=(
        (620,900,1080,800,520,240,480,760,1040,780,500,640,800,1080,860,500),
        (380,180,460,740,1020,760,480,200,480,760,1040,780,500,220,500,860),
        (1080,820,560,300,580,860,1120,840,560,280,560,840,460,180,540,900),
        (620,340,620,900,620,340,620,900,620,340,620,900,620,340,620,980),
        (700,420,180,460,740,1020,740,460,180,460,740,1020,740,1000,740,380),
        (660,940,660,380,660,940,660,300,580,860,1100,820,540,660,940),
    )
    rhythms=((150,170,145,160),(165,145,175,150),(135,170,150,175),
             (170,145,160,155),(150,175,140,165),(165,150,170,145))
    centers=[x for block in blocks for x in block]
    gaps=[0 if i in HORIZONTAL_ROWS else rhythms[min(i//16,5)][i%4] for i in range(95)]
    correction=sum(gaps)-13900
    assert 0<=correction<=sum(max(0,gap-130) for gap in gaps)
    while correction:
        for i in range(len(gaps)):
            if i not in HORIZONTAL_ROWS and correction and gaps[i]>130:
                gaps[i]-=1;correction-=1
    route=[];y=BASE_Y;previous=START[0]
    widths=(120,180,240,300,360)
    for i,(center,gap) in enumerate(zip(centers,gaps)):
        distance=abs(center-previous)
        if i in HORIZONTAL_ROWS or i+1 in HORIZONTAL_ROWS:width=360
        elif i in (21,53,81):width=240
        else:
            limit=120 if distance<190 else 180 if distance<245 else (240,300,360)[i%3]
            width=max(w for w in widths if w<=limit and 80<=center-w/2 and center+w/2<=1200)
        y-=gap;route.append((round(center-width/2),y,width));previous=center
    branches=[]
    for i in sorted(set(range(5,95,5))|{21,53,81}):
        x,y,w=route[i];width=360 if i in (21,53,81) else (120,180,240)[i%3]
        same=[(a,b) for a,yy,b in route if yy==y]
        def separation(left,size,same=same):return min(max(a-left-size,left-a-b) for a,b in same)
        left=max((80,1200-width),key=lambda left:separation(left,width))
        if separation(left,width)<65:
            width=120;left=max((80,1080),key=lambda left:separation(left,width))
        branches.append((left,y,width,i))
    return tuple(route),tuple(branches)


LEDGES,BRANCHES=make_city_layout()
SUMMIT=(640.,float(BASE_Y-139*101))
TERRACE_LEFT=64
TERRACE_RIGHT=880  # Keep the right-hand shaft open for the last ascending jump.
CHECKPOINTS=tuple((float(LEDGES[i][0]+LEDGES[i][2]/2),float(LEDGES[i][1])) for i in (31,63))
MEDALLION=(float(LEDGES[90][0]+LEDGES[90][2]/2),float(LEDGES[90][1]-176))
BEETLES=tuple((float(400 if n%2 else 900),float(LEDGES[i][1]-55)) for n,i in enumerate(range(9,96,8)))
SCORPIONS=tuple((float(x+w/2),float(x+100),float(x+w-100),float(y),-1 if x<600 else 1)
               for x,y,w,i in BRANCHES if i in (21,53,81))
SPIKED_ROWS=set(range(5,95,5))  # Enemy balconies and the main climbing route stay clear.
GYROSPHERES=tuple(next((float(cx),float(LEDGES[i][1]-65)) for cx in (640,320,960,200,1080)
    if not any(x-18<cx<x+w+18 and y-18<LEDGES[i][1]-65<y+50
               for x,y,w in LEDGES+tuple((x,y,w) for x,y,w,row in BRANCHES))) for i in (20,44,68,92))
TITAN_INDEX=len(GYROSPHERES)-1
VULTURES=CROCODILES=HOPLITES=TORCHES=()
VASES=tuple((LEDGES[row][0]+offset,LEDGES[row][1])
            for row,offset in ((15,80),(14,80),(30,80),(47,250),(61,80),(79,180),(87,80),(88,80)))


def camera_target(y):return max(0.,min(HEIGHT-720,y-432))
def progress(y):return max(0,min(100,round((BASE_Y-y)/(BASE_Y-SUMMIT[1])*100)))
def completed(hero):return hero.grounded and abs(hero.y-SUMMIT[1])<2 and abs(hero.x-SUMMIT[0])<135
def route_platforms(platforms):return list(platforms[4:5+len(LEDGES)])


def build(platform_type,exit_margin=96):
    platforms=[platform_type(64,BASE_Y,WIDTH-128,140,True,kind='city_floor'),
               platform_type(0,-120,64,HEIGHT+300,True,kind='city_wall'),
               platform_type(WIDTH-64,-120,64,HEIGHT+300,True,kind='city_wall'),
               platform_type(64,-120,WIDTH-128,120,True,kind='city_ceiling')]
    platforms += [platform_type(x,y,w,32,kind='city_stone' if i in (31,63) else 'city_maintenance')
                  for i,(x,y,w) in enumerate(LEDGES)]
    platforms.append(platform_type(TERRACE_LEFT,SUMMIT[1],TERRACE_RIGHT-TERRACE_LEFT,32,kind='city_roof'))
    platforms += [platform_type(x,y,w,32,spiked=i in SPIKED_ROWS,kind='city_maintenance') for x,y,w,i in BRANCHES]
    rng=random.Random(RNG_SEED)
    gems=[(p.x+p.w*f,p.y-42) for p in platforms[4:] for f in rng.choice(((),(.5,),(.28,.72)))]
    gems += [(240.,BASE_Y-42),(1000.,BASE_Y-42)]
    return platforms,gems
