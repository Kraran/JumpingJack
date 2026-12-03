"""Level 12: authored stair flights, galleries and upper castle platforms."""
import random

ID=12
TITLE='LA TOUR DES CIMES'
WIDTH=LENGTH=1280
HEIGHT=14400
BASE_Y=HEIGHT-100
START=(400.,float(BASE_Y))
LAYOUT_VERSION=2
GALLERY_ROWS={23,47,71,87}


def make_castle_layout():
    flights=(
        (680,960,700,420,700,980,720,440,700,960,680,400,660,940,680,400),
        (660,920,660,400,740,1000,720,420,700,980,720,440,700,960,680,400),
        (660,920,660,400,660,940,680,420,700,980,720,980,640,280,560,860),
        (580,300,580,860,580,300,580,860,1120,840,560,280,560,840,560,280),
        (560,840,560,280,660,1000,760,460,700,980,720,440,700,960,680,400),
        (660,940,660,380,660,280,560,860,580,860,580,300,540,660,940),
    )
    # The lower flights are forgiving; the upper timberwork asks for higher
    # jumps. Four galleries interrupt the climb with a horizontal crossing.
    centers=[x for flight in flights for x in flight]
    rhythms=((140,150,135,145),(150,140,155,145),(145,160,150,155),
             (155,145,160,150),(160,150,165,155),(165,155,170,160))
    gaps=[0 if i in GALLERY_ROWS else rhythms[min(i//16,5)][i%4] for i in range(95)]
    correction=13900-sum(gaps)
    climbs=[i for i in range(95) if i not in GALLERY_ROWS]
    for n in range(abs(correction)):
        i=climbs[n%len(climbs)]
        gaps[i]+=1 if correction>0 else -1
    route=[];y=BASE_Y;previous=START[0]
    for i,(center,gap) in enumerate(zip(centers,gaps)):
        distance=abs(center-previous)
        if i in GALLERY_ROWS or i+1 in GALLERY_ROWS:limit=300
        elif i in (31,63):limit=360
        elif distance<190:limit=120
        elif distance<245:limit=180
        elif distance>310:limit=360
        else:limit=(300,360,240)[i%3]
        width=max(w for w in (120,180,240,300,360) if w<=limit and 80<=center-w/2 and center+w/2<=1200)
        y-=gap;route.append((round(center-width/2),y,width));previous=center
    branches=[]
    for i in sorted(set(range(5,95,5))|{21,53,81}):
        x,y,w=route[i];width=360 if i in (21,53,81) else (180,240,120)[i%3]
        same=[(a,b) for a,yy,b in route if yy==y]
        def separation(left,size,same=same):return min(max(a-left-size,left-a-b) for a,b in same)
        left=max((80,1200-width),key=lambda left:separation(left,width))
        if separation(left,width)<65:
            width=120;left=max((80,1080),key=lambda left:separation(left,width))
        branches.append((left,y,width,i))
    return tuple(route),tuple(branches)


LEDGES,BRANCHES=make_castle_layout()
SUMMIT=(640.,float(BASE_Y-139*101))
ROOF_LEFT,ROOF_RIGHT=64,880  # Open right-hand access for the final side jump.
CHECKPOINTS=tuple((float(LEDGES[i][0]+LEDGES[i][2]/2),float(LEDGES[i][1])) for i in (31,63))
MEDALLION=(float(LEDGES[90][0]+LEDGES[90][2]/2),float(LEDGES[90][1]-176))
BEETLES=tuple((float(400 if n%2 else 900),float(LEDGES[i][1]-55)) for n,i in enumerate(range(9,96,8)))
SCORPIONS=tuple((float(x+w/2),float(x+100),float(x+w-100),float(y),-1 if x<600 else 1)
               for x,y,w,i in BRANCHES if i in (21,53,81))
SPIKED_ROWS={5,10,15,20,25,40,45,50,55,60,75,80,85,90}
GYROSPHERES=tuple(next((float(cx),float(LEDGES[i][1]-65)) for cx in (640,320,960,200,1080)
    if not any(x-18<cx<x+w+18 and y-18<LEDGES[i][1]-65<y+50
               for x,y,w in LEDGES+tuple((x,y,w) for x,y,w,row in BRANCHES))) for i in (16,46,78,90))
VULTURES=CROCODILES=HOPLITES=TORCHES=()
VASES=(tuple((x+w/2,y) for x,y,w,row in BRANCHES if row in (30,35,65,70))+
       tuple((LEDGES[row][0]+(180 if row==87 else 80),LEDGES[row][1]) for row in (23,47,71,87)))


def camera_target(y):return max(0.,min(HEIGHT-720,y-432))
def progress(y):return max(0,min(100,round((BASE_Y-y)/(BASE_Y-SUMMIT[1])*100)))
def completed(hero):return hero.grounded and abs(hero.y-SUMMIT[1])<2 and ROOF_LEFT<=hero.x<=ROOF_RIGHT
def route_platforms(platforms):return list(platforms[4:5+len(LEDGES)])


def build(platform_type,exit_margin=96):
    platforms=[platform_type(64,BASE_Y,WIDTH-128,140,True,kind='bavarian_floor'),
               platform_type(0,-120,64,HEIGHT+300,True,kind='bavarian_wall'),
               platform_type(WIDTH-64,-120,64,HEIGHT+300,True,kind='bavarian_wall'),
               platform_type(64,-120,WIDTH-128,120,True,kind='bavarian_ceiling')]
    platforms += [platform_type(x,y,w,32,kind='bavarian_oak_ledge' if y<4900 else 'bavarian_ledge') for x,y,w in LEDGES]
    platforms.append(platform_type(ROOF_LEFT,SUMMIT[1],ROOF_RIGHT-ROOF_LEFT,32,kind='bavarian_roof'))
    platforms += [platform_type(x,y,w,32,spiked=i in SPIKED_ROWS,kind='bavarian_oak_ledge' if y<4900 else 'bavarian_ledge') for x,y,w,i in BRANCHES]
    rng=random.Random(91213)
    gems=[]
    for p in platforms[4:]:
        for f in rng.choice(((),(.5,),(.28,.72))):gems.append((p.x+p.w*f,p.y-42))
    gems += [(240.,BASE_Y-42),(1000.,BASE_Y-42)]
    return platforms,gems
