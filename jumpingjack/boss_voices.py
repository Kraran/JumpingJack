"""Spoken lines of the bosses. A boss says one line at a time, centred.

Files: assets/audio/<boss>-voice-<line>-v1.ogg, made by
tools/prepare_boss_voices.py. A boss without files simply stays silent.
"""
import pygame as pg

LINES=('intro','fury60','fury30','defeat','victory')
VOICED=('sobek','ares','hades','lohengrin','m16','zeus','pyroclaste')
# A boss may say the same recording at two moments: line -> line whose file it uses.
SHARED_LINES={'pyroclaste':{'victory':'intro','fury30':'fury60'}}
# Lines said outside the fight, played by their own scene.
EXTRA_LINES={'hades':('distant',)}
# Fire-rate step reached (see sobek.FURY_STEPS) -> line announcing it.
FURY_LINES={1.5:'fury60',2.:'fury30'}
# Game states where a line keeps playing; anywhere else (pause and its
# sub-menus) it waits, then resumes where it stopped.
SPEAKING_STATES=frozenset({'play','win','game_over','initials','highscores','skip_score'})


def sound_key(boss,line):return f'{boss}_voice_{line}'


def load(folder):
    sounds={}
    for boss in VOICED:
        for line in LINES+EXTRA_LINES.get(boss,()):
            try:sounds[sound_key(boss,line)]=pg.mixer.Sound(str(folder/voice_file(boss,line)))
            except (pg.error,OSError,FileNotFoundError):pass
    return sounds


def voice_file(boss,line):
    return f'{boss}-voice-{SHARED_LINES.get(boss,{}).get(line,line)}-v1.ogg'


class BossVoice:
    """Game mixin: plays a line and cuts the previous one."""
    def boss_voice(self,line):
        boss=self.sobek
        if boss is None or getattr(self,'is_attract',False):return None
        key=sound_key(boss.save_key,line)
        if key not in self.sounds:return None
        self.stop_boss_voice()
        channel=self.sound(key)
        self.voice_playing=(channel,self.sounds[key]) if channel is not None else None
        return channel

    def boss_voice_channel(self):
        playing=getattr(self,'voice_playing',None)
        if playing is None:return None
        channel,sound=playing
        # The channel may already serve another sound once the line ended.
        if channel.get_sound() is not sound:
            self.voice_playing=None;return None
        return channel

    def stop_boss_voice(self):
        channel=self.boss_voice_channel()
        if channel is not None:channel.stop()
        self.voice_playing=None

    def update_boss_voice(self):
        channel=self.boss_voice_channel()
        if channel is None:return
        if self.state in SPEAKING_STATES:channel.unpause()
        else:channel.pause()

    def fury_voice(self,rate):
        line=FURY_LINES.get(rate)
        if line is not None:self.boss_voice(line)
