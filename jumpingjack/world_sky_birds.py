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
    9:((2070,305,-23,0,.2),(2135,282,-23,0,1.4),(2215,316,-23,1,3.1),
       (2760,223,-16,1,1.8),(2830,242,-16,0,3.1),
       (3570,320,-21,0,.3),(3660,298,-21,1,2.4),
       (4380,206,-18,0,1.1),(4450,228,-18,1,2.7)),
    17:((1360,300,-14,1,3.4),(2920,230,18,0,.6),(2995,251,18,1,1.7),
        (4070,325,-18,1,2.9)),
    18:((970,215,13,1,2.1),(3210,335,-17,0,.1),(3282,352,-17,1,1.4)),
    20:((2250,285,-16,0,3.),(2325,304,-16,1,1.2),(3930,205,14,1,2.4)),
}


@lru_cache(maxsize=1)
def shared_atlas():return CastleSkyBirds().atlas


def make_birds(levels):
    # A slightly closer silhouette stays legible between the forest crowns.
    return {level:CastleSkyBirds(FLIGHTS[level],magnification=1.5) if level==9
            else CastleSkyBirds(FLIGHTS[level],atlas=shared_atlas()) for level in levels}
