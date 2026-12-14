"""Secret celestial sovereign: rigid Medusa guard, thunderbolts and skeletons."""
import json
from functools import lru_cache
from jumpingjack.portable_data import ASSETS_DIR
from jumpingjack.sobek import Fireball,BOSS_FOOT
from jumpingjack.ares import Ares,create_minion as greek_minion
from jumpingjack.zeus_animation import posed_geometry,head_index
from dataclasses import replace
from jumpingjack.gpu_render import SCALE


@lru_cache(maxsize=1)
def geometry():return json.loads((ASSETS_DIR/'zeus/geometry.json').read_text(encoding='utf-8'))


class LightningBolt(Fireball):
    """Same avoidable trajectory and swept impacts; electrical presentation."""


def create_minion(spawn_x):
    enemy=greek_minion(spawn_x)
    # The low platform's overhang requires a short run-up. A readable alert
    # leaves that route usable even when the current shards are upstairs.
    enemy.difficulty=replace(enemy.difficulty,hoplite_speed=390.,hoplite_alert=.55)
    return enemy


class Zeus(Ares):
    save_key='zeus';name='ZEUS';max_hp=15;phase_threshold=7
    intro_title='LE SOUVERAIN CÉLESTE'
    phase_title='LA COLÈRE DU CIEL'
    defeat_title='ZEUS EST VAINCU'
    minion_kind='hoplites'
    minion_bounds=(48.,1232.)
    create_minion=staticmethod(create_minion)
    projectile_type=LightningBolt
    aim_duration=1.25
    recovery_duration=1.65
    idle_duration=.9
    target_height=.9

    def geometry(self):return posed_geometry(self.animation_frame_key(),head_index(self))

    def animation_frame_key(self):
        if self.guard_next!=self.guard and 0<self.guard_warning<.3:
            step=min(36,max(0,round((.3-self.guard_warning)/.3*36)))
            if self.guard=='high':step=36-step
        else:step=36 if self.guard=='high' else 0
        return f'guard-{step}'

    def projectile_origin(self):
        frame=self.geometry()['frames'][self.animation_frame_key()]
        x,y=frame['bolt_tip']
        return ((round(self.x*SCALE)-frame['anchor']+x)/SCALE,
                (round(BOSS_FOOT*SCALE)-self.geometry()['foot']+y)/SCALE)
