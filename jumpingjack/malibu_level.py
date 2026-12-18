"""Malibu Beach, authored in world coordinates from the western exit."""

from jumpingjack.hollywood_levels import LEVELS

LENGTH=15360
START=(15160.,620.)
RETURN=LEVELS[17].START
EXIT_X=16
RIGHT_EXIT_X=LENGTH-EXIT_X

# The cove, pier and corniche read left to right in world coordinates.
# Jack encounters them in the opposite order.
FLOORS=((0,1340),(1540,2750),(2960,4310),(4500,5770),
        (5980,7180),(7380,8500),(8720,9950),(10160,11450),
        (11665,13030),(13250,14130),(14330,LENGTH))
LEDGES=((380,492,300),(1050,493,240),(1690,498,300),(1960,480,240),
        (2490,505,360),(3050,477,240),(3660,502,300),(4200,499,240),
        (4690,462,300),(5500,499,360),(6110,479,300),(6910,498,360),
        (7600,489,240),(8210,500,360),(8870,462,300),(9680,499,360),
        (10320,484,300),(11190,499,360),(11920,487,300),
        (12750,494,300),(13540,476,300),(14010,500,240),(14600,482,300))
CHECKPOINTS=((10840,620),(5180,620))
MEDALLIONS=((830.,574.),(2075.,437.),(3290.,574.))
MEDALLION=MEDALLIONS[0]
SCORPIONS=((5230,4890,5470,620,1),(8010,7750,8110,620,1),(12300,12040,12600,620,1))
CROCODILES=((2250,2130,2370,1690,2490,620,1),)
GYROSPHERES=((3870.,430.),(9080.,350.),(13980.,393.))
# Robot sharks patrol high over the sea, away from the other guards.
SHARKS=((10450.,300.),(6900.,290.),(1150.,310.))
HOPLITES=BEETLES=VULTURES=VASES=SPIKED=()


def build(kind):
    floors=[kind(left,620,right-left,200,True,kind='malibu_floor') for left,right in FLOORS]
    ledges=[kind(x,y,w,32,kind='film_wood' if 4500<x<10500 else 'film_catwalk')
            for x,y,w in LEDGES]
    gems=[(x+w/2,y-42) for x,y,w in LEDGES]
    gems.extend((x,575) for left,right in FLOORS for x in range(left+190,right-120,390))
    return floors+ledges,gems
