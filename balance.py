"""Campaign encounter tuning; hero physics and resource costs stay consistent."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Encounters:
    beetle_speed:float=300.
    beetle_sight:float=460.
    crocodile_warning:float=.12
    vulture_warning:float=.40
    vulture_rearm:float=3.
    scorpion_charge:float=.72
    scorpion_reload:float=1.5
    hoplite_speed:float=460.
    hoplite_alert:float=.22


DEFAULT=Encounters()
CYCLE_MULTIPLIER_CAP=10  # Cycle n applies ×n to ordinary enemies and new score gains, up to this factor.


def cycle_multiplier(cycle):
    """Linear factor for enemy speed and new score gains; the cycle number itself stays uncapped."""
    return max(1,min(CYCLE_MULTIPLIER_CAP,cycle))


WORLD_COUNT=5
LEVELS_PER_WORLD=4
PLANNED_LEVELS=WORLD_COUNT*LEVELS_PER_WORLD
PROFILES={
    1:Encounters(280,440,.24,.52,3.5,1.02,2.0,390,.46),
    2:Encounters(285,450,.20,.50,3.4,.98,1.95,400,.44),
    3:Encounters(290,460,.19,.48,3.3,.94,1.90,410,.42),
    4:Encounters(295,465,.18,.46,3.2,.90,1.85,420,.40),
    5:Encounters(300,470,.17,.44,3.1,.87,1.75,430,.38),
    6:Encounters(303,475,.16,.43,3.0,.84,1.65,445,.35),
    7:Encounters(307,482,.15,.42,2.95,.81,1.55,455,.32),
    8:Encounters(310,490,.14,.40,2.9,.78,1.50,465,.30),
    9:Encounters(314,500,.14,.39,2.825,.76,1.45,471,.29),
    10:Encounters(318,510,.14,.38,2.75,.74,1.40,478,.28),
    11:Encounters(321,520,.13,.37,2.675,.72,1.35,484,.27),
    12:Encounters(325,530,.13,.36,2.6,.70,1.30,490,.26),
    13:Encounters(329,540,.1275,.35,2.525,.68,1.25,498,.25),
    14:Encounters(333,550,.125,.34,2.45,.66,1.20,505,.24),
    15:Encounters(336,560,.1225,.33,2.375,.64,1.15,512,.23),
    16:Encounters(340,570,.12,.32,2.3,.62,1.10,520,.22),
    17:Encounters(344,580,.1175,.31,2.225,.60,1.06,528,.21),
    18:Encounters(348,590,.115,.30,2.15,.585,1.025,535,.20),
    19:Encounters(351,600,.1125,.29,2.075,.565,.99,543,.19),
    20:Encounters(355,610,.11,.28,2.0,.55,.95,550,.18),
}

# World-end benchmarks, now all playable.
RESERVED_WORLD_ENDS={
    12:Encounters(325,530,.13,.36,2.6,.70,1.30,490,.26),
    16:Encounters(340,570,.12,.32,2.3,.62,1.10,520,.22),
    20:Encounters(355,610,.11,.28,2.0,.55,.95,550,.18),
}


def configure(game):
    profile=PROFILES[game.level_id]
    for name in ('beetle_motions','crocodiles','vultures','scorpions','hoplites'):
        for enemy in getattr(game,name):enemy.difficulty=profile
