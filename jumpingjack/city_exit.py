"""Level 14: walk through the Art Deco doorway before entering the lobby."""
from dataclasses import dataclass
from jumpingjack.castle_exit import CastleExit,APPROACH as APPROACH,DURATION as DURATION
from jumpingjack.new_york_levels import PORTAL_X

CENTER_X=float(PORTAL_X)
ENTRY_X=CENTER_X-90
FLOOR_Y=620.


@dataclass
class CityExit(CastleExit):
    start_x:float=ENTRY_X
    start_y:float=FLOOR_Y
    center_x=CENTER_X
    entry_x=ENTRY_X
    floor_y=FLOOR_Y
