"""Cross-platform helpers: font fallback chains and a safe desktop size."""
import pygame as pg

# pygame.font.SysFont tries each comma-separated name in order and keeps the first installed one.
# Windows keeps Segoe UI and Georgia, so its rendering is unchanged; other systems fall through
# to the closest common metric match.
SANS='Segoe UI, Noto Sans, DejaVu Sans, Liberation Sans, Arial'
SERIF='Georgia, DejaVu Serif, Liberation Serif, Noto Serif, Times New Roman'
DEFAULT_DESKTOP_SIZE=(1920,1080)


def sys_font(size,serif=False,bold=False):
    return pg.font.SysFont(SERIF if serif else SANS,size,bold=bold)


def valid_size(size):
    try:width,height=size
    except (TypeError,ValueError):return False
    return all(isinstance(value,int) and not isinstance(value,bool) and value>0 for value in (width,height))


def desktop_size():
    """First reported desktop size, else the current display size, else 1920x1080."""
    try:sizes=list(pg.display.get_desktop_sizes())
    except pg.error:sizes=[]
    if sizes and valid_size(sizes[0]):return tuple(sizes[0])
    try:info=pg.display.Info();current=(info.current_w,info.current_h)
    except pg.error:current=None
    if current is not None and valid_size(current):return current
    return DEFAULT_DESKTOP_SIZE
