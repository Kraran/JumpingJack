"""Small, validated and atomically saved player preferences."""
import json
import ctypes
import locale
import os
from dataclasses import asdict,dataclass,field
from enum import IntEnum
from jumpingjack.input_bindings import defaults as default_controls,validated as validated_controls
from jumpingjack.atomic_io import write_text
from pathlib import Path
from jumpingjack.localization import CODES
from jumpingjack.bezel_catalog import MODES as BEZEL_MODES
from jumpingjack.pad_prompts import CONTROLLER_TYPES
from jumpingjack.rendering import RESOLUTIONS,resolution_name


def system_locale():
    """Prefer the Windows display language over Python's numeric locale."""
    if os.name=='nt':
        try:
            function=ctypes.windll.kernel32.GetUserDefaultUILanguage
            function.argtypes=[];function.restype=ctypes.c_ushort
            name=locale.windows_locale.get(function())
            if name:return name
        except (AttributeError,OSError):pass
    for key in ('LANGUAGE','LC_ALL','LC_MESSAGES','LANG'):
        if os.environ.get(key):return os.environ[key].split(':',1)[0]
    try:return locale.getlocale()[0]
    except (ValueError,TypeError):return None


def detect_system_language():
    try:
        name=system_locale()
        if not isinstance(name,str):return 'en'
        name=locale.normalize(name.strip().replace('-','_'))
        code=name.split('.',1)[0].split('@',1)[0].split('_',1)[0].lower()
        if code=='no':code='nb'
        return code if code in CODES else 'en'
    except (OSError,ValueError,TypeError):return 'en'


def backup(path):
    """Copy a damaged settings file next to it, as <name>.bak. Best effort."""
    path=Path(path)
    try:path.with_name(path.name+'.bak').write_bytes(path.read_bytes())
    except OSError:pass


def detected_settings(**options):
    settings=Settings(language=detect_system_language(),**options)
    settings._language_detected=True
    return settings


class FpsMode(IntEnum):
    HIDDEN=0
    NORMAL=1
    FULL=2


@dataclass
class Settings:
    fullscreen:bool=True
    sound:bool=True
    rumble:bool=True
    show_fps:FpsMode=FpsMode.HIDDEN
    language:str='fr'
    music:bool=True
    sound_volume:int=100
    music_volume:int=100
    bezel:str='auto'
    vsync:bool=True
    controls:dict=field(default_factory=default_controls)
    quick_slot:int=0
    # Solo shares player one's name and leaves player two's suggestion intact.
    last_player:str=''
    last_player_p2:str=''
    last_character:str='jack'
    last_character_p2:str='jenny'
    controller_type:str='auto'
    resolution:str=resolution_name(RESOLUTIONS[-1])

    @classmethod
    def load(cls,path):
        if path is None:return cls()
        try:
            values=json.loads(Path(path).read_text(encoding='utf-8'))
            if not isinstance(values,dict):raise ValueError('settings.json ne contient pas un objet JSON')
            options={key:value for key,value in values.items()
                     if key in ('fullscreen','sound','rumble','music','vsync') and type(value) is bool}
            # Old JSON booleans map directly to Hidden and Normal.
            fps=values.get('show_fps')
            if type(fps) in (bool,int) and fps in range(len(FpsMode)):
                options['show_fps']=FpsMode(fps)
            for key in ('sound_volume','music_volume'):
                value=values.get(key)
                if type(value) is int:options[key]=max(0,min(100,value))
            bezel=values.get('bezel')
            if isinstance(bezel,str) and bezel in BEZEL_MODES:options['bezel']=bezel
            if values.get('resolution') in [resolution_name(size) for size in RESOLUTIONS]:
                options['resolution']=values['resolution']
            if values.get('controller_type') in CONTROLLER_TYPES:
                options['controller_type']=values['controller_type']
            options['controls']=validated_controls(values.get('controls'))
            if type(values.get('quick_slot')) is int and 0<=values['quick_slot']<5:options['quick_slot']=values['quick_slot']
            from jumpingjack.high_scores import valid_initials
            for key in ('last_player','last_player_p2'):
                if valid_initials(values.get(key)):options[key]=values[key]
            for key in ('last_character','last_character_p2'):
                if values.get(key) in ('jack','jenny'):options[key]=values[key]
            if 'language' not in values:return detected_settings(**options)
            if isinstance(values['language'],str) and values['language'] in CODES:
                options['language']=values['language'];return cls(**options)
            return detected_settings(**options)
        except FileNotFoundError:return detected_settings()
        except ValueError:
            # Unreadable JSON: keep the damaged file as settings.json.bak for
            # inspection, then start again in the system language. The new
            # settings are saved at startup, replacing the damaged file.
            backup(path)
            return detected_settings()
        except OSError:return detected_settings()

    def save(self,path):
        if path is None:return True
        try:
            write_text(path,json.dumps(asdict(self),indent=2)+'\n')
            return True
        except OSError:return False
