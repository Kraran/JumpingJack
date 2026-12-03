"""Preloaded metallic robot explosions, graded by enemy size."""
from dataclasses import dataclass
import pygame as pg


@dataclass(frozen=True)
class ExplosionProfile:
    duration:float
    gain:float
    pitch:float


PROFILES={
    'gyrosphere':ExplosionProfile(.38,.30,1.12),
    'beetle':ExplosionProfile(.62,.50,1.06),
    'vulture':ExplosionProfile(.90,.70,1.),
    'scorpion':ExplosionProfile(1.50,1.,.94),
}
GAINS={f'robot_{kind}':profile.gain for kind,profile in PROFILES.items()}


def load_sounds(directory):
    sounds={}
    for kind in PROFILES:
        try:sounds[f'robot_{kind}']=pg.mixer.Sound(str(directory/f'robot-explosion-{kind}-v1.ogg'))
        except (pg.error,OSError):pass
    return sounds
