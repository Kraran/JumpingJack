"""Playable start codes and their persistent effects, shared by all consumers."""
from jumpingjack.campaign import PLAYABLE_LEVELS

BOSSES={f'BOS{world}':world*4 for world in range(1,6)}
LEVELS={'INVI':1,**{f'LV{i:02}':i for i in PLAYABLE_LEVELS if i>1},
        **{f'IN{i:02}':i for i in PLAYABLE_LEVELS},**BOSSES}
INVINCIBLE=frozenset(code for code in LEVELS if code.startswith('IN'))


def invincible(codes):return any(code in INVINCIBLE for code in codes)
