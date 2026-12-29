"""In-game HUD drawing for Game: panel, counters, score, gauges and diagnostics."""
from __future__ import annotations
import time
import pygame as pg
from jumpingjack.settings import FpsMode
from jumpingjack.best_times import clock_text,centiseconds
from jumpingjack import bavaria_levels,greece_levels,hollywood_levels,new_york_levels,secret_crypt,sewer_levels
from jumpingjack import hud_layout
from jumpingjack.attract import NOTICE as ATTRACT_NOTICE
from jumpingjack.balance import cycle_multiplier
from jumpingjack.gpu_render import DESIGN,SCALE
from jumpingjack.level_bonus import sample as sample_life_bonus
from jumpingjack.lives import life_position
from jumpingjack.localization import translate
from jumpingjack.rendering import pixel

GOLD=(237,194,105)  # Same gold as main.GOLD, like the other drawing modules.
VIEW_W=DESIGN[0]


class Hud:
    def counter_text(self,txt,pos,size,color,max_width=None):
        """Draw a short numeric label like '07 / 52' from cached outlined glyphs,
        placed and scaled exactly like text(..., outlined=True) on the whole string."""
        font=self.font(size)
        w=font.size(txt)[0]
        factor=min(1.,max_width*SCALE/w) if max_width is not None and w else 1.
        x,y=self.canvas.point(pos);pad=pixel(3*factor)
        for index,glyph in enumerate(txt):
            if glyph==' ':continue
            s=self.cache_text(glyph,size,color,outlined=True)
            width=max(1,pixel((s.get_width()-6)*factor));height=max(1,pixel((s.get_height()-6)*factor))
            left=x+pixel(font.size(txt[:index])[0]*factor)
            self.native_canvas.blit(s,(left-pad,y-pad,width+pad*2,height+pad*2))

    def draw_performance(self):
        # F3 temporarily toggles the detailed panel without changing the saved mode.
        if (self.show_fps==FpsMode.FULL)!=self.show_stats:self.draw_diagnostics()
        elif self.show_fps==FpsMode.NORMAL:self.draw_fps()

    def draw_diagnostics(self):
        now=time.perf_counter()
        if now-self.diagnostic_time>=.25:
            self.update_diagnostics()
            self.diagnostic_time=now
        self.canvas.blit_native(self.diagnostic_panel,(922,134))

    def update_diagnostics(self):
        status=self.presentation
        fr=self.settings.language=='fr'
        times=[t*1000 for t in self.frame_intervals if t>0]
        ordered=sorted(times)
        def mean(samples):return sum(samples)/len(samples) if samples else 0.
        def percentile(p):return ordered[(len(ordered)*p-1)//100] if ordered else 0.
        avg=mean(times)
        hz=status.refresh_hz or 60
        target=1000/hz
        width,height=self.output_size()
        native=self.native_canvas
        backend='GPU' if native.gpu else 'CPU'
        sync='VSync' if status.vsync else ('Limiteur' if fr else 'Pacer')
        rate=f'{hz} Hz' if status.refresh_known else f'~{hz} Hz'
        cpu=mean(self.submission_times)*1000
        present=mean(self.present_times)*1000
        fps=f'{1000/avg:.1f} FPS' if avg else '— FPS'
        self.diagnostic_lines=(
            fps,
            f'{avg:.2f} ms  /  {target:.2f} ms',
            f'P95  {percentile(95):.2f} ms     P99  {percentile(99):.2f} ms     Max  {percentile(100):.2f} ms',
            f'{"Rendu" if fr else "Draw"} CPU  {cpu:.2f} ms     {"Présentation" if fr else "Present"}  {present:.2f} ms',
            f'{width} × {height}   ·   {rate}   ·   {sync}   ·   {"Physique" if fr else "Physics"} 120 Hz',
            f'{backend}  {status.renderer}   ·   {native.draw_calls} {"appels" if fr else "draws"}   ·   {len(native.textures)} textures')
        # Redraw one native-resolution surface only four times a second.
        panel=self.diagnostic_panel
        native.evict([panel])
        panel.fill((8,26,34,232))
        pg.draw.rect(panel,(95,128,134),panel.get_rect(),1)
        def line(index,x,y,size,color,limit,right=False):
            image=self.font(size).render(self.diagnostic_lines[index],True,color)
            if image.get_width()>limit:
                image=pg.transform.smoothscale(image,(limit,image.get_height()))
            panel.blit(image,(x-image.get_width() if right else x,y))
        white=(244,238,218)
        line(0,15,6,20,GOLD,210)
        line(1,494,14,14,white,262,True)
        graph=pg.Rect(15,51,480,52)
        pg.draw.rect(panel,(4,15,22),graph)
        for i,ms in enumerate(reversed(times[-120:])):
            height=max(1,min(graph.h,round(ms/target*graph.h/2)))
            color=(91,208,184) if ms<=target*1.1 else GOLD if ms<target*1.5 else (254,117,95)
            pg.draw.rect(panel,color,(graph.right-4*(i+1),graph.bottom-height,3,height))
        pg.draw.line(panel,(184,201,207),graph.midleft,graph.midright)
        for i in range(2,6):line(i,15,111+30*(i-2),13,white if i<4 else (188,211,213),480)

    def draw_fps(self):
        now=time.perf_counter()
        if now-self.fps_updated>=.25:
            total=sum(self.frame_intervals)
            self.fps_count=min(999,round(len(self.frame_intervals)/total)) if total>0 else 0
            self.fps_updated=now
        digits=str(self.fps_count)
        for index,digit in enumerate(digits):self.text(digit,(1200-9*(len(digits)-index),141),12,outlined=True)
        self.text('FPS',(1213,143),10,GOLD,outlined=True)

    def hud_notice(self,message,y,size):
        self.text(message,(VIEW_W/2,y),size,GOLD,center=True,max_width=1000,outlined=True)

    def hud(self,alpha=1.):
        if getattr(self,"duo_player",False):return
        self.canvas.blit_native(self.hud_panel,(0,0))
        seconds=self.timer_seconds()
        if seconds is not None:
            timer=clock_text(centiseconds(seconds))
            self.results_art.icon(self,'time',(391,30),True)
            width=min(110,self.font(20).size(timer)[0]/SCALE)
            self.counter_text(timer,(391-width/2,50),20,GOLD,max_width=110)
        self.draw_control_notice()
        if self.hotseat is not None:
            self.text(f'JOUEUR {self.hotseat.active+1}',(180,108),23,GOLD,True,True,max_width=300,outlined=True)
        if self.cheats:
            self.text('CHEAT : '+', '.join(self.cheats),(180,140),12,GOLD,center=True,max_width=330,outlined=True)
        if self.time_assisted:
            self.text('SCORE HORS CLASSEMENT',(180,160),12,GOLD,center=True,max_width=330,outlined=True)
        if self.timeline.mode:
            self.text('REWIND' if self.timeline.mode<0 else 'FAST FORWARD ×3',
                      (180,184),14,GOLD,center=True,max_width=330,outlined=True)
        self.text('VIES',hud_layout.LIVES_LABEL,11,GOLD,max_width=45,outlined=True)
        visible=self.lives+(1 if self.hero_death.active and self.lives else 0)
        for index in range(6):
            self.canvas.blit_native(self.life_symbol if index<visible else self.life_symbol_empty,life_position(index))
        if self.lives>6:self.text(f'× {self.lives}',(302,20),10,GOLD,max_width=36,outlined=True)
        self.text('LES ABÎMES D’HADÈS' if self.in_hades else 'HOLLYWOOD · L’ENVERS DU RÊVE' if self.level_id>=17 else 'LES HAUTS DE MANHATTAN' if self.level_id>=13 else 'LES CIMES DU ROI' if self.level_id>=9 else 'LES HAUTEURS D’HÉLIOS' if self.level_id>=5 else 'LES SABLES D’HORUS',hud_layout.TITLE,18,center=True,max_width=432,outlined=True)
        label={1:'NIVEAU 01  /  LE SEUIL DU DÉSERT',2:'NIVEAU 02  /  LE DÉSERT',3:'NIVEAU 03  /  LE TEMPLE',4:'NIVEAU 04  /  LA TOUR',**greece_levels.HUD_LABELS,**bavaria_levels.HUD_LABELS,**new_york_levels.HUD_LABELS,**hollywood_levels.HUD_LABELS}[self.level_id]
        if self.in_malibu:
            label='Malibu Beach'
        elif self.in_sewers:
            label=f'{self.sewer_stage} / '+sewer_levels.title(self.sewer_stage,self.settings.language)
        elif self.in_crypt:
            label=secret_crypt.LABELS[self.settings.language]
        elif self.in_secret_excursion:
            from jumpingjack.secret_olympus_catalog import LABELS as OLYMPUS_LABELS
            from jumpingjack.secret_cave_catalog import LABELS as SECRET_LABELS
            label=(OLYMPUS_LABELS if self.in_secret_olympus else SECRET_LABELS)[self.settings.language]
        if self.in_hades:
            from jumpingjack.hades_levels import TITLES
            label=f'H{self.secret_hades["stage"]} / '+translate(TITLES[self.secret_hades['stage']-1],self.settings.language)
        self.text(label,hud_layout.LEVEL,11,(198,209,199),center=True,max_width=432,outlined=True)
        self.text('CYCLE',(968,70),12,GOLD,max_width=60,outlined=True)
        self.text('×',(1110,70),12,GOLD,outlined=True)
        factor=cycle_multiplier(self.cycle)
        for start,value in ((1032,self.cycle),(1130,factor)):
            for index,digit in enumerate(str(value)):
                self.text(digit,(start+index*8,70),12,GOLD,outlined=True)
        shown_score=self.score
        if self.state=='win' and self.victory_started is not None:
            shown_score-=self.victory_lives*100*factor-sample_life_bonus(self.time-self.victory_started,self.victory_lives,factor).points
        digits=f'{shown_score:,}'.replace(',',' ')
        label_width=min(100,self.cache_text('SCORE  ',20,GOLD).get_width()/SCALE)
        score_x=hud_layout.SCORE[0]-(label_width+sum(6 if digit==' ' else 12 for digit in digits))/2
        self.text('SCORE  ',(score_x,hud_layout.SCORE[1]),20,GOLD,max_width=100,outlined=True)
        score_x+=label_width
        for digit in digits:
            if digit==' ':score_x+=6;continue
            self.text(digit,(score_x,hud_layout.SCORE[1]),20,GOLD,outlined=True)
            score_x+=12
        animation_time=self.previous_elapsed+(self.elapsed-self.previous_elapsed)*max(0.,min(1.,alpha))
        self.crystal_sprites.draw(self.canvas,*hud_layout.CRYSTAL,animation_time,bob=False)
        self.counter_text(f'{len(self.taken):02} / {len(self.gems)}',hud_layout.CRYSTAL_COUNT,23,GOLD,max_width=76)
        self.medallion_sprites.draw(self.canvas,*hud_layout.MEDALLION,animation_time,hud=True)
        medal_count=len(self.secret_state['collected']) if self.in_secret_excursion else self.medallions.count
        self.counter_text(f'{medal_count} / {4 if self.in_hades else 3}',hud_layout.MEDALLION_COUNT,20,GOLD,max_width=62)
        if self.extra_life_notice>0:self.text('VIE +1 OBTENUE',hud_layout.EXTRA_LIFE,10,GOLD,center=True,max_width=290,outlined=True)
        self.draw_solar_gauge(alpha)
        if getattr(self,'is_attract',False):
            self.text(ATTRACT_NOTICE,(VIEW_W/2,682),16,GOLD,center=True,max_width=1100,outlined=True)
        elif self.state=='play' and self.hero.x<1000 and (self.tower_config is None or self.hero.y>self.tower_config.BASE_Y-180):
            self.canvas.blit(self.help_panel,((VIEW_W-self.help_panel.get_width())//2,665))
            self.text('Stick / ← →  Bouger    A / Espace  Saut    Bas / S  Accroupir    RT / B / F  Tir    Maintenir A  Planer',(VIEW_W/2,682),16,center=True,max_width=1040)

    def draw_solar_gauge(self,alpha=1.,low=None):
        if low is None:low=self.energy.value<self.energy.ray_cost
        color=(247,144,65) if low else GOLD
        animation_time=self.previous_elapsed+(self.elapsed-self.previous_elapsed)*max(0.,min(1.,alpha))
        self.solar_gauge.draw(self.canvas,self.energy.fraction(alpha),animation_time,low)
        if self.energy.value<=0:self.text('ÉPUISÉE',hud_layout.ENERGY_WARNING,10,color,center=True,max_width=200,outlined=True)
        elif self.energy.warning>0:self.text('ÉNERGIE INSUFFISANTE',hud_layout.ENERGY_WARNING,10,(255,160,91),center=True,max_width=200,outlined=True)
