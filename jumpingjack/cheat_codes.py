"""Playable start codes and their persistent effects, shared by all consumers."""
from jumpingjack.campaign import PLAYABLE_LEVELS

BOSSES={**{f'BOS{world}':world*4 for world in range(1,6)},'BOS6':8,'BOS7':8}
HADES_STAGES={'SP03':1,'SP04':2,'SP05':3,'SP06':4}
SEWER_STAGES={'SP07':1,'SP08':2,'SP09':3,'SP10':4}
SECRETS={'SP01':3,'SP02':8,**dict.fromkeys(HADES_STAGES,8),**dict.fromkeys(SEWER_STAGES,13)}
LEVELS={'INVI':1,**{f'LV{i:02}':i for i in PLAYABLE_LEVELS if i>1},
        **{f'IN{i:02}':i for i in PLAYABLE_LEVELS},**BOSSES,**SECRETS}
INVINCIBLE=frozenset(code for code in LEVELS if code.startswith('IN') or code in SECRETS)


def invincible(codes):return any(code in INVINCIBLE for code in codes)
