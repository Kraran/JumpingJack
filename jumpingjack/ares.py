"""Arès, world-two encounter sharing the approved Sobek combat rules."""
from dataclasses import replace
from jumpingjack.balance import PROFILES
from jumpingjack.hoplite import Hoplite
from jumpingjack.sobek import Sobek,FLOOR,ARENA_LEFT,ARENA_RIGHT,BOSS_FOOT
from jumpingjack.gpu_render import SCALE
from jumpingjack.sobek_shield import frame_key
from jumpingjack.ares_animation import animation_frame_key,sword_fire_frame as sword_fire_frame,head_target,head_index,posed_geometry,MAX_SPEED
import math

def create_minion(spawn_x):
    enemy=Hoplite(spawn_x,ARENA_LEFT+32,ARENA_RIGHT-32,ARENA_LEFT,ARENA_RIGHT,FLOOR,
                  1 if spawn_x<640 else -1)
    enemy.difficulty=replace(PROFILES[8],hoplite_alert=.35)
    return enemy


class Ares(Sobek):
    save_key='ares'
    name='ARÈS'
    intro_title='LE STRATÈGE DE BRONZE'
    phase_title='LA FUREUR DE LA GUERRE'
    defeat_title='ARÈS EST VAINCU'
    minion_kind='hoplites'
    minion_bounds=(ARENA_LEFT+32,ARENA_RIGHT-32)
    create_minion=staticmethod(create_minion)

    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self._head_pitch=0.;self._head_previous=0.

    def update_head(self,dt,hero):
        self._head_previous=self._head_pitch
        delta=(head_target(self,hero)-self._head_pitch)*(1-math.exp(-max(0.,dt)/.16))
        maximum=MAX_SPEED*max(0.,dt)
        self._head_pitch+=max(-maximum,min(maximum,delta))

    def update(self,dt,hero,cycle,ray_busy=False):
        super().update(dt,hero,cycle,ray_busy)
        self.update_head(dt,hero)

    def document(self):
        # Cosmetic movement adds no fields or compatibility paths to saves.
        data=super().document()
        for key in ('_head_pitch','_head_previous'):data.pop(key,None)
        return data

    def animation_frame_key(self):return animation_frame_key(self)

    def geometry(self):return posed_geometry(frame_key(self),head_index(self))


    def projectile_origin(self):
        data=self.geometry();frame=data['frames'][frame_key(self)];tip=frame['sword_tip']
        return ((round(self.x*SCALE)-frame['anchor']+tip[0])/SCALE,
                (round(BOSS_FOOT*SCALE)-data['foot']+tip[1])/SCALE)
