"""Immediate startup screen, independent of game assets and simulation."""
import math
import time
import pygame as pg
from jumpingjack.portability import sys_font
from jumpingjack.localization import translate
from jumpingjack.startup_catalog import SF_ROWS
from jumpingjack.version import VERSION


class LoadingCancelled(Exception):
    """The player closed the window or pressed Escape during startup."""


class LoadingScreen:
    def __init__(self,enabled=True,language='fr',cancellable=True):
        # cancellable=False (between two worlds): Escape is ignored and closing
        # the window is only noted in quit_requested, never raised.
        self.cancellable=cancellable;self.quit_requested=False
        self.enabled=enabled;self.active=True;self.progress=0.;self.labels={}
        self.language=language
        self.minimum_interval=0.;self.last_present=-math.inf;self.last_label=None
        if not enabled:return
        self.background=pg.Surface((1920,1080)).convert()
        for y in range(1080):
            t=y/1080
            pg.draw.line(self.background,(round(10+9*t),round(24+14*t),round(33+10*t)),(0,y),(1919,y))
        gold=(216,175,96);muted=(82,96,92)
        for radius in (155,172):pg.draw.circle(self.background,muted,(1450,410),radius,2)
        pg.draw.circle(self.background,gold,(1450,410),101,2)
        for ray in range(24):
            a=ray/24*math.tau
            pg.draw.line(self.background,gold,(round(1450+math.cos(a)*117),round(410+math.sin(a)*117)),
                         (round(1450+math.cos(a)*139),round(410+math.sin(a)*139)),2)
        pg.draw.polygon(self.background,(35,51,54),[(1050,835),(1390,540),(1730,835)])
        pg.draw.polygon(self.background,(27,42,47),[(1400,835),(1645,635),(1890,835)])
        pg.draw.line(self.background,muted,(158,836),(1762,836),1)
        self.title_font=sys_font(88,True)
        self.font=sys_font(27)
        self.small=sys_font(21)
        worlds=translate('Gizeh · Athènes · Neuschwanstein · New York · Hollywood',language)
        # Keep even the longer Cyrillic names on one line, clear of the solar motif.
        world_font=self.small
        for size in range(20,14,-1):
            if world_font.size(worlds)[0]<=1050:break
            world_font=sys_font(size)
        self.world_line=world_font.render(worlds,True,(231,206,153))
        self.sf_lines=[self.small.render(translate(text,language),True,(131,162,163)) for text in SF_ROWS['fr']]
        self.version_image=sys_font(17).render(VERSION,True,(131,151,151))
        self.static=[(self.small.render(translate('LES SABLES D’HORUS',language),True,gold),(162,252)),
                     (self.title_font.render('JUMPING JACK',True,(247,235,205)),(152,306)),
                     (self.font.render(translate('Cinq mondes, une aventure',language),True,(170,187,185)),(162,438)),
                     (self.world_line,(162,510)),
                     (self.version_image,(1762-self.version_image.get_width(),1018)),
                     (self.small.render(translate('Échap pour quitter',language),True,(131,151,151)),(162,895))]
        self.images=[self.background]+self.sf_lines+[image for image,pos in self.static]

    def show(self,canvas,screen,progress,label):
        self.progress=max(self.progress,min(1.,progress))
        if not self.enabled or not self.active:return
        for event in pg.event.get([pg.QUIT,pg.KEYDOWN]):
            if not self.cancellable:
                self.quit_requested=self.quit_requested or event.type==pg.QUIT
            elif event.type==pg.QUIT or event.key==pg.K_ESCAPE:raise LoadingCancelled()
        now=time.perf_counter()
        if label==self.last_label and self.progress<1 and now-self.last_present<self.minimum_interval:return
        self.last_present=now;self.last_label=label
        key=(label,round(self.progress*100))
        if key not in self.labels:
            self.labels[key]=(self.font.render(translate(label,self.language),True,(231,206,153)),
                              self.small.render(f'{key[1]:02} %',True,(231,206,153)))
        caption,percent=self.labels[key]
        canvas.begin();canvas.blit(self.background,(0,0))
        for image,position in self.static:canvas.blit(image,position)
        canvas.blit(self.sf_lines[min(2,int(self.progress*3))],(162,570))
        canvas.blit(caption,(162,660));canvas.blit(percent,(978-percent.get_width(),668))
        canvas.rect((43,61,64),(162,724,816,10))
        canvas.rect((237,194,105),(162,724,round(816*self.progress),10))
        canvas.present(screen)

    def release(self,canvas):
        self.active=False
        images=getattr(self,'images',[])+[image for pair in self.labels.values() for image in pair]
        for image in images:canvas.textures.pop(id(image),None)
        self.labels.clear()
        if self.enabled:
            self.images.clear();self.static.clear();self.background=None
            self.sf_lines.clear();self.world_line=None;self.version_image=None
