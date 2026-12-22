"""Small menu cues and cached pitch variations independent of game randomness."""
from io import BytesIO
from random import Random
import wave
import pygame as pg

CUES=('new_record','veteran_medal','secret_discovery','menu_name_ok','menu_cursor','menu_key','menu_erase',
      'menu_difficulty_novice','menu_difficulty_normal','menu_difficulty_veteran')
_rng=Random()


def prepare(sounds,directory):
    for name in CUES:
        try:sounds[name]=pg.mixer.Sound(str(directory/f'{name}.wav'))
        except (pg.error,OSError):pass
    # SDL resamples the two alternate pitches once, before gameplay.
    rate,fmt,channels=pg.mixer.get_init()
    if fmt!=-16:return
    for name,clip in list(sounds.items()):
        if not (name.startswith('land_') or name in ('menu_cursor','menu_key','menu_erase','bong')):continue
        for suffix,pitch in (('_low',.975),('_high',1.025)):
            stream=BytesIO()
            with wave.open(stream,'wb') as wav:
                wav.setparams((channels,2,round(rate*pitch),0,'NONE',''))
                wav.writeframes(clip.get_raw())
            stream.seek(0)
            try:sounds[name+suffix]=pg.mixer.Sound(file=stream)
            except pg.error:pass


def variation(sounds,name):
    if name+'_low' in sounds:return sounds.get(name+_rng.choice(('_low','','_high')),sounds[name])
    return sounds[name]
