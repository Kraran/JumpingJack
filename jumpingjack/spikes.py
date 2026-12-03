"""Downward blades: upward sweeps against their opaque rendered contour."""
from pathlib import Path
import math
import pygame as pg
from jumpingjack.gpu_render import SCALE

SPIKE_DEPTH=26.
SPIKE_PITCH=24.
SPIKED_PLATFORM_X=(5220,6040,6900,8190)
CITY_SPIKE_KINDS=frozenset(('city_steel','city_stone','city_maintenance','film_marquee','film_wood','film_catwalk'))
COLLISION_ALPHA=96  # Ignore the soft transparent fringe around the painted metal.
_blade_profiles={}
_city_profiles={}


def prepare_blade_profile(image):
    """Precompute the lowest solid pixel in each native column while loading."""
    width,height=image.get_size()
    if width not in _blade_profiles:
        _blade_profiles[width]=tuple(next((y+1 for y in range(height-1,-1,-1)
            if image.get_at((x,y)).a>=COLLISION_ALPHA),None) for x in range(width))
    return _blade_profiles[width]


def blade_profile(width):
    if width not in _blade_profiles:
        # Standalone geometry audits have no sprite loader. A running game has
        # already prepared every used width in its resident sprite atlases.
        source=pg.image.load(str(Path(__file__).resolve().parents[1]/'assets/platform-spike-v1.png'))
        tooth=source.subsurface(source.get_bounding_rect(min_alpha=32))
        prepare_blade_profile(pg.transform.smoothscale(tooth,(width,round(SPIKE_DEPTH*SCALE))))
    return _blade_profiles[width]


def prepare_city_profile(kind,width,image):
    """Read the finished composite, including the extended mounting caps."""
    _city_profiles[kind,width]=tuple(next((y+1-48 for y in range(image.get_height()-1,47,-1)
        if image.get_at((x,y)).a>=COLLISION_ALPHA),None) for x in range(image.get_width()))


def city_profile(kind,width):
    if (kind,width) not in _city_profiles:
        # Physics-only audits prepare the same small platform atlases, without
        # loading backgrounds, opening a window or creating GPU textures.
        from jumpingjack.new_york_art import CityPlatforms
        assets=Path(__file__).resolve().parents[1]/'assets'
        if kind.startswith('film_'):
            CityPlatforms(pg.image.load(str(assets/'hollywood-platforms-v1.png')),
                          pg.image.load(str(assets/'platform-spike-v1.png')),
                          ('film_marquee','film_wood','film_catwalk'))
        else:
            CityPlatforms(pg.image.load(str(assets/'new-york-platforms-v2.png')),
                          pg.image.load(str(assets/'platform-spike-v1.png')))
    return _city_profiles[kind,width]


def _profile_contact(profile,origin,base,x,old_top,new_top):
    first=max(0,math.floor((x-15-origin)*SCALE))
    last=min(len(profile),math.ceil((x+15-origin)*SCALE))
    nearest=None
    for column in range(first,last):
        bottom=profile[column]
        if bottom is None:continue
        edge=base+bottom/SCALE
        if old_top>=edge-.001 and new_top<=edge:
            if nearest is None or edge>nearest:nearest=edge
    return nearest


def tooth_spans(width,missing=1):
    original_count=max(1,int(width/SPIKE_PITCH));pitch=width/original_count
    count=max(1,original_count-missing)
    offset=(width-count*pitch)/2
    for index in range(count):
        yield offset+index*pitch+2,offset+(index+1)*pitch-2


def teeth(platform):
    missing=2 if platform.kind in CITY_SPIKE_KINDS else 1
    for left,right in tooth_spans(platform.w,missing):yield platform.x+left,platform.x+right


def upward_contact(platform,x,old_top,new_top):
    """Vertical sweep against the opaque lower silhouette, not a triangle/box.

    Horizontal movement is handled first by the platform solver; entering from
    a side while already above an edge never counts as crossing it from below.
    """
    if new_top>=old_top:return None
    base=platform.y+platform.h;nearest=None
    if new_top>base+SPIKE_DEPTH or old_top<base:return None
    if platform.x+platform.w<=x-15 or platform.x>=x+15:return None
    if platform.kind in CITY_SPIKE_KINDS:
        return _profile_contact(city_profile(platform.kind,platform.w),platform.x,base,x,old_top,new_top)
    for left,right in teeth(platform):
        # Match the local pixel rounding used to build the atlas, independent
        # of camera phase or the platform's absolute world coordinate.
        a=round((left-platform.x)*SCALE);b=round((right-platform.x)*SCALE)
        if platform.x+b/SCALE<=x-15 or platform.x+a/SCALE>=x+15:continue
        edge=_profile_contact(blade_profile(b-a),platform.x+a/SCALE,base,x,old_top,new_top)
        if edge is not None and (nearest is None or edge>nearest):nearest=edge
    return nearest


class SpikeSprites:
    def __init__(self,path,widths):
        source=pg.image.load(str(path)).convert_alpha()
        if source.get_at((0,0)).a>8:raise ValueError(f'{path.name}: fond non transparent')
        bounds=source.get_bounding_rect(min_alpha=32)
        if not bounds.w:raise ValueError(f'{path.name}: pic vide')
        tooth=source.subsurface(bounds);height=round(SPIKE_DEPTH*SCALE)
        self.atlas=pg.Surface((round(max(widths)*SCALE),height*len(widths)),pg.SRCALPHA).convert_alpha()
        self.areas={}
        for row,width in enumerate(widths):
            area=pg.Rect(0,row*height,round(width*SCALE),height)
            for begin,end in tooth_spans(width):
                left=round(begin*SCALE);right=round(end*SCALE)
                image=pg.transform.smoothscale(tooth,(right-left,height))
                prepare_blade_profile(image)
                self.atlas.blit(image,(left,row*height))
            self.areas[width]=area

    @property
    def images(self):return [self.atlas]

    def draw(self,canvas,platform,cam):
        destination=canvas.rect((platform.x-cam,platform.y+platform.h,platform.w,SPIKE_DEPTH))
        canvas.native.blit(self.atlas,destination,self.areas[platform.w])
