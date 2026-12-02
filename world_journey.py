"""Geographic world progression and time-based route/zoom transition."""
from dataclasses import dataclass
import math

INTRO=.45
TRACE=2.60
ZOOM=2.30
HOLD=1.15
DURATION=INTRO+TRACE+ZOOM+HOLD
MAX_ZOOM=4.


@dataclass(frozen=True)
class Destination:
    city:str
    country:str
    latitude:float
    longitude:float
    offset:tuple


DESTINATIONS=(
    Destination('GIZEH','ÉGYPTE',29.979,31.134,(26,16)),
    Destination('ATHÈNES','GRÈCE',37.98376,23.72784,(26,-40)),
    Destination('NEUSCHWANSTEIN','BAVIÈRE',47.5575,10.7494,(-148,-52)),
    Destination('NEW YORK','ÉTATS-UNIS',40.7128,-74.006,(-32,-52)),
    Destination('HOLLYWOOD','CALIFORNIE',34.10167,-118.32667,(-168,22)),
)


def project(longitude,latitude):
    """Equirectangular atlas: -180..180 longitude, +85..-60 latitude."""
    return (longitude+180)/360,(85-latitude)/145


def smooth(value):
    value=max(0.,min(1.,value));return value*value*(3-2*value)


def route(source,target,count=129):
    """Great-circle positions; the four campaign legs never cross the date line."""
    def vector(place):
        lat,lon=math.radians(place.latitude),math.radians(place.longitude)
        return math.cos(lat)*math.cos(lon),math.cos(lat)*math.sin(lon),math.sin(lat)
    a,b=vector(DESTINATIONS[source]),vector(DESTINATIONS[target])
    angle=math.acos(max(-1.,min(1.,sum(x*y for x,y in zip(a,b)))))
    points=[]
    for index in range(count):
        t=index/(count-1)
        p=tuple((math.sin((1-t)*angle)*x+math.sin(t*angle)*y)/math.sin(angle) for x,y in zip(a,b))
        points.append(project(math.degrees(math.atan2(p[1],p[0])),math.degrees(math.atan2(p[2],math.hypot(p[0],p[1])))))
    return tuple(points)


class WorldJourney:
    def __init__(self):self.cancel()
    def cancel(self):self.source=0;self.target=1;self.elapsed=0.;self.active=False
    def begin(self,source,target):
        if (type(source) is not int or type(target) is not int or not 0<=source<target<len(DESTINATIONS)
                or target!=source+1):
            raise ValueError('Trajet de monde invalide')
        self.source=source;self.target=target;self.elapsed=0.;self.active=True
    def begin_intro(self):
        self.source=self.target=0;self.elapsed=0.;self.active=True
    @property
    def introducing(self):return self.source==self.target
    @property
    def duration(self):return INTRO+ZOOM+HOLD if self.introducing else DURATION
    @property
    def progress(self):return smooth((self.elapsed-INTRO)/TRACE)
    @property
    def zoom_progress(self):return smooth((self.elapsed-INTRO-(0 if self.introducing else TRACE))/ZOOM)
    @property
    def can_skip(self):return self.active and self.elapsed>=INTRO
    def update(self,dt):
        if not self.active:return False
        self.elapsed=min(self.duration,self.elapsed+max(0.,dt))
        return self.elapsed>=self.duration-1e-9
    def camera(self,size):
        # Return a float source rectangle; renderer and markers use its rounded form.
        p=self.zoom_progress;zoom=1+(MAX_ZOOM-1)*p
        u,v=project(DESTINATIONS[self.target].longitude,DESTINATIONS[self.target].latitude)
        w,h=size[0]/zoom,size[1]/zoom
        cx=size[0]*(.5+(u-.5)*p);cy=size[1]*(.5+(v-.5)*p)
        return max(0.,min(size[0]-w,cx-w/2)),max(0.,min(size[1]-h,cy-h/2)),w,h
