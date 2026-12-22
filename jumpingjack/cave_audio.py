"""Preprocessed cave acoustics; no DSP or sound construction during playback."""
import pygame as pg

SOUNDS=('gem','jump','fall','bong','solar','checkpoint','electric_death','scorpion_shot',
        'pit_death','medallion','life','robot_scorpion','cave_waterfall',
        'barrel','robot_beetle','robot_gyrosphere','hoplite_destruction',
        'blade_death','sword_death','fire_death','knight_destruction')


class ReverbSource:
    """Keep the last pan while a processed ray's acoustic tail finishes."""
    def __init__(self,source):
        self.source=source;self.last=None;self.finished=False

    def __call__(self):
        if not self.finished:
            value=self.source()
            if value is None:self.finished=True
            else:self.last=value
        return self.last


def load_sounds(directory):
    result={}
    if not pg.mixer.get_init():return result
    for name in SOUNDS:
        try:result[name]=pg.mixer.Sound(str(directory/f'{name}-v1.ogg'))
        except (pg.error,OSError):pass
    return result
