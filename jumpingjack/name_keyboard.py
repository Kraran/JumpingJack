"""Player-name keyboard shared by new games and legacy score entry."""
from jumpingjack.pad_prompts import TINTS
import pygame as pg
from jumpingjack.gpu_render import SCALE,draw
from jumpingjack.high_scores import MAX_NAME
from jumpingjack.localization import translate

GOLD=(237,194,105)
WHITE=(246,236,210)
INK=(12,32,41)
BOXES=tuple(pg.Rect(184+92*col,252+64*row,84,56)
            for row in range(4) for col in range(10))+(
    pg.Rect(184,516,176,58),pg.Rect(368,516,360,58),
    pg.Rect(736,516,176,58),pg.Rect(920,516,176,58))


def badge(game,button,position,nintendo):
    x,y=position
    tint=WHITE if nintendo else TINTS[button]
    draw.circle(game.canvas,(6,19,29),position,17)
    if button=='□':draw.rect(game.canvas,tint,(x-8,y-8,16,16),2)
    elif button=='△':draw.polygon(game.canvas,tint,[(x,y-10),(x-10,y+7),(x+10,y+7)],2)
    elif button=='○':draw.circle(game.canvas,tint,position,9,2)
    elif button=='×':
        for d in (-7,7):draw.line(game.canvas,tint,(x-7,y-d),(x+7,y+d),2)
    else:
        draw.circle(game.canvas,tint,position,15,2)
        game.text(button,position,18,tint,center=True,translated=True)


def keys(language):
    letters='AZERTYUIOPQSDFGHJKLMWXCVBN' if language=='fr' else 'QWERTYUIOPASDFGHJKLZXCVBNM'
    return tuple("1234567890"+letters+"-_.'")+('erase',' ','back','submit')


def move(index,action):
    row=index//10
    if action in ('left','right'):
        width=4 if row==4 else 10
        return row*10+(index%10+(1 if action=='right' else -1))%width
    target=(row+(1 if action=='down' else -1))%5
    return min(range(target*10,min(target*10+10,len(BOXES))),
               key=lambda i:abs(BOXES[i].centerx-BOXES[index].centerx))


def render(game):
    editor=game.initials
    language=game.settings.language
    choosing=game.initials_mode=='player'
    title=translate('NOM',language)
    if choosing and game.new_players==2:
        title+='  ·  '+translate(f'JOUEUR {len(game.new_names)+1}',language)
    game.text(title,(184,86),36,WHITE,True,translated=True,max_width=570)
    if not choosing:
        score=(game.pending_high_score or {}).get('score',game.score)
        game.text(f'High Score   {score:,}'.replace(',',' '),(922,110),23,GOLD,center=True,translated=True)
    draw.rect(game.canvas,INK,(184,150,912,80))
    draw.rect(game.canvas,GOLD,(184,227,912,3))
    faces,start,shortcuts=game.bindings.style
    width=0
    if editor.text:
        width=game.cache_text(editor.text,32,WHITE,translated=True).get_width()/SCALE
        if editor.replace:
            draw.rect(game.canvas,(51,91,104),(200,162,width+18,53))
        game.text(editor.text,(209,168),32,WHITE,translated=True)
    if not editor.replace and len(editor.text)<MAX_NAME:
        draw.rect(game.canvas,GOLD,(213+width,173,2,34))
    game.text(f'{len(editor.text)} / {MAX_NAME}',(1024,189),19,GOLD,center=True,translated=True)
    labels=('Effacer' if language=='fr' else 'DEL',translate('Espace',language),translate('Retour' if choosing else 'Ignorer',language),
            translate('Valider' if choosing else 'Enregistrer',language))
    for i,(key,box) in enumerate(zip(keys(language),BOXES)):
        active=i==editor.index
        color=GOLD if active else (38,84,72) if key=='submit' else (29,56,66) if i>=40 else INK
        draw.rect(game.canvas,color,box)
        draw.rect(game.canvas,WHITE if active else (81,108,113),box,2 if active else 1)
        center=box.center
        width=box.w-14
        if key in ('erase',' ','back'):
            button=faces[1] if key=='back' else faces[shortcuts[i-40]]
            width-=44
            label_width=min(width,game.cache_text(labels[i-40],19,WHITE,translated=True).get_width()/SCALE)
            badge(game,button,(round(box.centerx-label_width/2-5),box.centery),start=='+')
            center=(box.centerx+22,box.centery)
        game.text(key if i<40 else labels[i-40],center,24 if i<40 else 19,
                  INK if active else WHITE,center=True,translated=True,max_width=width)
    enter,esc=('Entrée','Échap') if language=='fr' else ('Enter','Esc')
    badge(game,faces[0],(340,616),start=='+')
    game.text(translate('Choisir',language),(424,616),17,WHITE,center=True,translated=True,max_width=120)
    game.text(f"{start} / {enter}   {translate('Valider',language)}",(640,616),17,WHITE,center=True,translated=True,max_width=270)
    badge(game,faces[1],(810,616),start=='+')
    game.text(f"{esc}   {translate('Retour',language)}",(910,616),17,WHITE,center=True,translated=True,max_width=146)
    if game.menu.message:game.text(game.menu.message,(640,658),18,GOLD,center=True,max_width=912)
