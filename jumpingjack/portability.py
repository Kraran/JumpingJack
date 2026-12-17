"""Cross-platform helpers: font fallback chains and a safe desktop size."""
import threading
import pygame as pg

# SDL_ttf shares one FreeType library: opening fonts from the world loading
# thread and the display thread at once must not overlap.
FONT_LOCK=threading.Lock()

# pygame.font.SysFont tries each comma-separated name in order and keeps the first installed one.
# Windows keeps Segoe UI and Georgia, so its rendering is unchanged; other systems fall through
# to the closest common metric match. Characters the system font cannot draw (arrows, some
# alphabets) are filled from the bundled DejaVu faces in assets/fonts/.
SANS='Segoe UI, Noto Sans, DejaVu Sans, Liberation Sans, Arial'
SERIF='Georgia, DejaVu Serif, Liberation Serif, Noto Serif, Times New Roman'
DEFAULT_DESKTOP_SIZE=(1920,1080)
# Non-characters used to recognize a .notdef / tofu substitution when metrics stay non-None.
_MISSING_PROBES='\ufffe\uffff'
FONT_FILES={(False,False):'DejaVuSans.ttf',(False,True):'DejaVuSans-Bold.ttf',
            (True,False):'DejaVuSerif.ttf',(True,True):'DejaVuSerif-Bold.ttf'}


def bundled_font_path(serif=False,bold=False):
    from jumpingjack.portable_data import ASSETS_DIR
    return ASSETS_DIR/'fonts'/FONT_FILES[serif,bold]


def bundled_font(size,serif=False,bold=False):
    path=bundled_font_path(serif,bold)
    if not path.is_file():raise FileNotFoundError(f'Police fournie absente : {path}')
    with FONT_LOCK:return pg.font.Font(str(path),size)


def _glyph_missing(font,char,stamp=None):
    """True when the font has no usable glyph: metrics say so, or the drawing matches .notdef."""
    if not char:return False
    metrics=font.metrics(char)
    if not metrics or metrics[0] is None:return True
    if stamp is None:stamp=_notdef_stamp(font)
    if stamp is None:return False
    glyph=font.render(char,True,(255,255,255))
    return glyph.get_size()==stamp.get_size() and pg.image.tobytes(glyph,'RGBA')==pg.image.tobytes(stamp,'RGBA')


def _notdef_stamp(font):
    for probe in _MISSING_PROBES:
        metrics=font.metrics(probe)
        if not metrics or metrics[0] is None:
            return font.render(probe,True,(255,255,255))
    stamp=font.render(_MISSING_PROBES[0],True,(255,255,255))
    return stamp if stamp.get_width() else None


class FallbackFont:
    """A system font, with missing glyphs composited from the bundled DejaVu face.

    When every character exists in the primary font, render() and size() are delegated
    unchanged, so the look stays that of Segoe UI, Georgia or the first installed match.
    """

    def __init__(self,primary,fallback):
        self.primary=primary
        self.fallback=fallback
        self._missing={}
        self._stamp=_notdef_stamp(primary)

    def missing(self,char):
        if char not in self._missing:
            self._missing[char]=_glyph_missing(self.primary,char,self._stamp) and not _glyph_missing(self.fallback,char)
        return self._missing[char]

    def _uses_fallback(self,text):
        return any(self.missing(char) for char in text)

    def _font_for(self,char):
        return self.fallback if self.missing(char) else self.primary

    def render(self,text,antialias,color,background=None):
        if not text or not self._uses_fallback(text):
            return self.primary.render(text,antialias,color) if background is None else self.primary.render(text,antialias,color,background)
        runs=[]
        index=0
        current=self._font_for(text[0])
        for offset,char in enumerate(text[1:],1):
            font=self._font_for(char)
            if font is not current:
                runs.append((text[index:offset],current));index=offset;current=font
        runs.append((text[index:],current))
        parts=[(font.render(chunk,antialias,color),font) for chunk,font in runs]
        ascent=max(self.primary.get_ascent(),self.fallback.get_ascent())
        descent=max(self.primary.get_descent(),self.fallback.get_descent())
        width=sum(image.get_width() for image,_ in parts)
        height=max(ascent+descent,self.primary.get_height(),self.fallback.get_height(),
                   max(image.get_height() for image,_ in parts))
        if background is None:
            surface=pg.Surface((width,height),pg.SRCALPHA)
        else:
            surface=pg.Surface((width,height));surface.fill(background)
        x=0
        for image,font in parts:
            surface.blit(image,(x,ascent-font.get_ascent()));x+=image.get_width()
        return surface

    def size(self,text):
        if not text or not self._uses_fallback(text):return self.primary.size(text)
        width=0;index=0;current=self._font_for(text[0])
        for offset,char in enumerate(text[1:],1):
            font=self._font_for(char)
            if font is not current:
                width+=current.size(text[index:offset])[0];index=offset;current=font
        width+=current.size(text[index:])[0]
        height=max(self.primary.get_height(),self.fallback.get_height())
        return (width,height)

    def metrics(self,text):
        return [self._font_for(char).metrics(char)[0] if char else None for char in text]

    def get_height(self):return max(self.primary.get_height(),self.fallback.get_height())
    def get_ascent(self):return max(self.primary.get_ascent(),self.fallback.get_ascent())
    def get_descent(self):return max(self.primary.get_descent(),self.fallback.get_descent())
    def get_linesize(self):return max(self.primary.get_linesize(),self.fallback.get_linesize())


def sys_font(size,serif=False,bold=False):
    with FONT_LOCK:system=pg.font.SysFont(SERIF if serif else SANS,size,bold=bold)
    return FallbackFont(system,bundled_font(size,serif,bold))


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
