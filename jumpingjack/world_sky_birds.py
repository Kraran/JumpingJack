"""Sparse authored flights for open skies; reuse the castle's resident atlas."""
from functools import lru_cache
from jumpingjack.castle_sky_birds import CastleSkyBirds

# Native coordinates on the .12 plane, with speed, size and wing-beat phase.
# Each route has its own groups, height and direction, below the HUD where
# possible and above distant terrain. Near scenery supplies real occlusion.
FLIGHTS={
    5:((1800,305,-19,0,.4),(1870,323,-19,1,1.6),(3580,230,14,1,2.8)),
    6:((1260,285,17,1,1.1),(2570,215,-16,0,2.2),(2638,233,-16,1,3.3),
       (3920,325,-21,1,.6)),
    8:((2030,225,15,0,2.6),(2115,243,15,1,.8),(3650,280,-18,1,1.9)),
    9:((2450,235,-18,0,1.8),(2525,251,-18,1,3.1),(3710,190,12,1,.3)),
    17:((1360,300,-14,1,3.4),(2920,230,18,0,.6),(2995,251,18,1,1.7),
        (4070,325,-18,1,2.9)),
    18:((970,215,13,1,2.1),(3210,335,-17,0,.1),(3282,352,-17,1,1.4)),
    20:((2250,285,-16,0,3.),(2325,304,-16,1,1.2),(3930,205,14,1,2.4)),
}


@lru_cache(maxsize=1)
def shared_atlas():return CastleSkyBirds().atlas


def make_birds(levels):
    atlas=shared_atlas()
    return {level:CastleSkyBirds(FLIGHTS[level],atlas=atlas) for level in levels}
