"""Controller legends shared by cached panels and live menu prompts."""
from functools import lru_cache
import os
import re
import pygame as pg

CONTROLLER_TYPES=('auto','xbox','playstation','nintendo')
CONTROLLER_LABELS=('Automatique','Xbox','PlayStation','Nintendo')

TINTS={
    'X':(87,174,255),'Y':(255,211,61),'A':(113,216,105),'B':(255,100,95),
    '×':(122,184,255),'○':(255,118,124),'□':(255,157,212),'△':(100,233,200),
}

# Mark only actual controller tokens. Keyboard letters and translated words
# must never be treated as buttons, even within the same line.
ICONS={'Start':'ⒶⒷⓍⓎ','Nintendo':'ⓐⓑⓧⓨ','PlayStation':'✕○□△'}
SYMBOLS={mark:(button,family) for family,marks in ICONS.items()
         for mark,button in zip(marks,'×○□△' if family=='PlayStation' else 'ABXY')}
MARKS=re.compile('(['+''.join(SYMBOLS)+'])')


@lru_cache(maxsize=32)
def pad_style(name,controller_type='auto'):
    """Face symbols in SDL button order, submit label and erase/space inputs."""
    if controller_type!='auto':name=controller_type
    model=name.casefold().replace('-','').replace(' ','')
    if any(s in model for s in ('nintendo','switch','joycon','wiiu')) or model=='procontroller':
        # SDL2 can report Nintendo face buttons by label or by physical position.
        positional=os.getenv('SDL_GAMECONTROLLER_USE_BUTTON_LABELS','1').lower() in ('0','false')
        return ('BAYX' if positional else 'ABXY'),'+',(2,3) if positional else (3,2)
    if any(s in model for s in ('playstation','dualshock','dualsense','ps3','ps4','ps5','sony')) or model=='wirelesscontroller':
        legacy=any(s in model for s in ('ps3','playstation3','dualshock3'))
        return '×○□△','Start' if legacy else 'Options',(2,3)
    return 'ABXY','Start',(2,3)


def face_label(style,index,icons):
    faces,start,_=style
    if not icons:return faces[index]
    if faces=='×○□△':return ICONS['PlayStation'][index]
    return ICONS['Nintendo' if start=='+' else 'Start']['ABXY'.index(faces[index])]


def render_prompt(font,text,color):
    """Compose the button artwork at the font's native resolution."""
    if not MARKS.search(text):return font.render(text,True,color)
    size=font.get_height()
    r=(size-1)//2
    parts=[]
    for token in MARKS.split(text):
        if not token:continue
        if token not in SYMBOLS:
            parts.append(font.render(token,True,color))
            continue
        button,family=SYMBOLS[token]
        tint=(246,236,210) if family=='Nintendo' else TINTS[button]
        icon=pg.Surface((size,size),pg.SRCALPHA)
        center=(r,r)
        pg.draw.circle(icon,(6,19,29),center,r)
        w=max(1,size//13);d=round(r*.53)
        if button=='□':pg.draw.rect(icon,tint,(r-d,r-d,2*d+1,2*d+1),w)
        elif button=='○':pg.draw.circle(icon,tint,center,d+1,w)
        elif button=='△':pg.draw.polygon(icon,tint,[(r,r-d-1),(r-d-1,r+d),(r+d+1,r+d)],w)
        elif button=='×':
            for dy in (-d,d):pg.draw.line(icon,tint,(r-d,r-dy),(r+d,r+dy),w)
        else:
            pg.draw.circle(icon,tint,center,r,w)
            glyph=font.render(button,True,tint)
            bounds=glyph.get_bounding_rect()
            icon.blit(glyph,(r-bounds.centerx,r-bounds.centery))
        parts.append(icon)
    result=pg.Surface((sum(p.get_width() for p in parts),max(p.get_height() for p in parts)),pg.SRCALPHA)
    x=0
    for part in parts:
        result.blit(part,(x,(result.get_height()-part.get_height())//2))
        x+=part.get_width()
    return result
