"""Author credits and fixed public links, styled by the existing menu."""
from jumpingjack.image_loading import load_image
import sys
import webbrowser
import pygame as pg
from jumpingjack.gpu_render import draw,SCALE
from jumpingjack.score_layout import draw_text
from jumpingjack.menu_footer import draw_footer
from jumpingjack.version import VERSION

AUTHOR='Franck Fornasari (Kraran)'
PROFILE_URL='https://github.com/Kraran'
REPOSITORY_URL='https://github.com/Kraran/JumpingJack'
PORTRAIT=pg.Rect(900,218,240,342)
LABELS=('Profil Kraran','Dépôt GitHub','Retour')
ACTIONS=('profile','repository','back')
RECTANGLES=(PORTRAIT,pg.Rect(108,578,340,42),pg.Rect(108,632,280,42))
TEXTS={
    'À propos':'About','À PROPOS':'ABOUT','Profil Kraran':'Kraran profile','Dépôt GitHub':'GitHub repository',
    'Plateformes, grands sauts et pouvoirs solaires.':'Platforms, mighty jumps and solar powers.',
    '5 mondes, 20 niveaux : de Gizeh aux lumières d’Hollywood.':'5 worlds, 20 levels: from Giza to the lights of Hollywood.',
    'CRÉATION':'CREATED BY','TECHNOLOGIE':'TECHNOLOGY','UNIVERS':'WORLDS',
    'Projet personnel, développé par passion.':'A personal project, made with passion.',
    'Inspiré par les sauts de Mighty Bomb Jack':'Inspired by the jumps of Mighty Bomb Jack',
    'et la fluidité de Hollow Knight.':'and the fluid movement of Hollow Knight.',
    'Cliquer pour ouvrir le profil':'Click to open the profile',
    'Impossible d’ouvrir le navigateur.':'Could not open the browser.',
}


def open_link(index):
    return webbrowser.open((PROFILE_URL,REPOSITORY_URL)[index],new=2)


def load_portrait(assets):
    image=load_image(str(assets/'about-author.jpg')).convert()
    # The source is already a 200×285 portrait: keep its aspect ratio.
    return pg.transform.smoothscale(image,(round(PORTRAIT.w*SCALE),round(PORTRAIT.h*SCALE)))


def render(game,portrait,selected):
    gold=(237,194,105);white=(246,236,210);muted=(174,191,191)
    game.text('À PROPOS',(108,130),42,white,True,max_width=1060)
    draw.line(game.canvas,gold,(110,205),(230,205),2)
    game.text('JUMPING JACK',(108,226),36,white,True,max_width=720)
    game.text('Plateformes, grands sauts et pouvoirs solaires.',(110,288),18,gold,max_width=740)
    game.text('5 mondes, 20 niveaux : de Gizeh aux lumières d’Hollywood.',(110,320),17,muted,max_width=740)
    technology=f'Python {sys.version_info.major}.{sys.version_info.minor} · Pygame {pg.version.ver} · GPU'
    for y,label,value in ((358,'VERSION',VERSION),(393,'CRÉATION',AUTHOR),(428,'TECHNOLOGIE',technology)):
        game.text(label,(110,y),12,gold,max_width=158)
        game.text(value,(284,y-3),17,white,max_width=550)
    game.text('Gizeh · Athènes · Neuschwanstein · New York · Hollywood',(110,465),14,gold,max_width=740)
    game.text('Projet personnel, développé par passion.',(110,499),16,muted,max_width=740)
    game.text('Inspiré par les sauts de Mighty Bomb Jack',(110,526),13,muted,max_width=740)
    game.text('et la fluidité de Hollow Knight.',(110,546),13,muted,max_width=740)
    game.canvas.blit_native(portrait,PORTRAIT.topleft)
    color=gold if selected==0 else (129,111,78)
    draw.rect(game.canvas,color,PORTRAIT.inflate(12,12),2)
    for x,side in ((PORTRAIT.left-12,1),(PORTRAIT.right+12,-1)):
        for y,vertical in ((PORTRAIT.top-12,1),(PORTRAIT.bottom+12,-1)):
            draw.line(game.canvas,gold,(x,y),(x+side*24,y),3)
            draw.line(game.canvas,gold,(x,y),(x,y+vertical*24),3)
    game.text('Franck Fornasari',(1020,580),18,white,True,True,max_width=300)
    game.text('Kraran',(1020,610),15,gold,center=True,max_width=280)
    game.text('Cliquer pour ouvrir le profil',(1020,641),12,muted,center=True,max_width=300)
    for index in (1,2):
        rect=RECTANGLES[index];active=selected==index
        draw.rect(game.canvas,(34,52,58) if active else (15,34,42),rect)
        if active:draw.rect(game.canvas,gold,rect,1)
        draw_text(game,LABELS[index],rect.inflate(-32,0),20,gold if active else white)
    draw_footer(game,'Retour',(110,682),muted)
    if game.menu.message:game.text(game.menu.message,(462,634),14,gold,max_width=390)
