"""The approved solar triumph, with prepared art and a safe native-HD layout."""
import math
import random
import pygame as pg
from jumpingjack.menu_footer import confirm_label
from jumpingjack.balance import cycle_multiplier
from jumpingjack.image_loading import load_image
from jumpingjack.localization import translate
from jumpingjack.results_art import panel

GOLD=(244,202,119)
WHITE=(249,237,204)
BUTTONS=((352,643,270,50),(655,643,274,50))
COLUMNS=((110,495,286,75),(415,495,207,75),(660,495,228,75),(927,495,242,75))


def buttons():return [pg.Rect(value) for value in BUTTONS]


class CycleFinaleArt:
    def __init__(self,game,assets):
        self.backgrounds={'jack':load_image(assets/'ui/cycle/triomphe-v1.png').convert(),
                          'jenny':load_image(assets/'ui/cycle/triomphe-jenny-v1.png').convert()}
        if any(bg.get_size()!=(1920,1080) for bg in self.backgrounds.values()):
            raise ValueError('Cycle background must be native HD')
        self.images=list(self.backgrounds.values());self.highlights=[]
        for rect in buttons():
            image=panel((round(rect.w*1.5),round(rect.h*1.5)),(13,54,57),GOLD,True)
            self.highlights.append(image);self.images.append(image)
        self.dust=pg.Surface((12,12),pg.SRCALPHA).convert_alpha()
        for radius,alpha in ((5,12),(3,50),(1,215)):pg.draw.circle(self.dust,(*GOLD,alpha),(6,6),radius)
        self.glow=pg.Surface((220,120),pg.SRCALPHA).convert_alpha()
        for radius in range(55,0,-1):
            pg.draw.ellipse(self.glow,(255,214,124,round(16*(1-radius/56))),
                            (110-radius*2,60-radius,4*radius,2*radius))
        self.images.extend((self.dust,self.glow))
        rng=random.Random(2001)
        self.particles=[(rng.uniform(130,1150),rng.uniform(205,445),rng.uniform(3,10),rng.uniform(0,math.tau)) for _ in range(28)]
        for size in (14,18,20,21,50):game.font(size,size==50)

    def draw(self,game,elapsed):
        game.canvas.blit_native(self.backgrounds[game.character],(0,0))
        opacity=70+round(22*math.sin(elapsed*.65))
        game.native_canvas.blit_faded(self.glow,(850,295),self.glow.get_rect(),opacity)
        for x,y,speed,phase in self.particles:
            yy=205+(y-205-elapsed*speed)%240
            xx=x+math.sin(elapsed*.4+phase)*6
            alpha=round(80+70*math.sin(elapsed*.7+phase)**2)
            game.native_canvas.blit_faded(self.dust,game.canvas.point((xx,yy)),self.dust.get_rect(),alpha)


def draw_finale(game):
    game.menu.results_cycle=True;game.menu.results_boss=False
    elapsed=max(0.,game.time-game.victory_started) if game.victory_started is not None else 20.
    game.cycle_art.draw(game,elapsed)
    language=game.settings.language
    def text(source,position,size=18,color=GOLD,**kwargs):
        game.text(translate(source,language),position,size,color,center=True,**kwargs)
    title=translate('CYCLE {cycle} ACCOMPLI',language).format(cycle=game.cycle)
    text(title,(640,44),50,serif=True,max_width=1000)
    text(game.menu.message or 'LE SOLEIL SE LÈVE À NOUVEAU',(640,84),18,max_width=1010)
    fraction=1-(1-min(1.,elapsed/1.5))**3
    summary=game.cycle_summary();duration=int(summary['elapsed'])
    values=(f'{round(summary["score"]*fraction):,}'.replace(',',' '),game.lives,
            round(summary['kills']*fraction),f'{duration//60:02}:{duration%60:02}')
    labels=('POINTS DU CYCLE','Vies restantes','Ennemis vaincus','TEMPS DU CYCLE')
    for (x,y,w,_h),label,value in zip(COLUMNS,labels,values):
        text(translate(label,language).upper(),(x+w/2,y+10),14,WHITE,max_width=w-32)
        game.results_art.number(game,value,(x+w/2,y+35),35,w-36)
    destination=translate('{place} · CYCLE {cycle} · SCORE ×{factor}',language).format(
        place=translate('GIZEH',language),cycle=game.cycle+1,factor=cycle_multiplier(game.cycle+1))
    text(destination,(640,604),20,max_width=474)
    for index,(rect,label) in enumerate(zip(buttons(),('Continuer','Sauvegarder'))):
        if index==game.menu.selected['win']:game.canvas.blit_native(game.cycle_art.highlights[index],rect.topleft)
        active=index==game.menu.selected['win']
        game.text(confirm_label(game,label) if active else label,rect.center,21,GOLD,
                  center=True,max_width=rect.w-48,translated=active)
