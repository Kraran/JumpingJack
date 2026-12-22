"""Ink-based score UI alignment and precomposed tabular digits for GPU blits."""
import pygame as pg
from jumpingjack.gpu_render import TEXT_CACHE_LIMIT

TABLE_LEFT=108
TABLE_WIDTH=1064
ROW_TOP=260
ROW_HEIGHT=22


def row_rect(index):return pg.Rect(TABLE_LEFT,ROW_TOP+index*ROW_HEIGHT,TABLE_WIDTH,ROW_HEIGHT)


def columns(row):
    return (pg.Rect(120,row.y,60,row.h),pg.Rect(228,row.y,244,row.h),
            pg.Rect(500,row.y,340,row.h),pg.Rect(940,row.y,200,row.h))


def cached_image(game,text,size,color,numeric=False,literal=False):
    key=(game.settings.language,text,size,color,numeric,literal)
    cache=game.menu.score_texts
    if key not in cache:
        if numeric and text and all(c in '0123456789 ' for c in text):
            number_key=(text,size,color,False,'tabular')
            image=game.text_cache.get(number_key)
            if image is None:
                digits={c:game.cache_text(c,size,color) for c in '0123456789'}
                cell=max(im.get_width() for im in digits.values())
                gap=max(1,round(cell*.45))
                width=sum(gap if c==' ' else cell for c in text)
                image=pg.Surface((width,max(im.get_height() for im in digits.values())),pg.SRCALPHA).convert_alpha()
                x=0
                for character in text:
                    if character==' ':x+=gap;continue
                    glyph=digits[character];bounds=glyph.get_bounding_rect(min_alpha=16)
                    image.blit(glyph,(x+cell//2-bounds.centerx,0));x+=cell
                if len(game.text_cache)>=TEXT_CACHE_LIMIT:game.text_cache.pop(next(iter(game.text_cache)))
                game.text_cache[number_key]=image
        else:image=game.cache_text(text,size,color,translated=literal)
        cache[key]=(image,image.get_bounding_rect(min_alpha=16))
    return cache[key]


def draw_text(game,text,rect,size,color,align='left',numeric=False):
    """Return the actual ink rectangle in native pixels, for visual QA."""
    image,bounds=cached_image(game,text,size,color,numeric,literal=align=='name')
    left,top=game.canvas.point(rect.topleft);right,bottom=game.canvas.point(rect.bottomright)
    if align=='name' and bounds.w>right-left:
        # Keep unusually wide names clear of the veteran medal.
        dest=pg.Rect(left,(top+bottom)//2-bounds.centery,right-left,image.get_height())
        game.native_canvas.blit(image,dest)
        return dest
    if align=='center':x=(left+right)//2-bounds.centerx
    elif align=='right':x=right-(image.get_width() if numeric and text!='—' else bounds.right)
    else:x=left-bounds.left
    y=(top+bottom)//2-bounds.centery
    game.native_canvas.blit(image,(x,y))
    return bounds.move(x,y)
