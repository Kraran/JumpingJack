"""Menu footer: a short control hint for the device in use, with its icon."""
from jumpingjack.gpu_render import draw

MUTED=(174,191,191)


def device_icon(game,x,y,device,color=MUTED):
    """A 26 × 14 keyboard or controller outline whose top-left corner is (x, y)."""
    if device=='pad':
        draw.rect(game.canvas,color,(x,y,26,14),1,border_radius=6)
        draw.line(game.canvas,color,(x+5,y+7),(x+11,y+7),1)
        draw.line(game.canvas,color,(x+8,y+4),(x+8,y+10),1)
        draw.circle(game.canvas,color,(x+18,y+5),1)
        draw.circle(game.canvas,color,(x+21,y+9),1)
        return
    draw.rect(game.canvas,color,(x,y,26,14),1,border_radius=2)
    for row,(left,count) in enumerate(((3,6),(5,5))):
        for key in range(count):draw.rect(game.canvas,color,(x+left+key*3.5,y+3+row*3.5,2,2))
    draw.rect(game.canvas,color,(x+7,y+10,12,2))


def confirm_label(game,label):
    from jumpingjack.localization import translate
    language=game.settings.language
    if game.hint_device()!='pad':return translate(label,language)
    return game.bindings.pair('confirm',language,'pad')+'  '+translate(label,language)


def draw_footer(game,back,position=(110,674),color=MUTED,max_width=1060):
    x,y=position
    device_icon(game,x,y+1,game.hint_device(),color)
    game.text(f'↑ ↓ / Stick  Choisir     Entrée / A  Valider     Échap / B  {back}',(x+36,y),13,color,max_width=max_width-36)
