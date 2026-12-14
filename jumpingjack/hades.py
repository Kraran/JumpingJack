"""Secret ruler of Tartarus, sharing Zeus's guard timing and skeleton rules."""
import json
from functools import lru_cache
from jumpingjack.portable_data import ASSETS_DIR
from jumpingjack.sobek import Fireball
from jumpingjack.zeus import Zeus


@lru_cache(maxsize=1)
def geometry():
    return json.loads((ASSETS_DIR/'hades/king-geometry.json').read_text(encoding='utf-8'))


class Hades(Zeus):
    save_key='hades'
    name='HADÈS'
    intro_title='LE ROI DES ENFERS'
    phase_title='LA FUREUR DU TARTARE'
    defeat_title='HADÈS EST VAINCU'
    projectile_type=Fireball
    # The bident is high above Jack. Lock on his crown so that even a
    # steep shot clears the back of his head after a stationary duck.
    target_height=1.

    def geometry(self):return geometry()
