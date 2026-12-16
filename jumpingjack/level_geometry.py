"""Platform geometry and the level builders shared by play, saves and tools."""
from __future__ import annotations
from dataclasses import dataclass
import pygame as pg
from jumpingjack import desert_level,temple_level,tower_level,greece_levels,bavaria_levels,new_york_levels,hollywood_levels
from jumpingjack.spikes import SPIKED_PLATFORM_X

WORLD = 9600
EXIT_MARGIN = 96  # Let the entire hero and cape leave the fixed final viewport.
PLATFORM_WIDTHS=(120,180,240,300,360)  # Very small, small, medium, large, very large.


@dataclass
class Platform:
    x: float
    y: float
    w: float
    h: float
    ground: bool = False
    spiked: bool = False
    kind: str = 'stone'

    @property
    def rect(self):
        return pg.Rect(self.x, self.y, self.w, self.h)


def level(level_id=1):
    if level_id in hollywood_levels.LEVELS:return hollywood_levels.LEVELS[level_id].build(Platform,EXIT_MARGIN)
    if level_id in new_york_levels.LEVELS:return new_york_levels.LEVELS[level_id].build(Platform,EXIT_MARGIN)
    if level_id in bavaria_levels.LEVELS:return bavaria_levels.LEVELS[level_id].build(Platform,EXIT_MARGIN)
    if level_id in greece_levels.LEVELS:return greece_levels.LEVELS[level_id].build(Platform,EXIT_MARGIN)
    if level_id==2:return desert_level.build(Platform,EXIT_MARGIN)
    if level_id==3:return temple_level.build(Platform,EXIT_MARGIN)
    if level_id==4:return tower_level.build(Platform,EXIT_MARGIN)
    if level_id!=1:raise ValueError(f'Niveau inconnu : {level_id}')
    floors = [(0, 1220), (1400, 2350), (2550, 3570), (3800, 4850),
              (5070, 6190), (6400, 7540), (7780, WORLD+EXIT_MARGIN+32)]
    plats = [Platform(a, 620, b-a, 140, True) for a, b in floors]
    # Size indices refer to PLATFORM_WIDTHS; horizontal spacing follows the
    # new footprints while heights preserve the low/high platform progression.
    layout=[(390,492,2),(760,355,1),(1100,465,3),
            (1530,425,0),(1860,300,2),(2180,430,4),
            (2670,485,1),(2990,350,3),(3420,455,2),
            (3900,470,4),(4310,315,0),(4670,440,1),
            (5220,470,2),(5550,330,4),(6040,455,0),
            (6510,455,3),(6900,300,1),(7310,440,4),
            (7900,470,0),(8190,330,3),(8620,450,2)]
    ledges=[(x,y,PLATFORM_WIDTHS[size]) for x,y,size in layout]
    plats += [Platform(x,y,w,32,spiked=x in SPIKED_PLATFORM_X) for x,y,w in ledges]
    gems = []
    for x,y,w in ledges:
        gems += [(x+w*.28,y-42), (x+w*.7,y-42)]
    gems += [(x,570) for x in (220,300,1600,2050,2800,4050,5300,6700,8030,8750)]
    return plats, gems
