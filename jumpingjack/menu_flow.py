"""Menus for Game: pages, settings, volume, save slots, high scores and Game Over screen."""
from __future__ import annotations
import time
import pygame as pg
from jumpingjack import about
from jumpingjack.bezel_catalog import MODES as BEZEL_MODES
from jumpingjack.gpu_render import DESIGN
from jumpingjack.localization import translate,CODES
from jumpingjack.menu import PAGES as MENU_PAGES,LABELS
from jumpingjack.savegame import capture as capture_save,restore as restore_save
from jumpingjack.high_scores import Initials

# Same values as in main.py; tests/test_regressions.py checks that they match.
GOLD=(237,194,105)
VIEW_W=DESIGN[0]


class MenuFlow:
    def title(self):
        self.menu.draw(self,'title')

    def save_settings(self):
        self.settings.fullscreen=self.fullscreen
        self.settings.sound=self.sound_on
        self.settings.rumble=self.gamepads.rumble_enabled
        self.settings.show_fps=self.show_fps
        self.menu.save_failed=not self.settings.save(self.settings_path)

    def toggle_sound(self):
        self.sound_on=not self.sound_on
        if self.sound_on and self.settings.sound_volume==0:
            self.settings.sound_volume=100;self.apply_sound_volume()
        self.update_sound_positions()
        self.save_settings()

    def sync_menu_music(self):
        attract_music=(getattr(self,'is_attract',False) or
                       getattr(self,'attract',None) is not None and self.attract.active)
        paused_menu=(attract_music or self.state in ('pause','save','overwrite','win','game_over','initials','skip_score','handoff','matchover','travel') or
                     self.state=='help' and self.menu.help_origin=='pause' or
                     self.state=='highscores' and self.score_origin in ('win','game_over') or
                     self.state in ('settings','controls','languages','bezels','load','load_confirm') and self.menu.origin=='pause')
        if self.music_ready:self.menu_music.update(self.settings.music and (attract_music or self.state in MENU_PAGES or self.state in ('win','game_over','travel')),
                                                  volume=self.settings.music_volume/100*(.7 if paused_menu else 1.))

    def adjust_volume(self,kind,direction):
        # Start from the shown value: a muted channel reads 0 %, whatever volume it remembers.
        enabled=self.sound_on if kind=='sound' else self.settings.music
        if not enabled and direction<0:return
        current=getattr(self.settings,kind+'_volume') if enabled else 0
        self.set_volume(kind,current+direction*10)

    def set_volume(self,kind,value,persist=True):
        key=kind+'_volume'
        value=max(0,min(100,round(value)))
        setattr(self.settings,key,value)
        if kind=='sound':
            self.sound_on=value>0;self.apply_sound_volume()
        else:self.settings.music=value>0;self.sync_menu_music()
        if persist:self.save_settings()

    def toggle_music(self):
        self.settings.music=not self.settings.music
        if self.settings.music and self.settings.music_volume==0:self.settings.music_volume=100
        self.save_settings();self.sync_menu_music()

    def enter_menu(self,page):
        if page in ('pause','title'):self.menu.origin=page
        self.menu.end_volume_drag(self)
        self.gamepads.stop_rumble()
        self.state=page;self.acc=0.
        self.sync_menu_music()
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
        self.menu.enter(page,wait_for_release=bool(self.pad.menu_axis or (self.pad.axis if self.pad.menu_horizontal is None else self.pad.menu_horizontal)))
        self.controller_lost=False
        if page in ('save','load','title','pause'):self.menu.refresh_slots(self)
        if page in ('highscores','initials'):self.menu.prepare_scores(self)

    def update_cursor(self,now,moved=False):
        if self.state not in (*MENU_PAGES,'win'):self.mouse_last_motion=None
        elif moved:self.mouse_last_motion=now
        visible=self.mouse_last_motion is not None and now-self.mouse_last_motion<3.
        if pg.mouse.get_visible()!=visible:pg.mouse.set_visible(visible)

    def resume_from_menu(self,new_game=False):
        if new_game:
            players=2 if self.hotseat is not None else 1
            self.new_game(players)
            self.pending_world_intro=True
            if players==2:self.enter_menu('handoff');return
        if self.pending_world_intro:
            self.pending_world_intro=False
            self.world_journey.begin_intro()
            self.state='travel';self.acc=0.
            self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
            self.gamepads.stop_rumble();self.spatial_audio.stop()
            self.sync_menu_music()
            return
        self.state='play';self.acc=0.
        self.sync_menu_music()
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
        self.menu_gameplay_blocked=True
        self.rumble_death_animation()
        self.update_cursor(time.perf_counter())

    def menu_sound(self,kind):
        if kind=='move':
            if self.time-getattr(self,'last_menu_move',-1000.)<.035:return
            self.last_menu_move=self.time
        self.sound('menu_'+kind)

    def saves_available(self):
        # The list read on entering the page can be stale (a save written since): read again before refusing.
        if not self.menu.has_saves():self.menu.refresh_slots(self)
        return self.menu.has_saves()

    def no_save_yet(self):
        self.menu.message='Aucune sauvegarde pour l’instant.';return False

    def offer_high_score(self,then):
        """Leaving a run (main menu or quit) first offers its high score, like Game Over does."""
        if (self.hotseat is not None or self.cheats or self.time_assisted or self.run_score_handled
                or not self.high_scores.qualifies(self.score,self.run_id)):return False
        self.score_origin=then
        self.pending_high_score=dict(score=self.score,level=self.level_id,outcome='game_over',run_id=self.run_id)
        self.initials=Initials();self.menu.selected['initials']=0
        self.enter_menu('initials');return True

    def ask_skip_score(self):
        # A reflex Back press must not throw away a high score: ask first, Cancel preselected.
        self.menu.selected['skip_score']=1;self.enter_menu('skip_score');self.menu_sound('back')

    def leave_score_page(self):
        if self.state in ('initials','skip_score'):self.run_score_handled=True;self.pending_high_score=None
        if self.score_origin in ('win','game_over'):
            self.state=self.score_origin;self.sync_menu_music()
        elif self.score_origin=='quit':self.quit_requested=True
        else:self.enter_menu('title')

    def submit_high_score(self):
        if self.cheats or self.time_assisted:
            self.pending_high_score=None;self.run_score_handled=True;self.leave_score_page();return
        if self.pending_high_score is None:return
        try:
            stored=self.high_scores.submit(self.initials.text,**self.pending_high_score)
        except (OSError,ValueError):
            self.menu.message='Impossible d’enregistrer le score. Réessayez.'
            self.cache_text(self.menu.message,16,GOLD);self.menu_sound('denied');return
        self.score_highlight=self.run_id if stored else None
        self.run_score_handled=True;self.pending_high_score=None
        self.enter_menu('highscores');self.menu_sound('confirm')

    def initials_action(self,action):
        if action=='submit':self.submit_high_score();return
        if action=='next':
            if self.initials.index==2:self.submit_high_score();return
            self.initials.index+=1
        elif action=='back':
            if self.initials.index==0:self.ask_skip_score();return
            self.initials.index-=1
        else:self.initials.step(horizontal={'left':-1,'right':1}.get(action,0),vertical={'up':-1,'down':1}.get(action,0))
        self.menu_sound('move')

    def menu_action(self,action,source=None,confirmed=False,repeat=False):
        if self.state=='win':return self.results_action(action)
        if self.state not in MENU_PAGES:return
        page=self.state
        if page=='initials':
            if action=='activate':
                if self.menu.selected[page]==0:self.initials_action('submit')
                else:self.ask_skip_score()
            elif action=='back':self.ask_skip_score()
            else:self.initials_action(action)
            return
        if page=='handoff' and action=='back':return
        if action=='back' and page=='title':
            # Back moves to Quit; keeping Back held confirms it, as the footer says.
            self.menu.hold.cancel();self.menu.selected['title']=len(self.menu.rectangles('title'))-1;self.menu_sound('move')
            if source is not None:self.menu.hold.begin(page,self.menu.selected['title'],source)
            return
        if action=='activate' and self.menu.needs_hold(page) and not confirmed:
            self.menu.hold.begin(page,self.menu.selected[page],source or ('keyboard',pg.K_RETURN));return
        if action!='activate':self.menu.hold.cancel()
        before=(self.menu.selected[page],vars(self.settings).copy(),self.fullscreen,self.show_fps,self.sound_on,self.gamepads.rumble_enabled)
        result=self._menu_action(action)
        if repeat and action in ('up','down') and page!='controls' and self.state==page:
            # A held key stops at the end of the list, like a held stick: only a new press wraps.
            if (self.menu.selected[page]-before[0])*(1 if action=='down' else -1)<0:
                self.menu.selected[page]=before[0]
                if page=='help' and before[0]<len(self.menu.help_tabs):self.menu.help_tab=before[0]
        if result is False:self.menu_sound('denied')
        elif action=='back':self.menu_sound('back')
        elif action=='activate':self.menu_sound('confirm')
        elif before!=(self.menu.selected[page],vars(self.settings).copy(),self.fullscreen,self.show_fps,self.sound_on,self.gamepads.rumble_enabled):
            self.menu_sound('move')

    def _menu_action(self,action):
        page=self.state
        if page not in MENU_PAGES:return
        if self.quick_operation and page in ('overwrite','load_confirm'):
            if action=='back':return self.finish_quick_action(cancel=True)
            if action=='activate':return self.finish_quick_action(cancel=self.menu.selected[page]!=0)
        if page=='controls':self.menu.controls.action(self,action);return
        if action in ('up','down'):
            self.menu.move(page,-1 if action=='up' else 1);return
        if action=='back':
            if page=='help':self.enter_menu(self.menu.help_origin)
            elif page in ('players','matchover','about'):self.enter_menu('title')
            elif page=='highscores':self.leave_score_page()
            elif page=='skip_score':self.enter_menu('initials')
            elif page=='controls':self.enter_menu('settings')
            elif page=='settings':self.enter_menu(self.menu.origin)
            elif page=='save':self.enter_menu('win')
            elif page=='load':self.enter_menu(self.menu.origin)
            elif page=='overwrite':self.enter_menu('save')
            elif page=='languages':self.enter_menu('settings')
            elif page=='bezels':self.enter_menu('settings')
            elif page=='pause':self.resume_from_menu()
            else:self.quit_requested=True
            return
        index=self.menu.selected[page]
        if page=='pause' and action=='activate':
            label=LABELS[page][index]
            if label=='Reprendre':self.resume_from_menu()
            elif label=='Configuration':self.menu.origin=page;self.enter_menu('settings')
            elif label=='Charger une partie':
                if not self.saves_available():return self.no_save_yet()
                self.enter_menu('load')
            elif label=='Nouvelle partie':self.resume_from_menu(new_game=True)
            elif label=='Menu principal':
                self.menu.selected['title']=0
                if not self.offer_high_score('title'):self.enter_menu('title')
            elif label=='Aide':self.menu.help_origin=page;self.enter_menu('help')
            elif not self.offer_high_score('quit'):self.quit_requested=True
            return
        if page=='help':
            if action in ('left','right'):
                self.menu.help_tab=(self.menu.help_tab+(-1 if action=='left' else 1))%len(self.menu.help_tabs)
                self.menu.selected['help']=self.menu.help_tab
            elif action=='activate':
                if index==len(self.menu.help_tabs):self.enter_menu(self.menu.help_origin)
                else:self.menu.help_tab=index
            return
        if page=='about':
            if action=='activate':
                if index==2:self.enter_menu('title')
                else:
                    try:opened=about.open_link(index)
                    except OSError:opened=False
                    if not opened:
                        self.menu.message='Impossible d’ouvrir le navigateur.'
                        return False
                    self.menu.message=''
            return
        if page=='skip_score':
            if action=='activate':
                if index==0:self.leave_score_page()
                else:self.enter_menu('initials')
            return
        if page in ('players','handoff','matchover'):
            if action!='activate':return
            if page=='players':
                if index==2:self.enter_menu('title')
                else:self.start_players(index+1)
            elif page=='handoff':self.resume_from_menu()
            else:self.enter_menu('title')
            return
        if page=='bezels':
            if action=='activate':
                if index==len(BEZEL_MODES):self.enter_menu('settings')
                else:self.set_bezel(BEZEL_MODES[index])
            elif action in ('left','right'):
                offset=-1 if action=='left' else 1
                self.set_bezel(BEZEL_MODES[(BEZEL_MODES.index(self.settings.bezel)+offset)%len(BEZEL_MODES)])
                self.menu.selected['bezels']=BEZEL_MODES.index(self.settings.bezel)
            return
        if page=='languages':
            if action in ('left','right') and index<len(CODES):self.menu.selected[page]=index^1
            elif action=='activate':
                if index==len(CODES):self.enter_menu('settings')
                else:self.set_language(CODES[index])
            return
        if page in ('save','load','overwrite'):
            if action!='activate':return
            if page=='overwrite':
                if index==0:return self.save_slot(self.menu.slot_index)
                else:self.enter_menu('save')
            elif index==5:self.enter_menu('win' if page=='save' else self.menu.origin)
            elif page=='save':
                self.menu.slot_index=index
                if self.menu.slots[index].status!='empty':
                    self.menu.selected['overwrite']=1;self.enter_menu('overwrite')
                else:return self.save_slot(index)
            elif self.menu.origin=='pause' and self.menu.slots[index].status=='ready':
                self.quick_operation='quick_load';self.quick_return='load'
                self.menu.slot_index=index;self.menu.selected['load_confirm']=1
                self.enter_menu('load_confirm')
            else:return self.load_slot(index)
            return
        if page=='settings':
            if index==0:self.toggle_fullscreen()
            elif index==1:self.toggle_vsync()
            elif index==2:
                if action=='activate':self.toggle_sound()
                else:self.adjust_volume('sound',-1 if action=='left' else 1)
            elif index==3:
                self.gamepads.rumble_enabled=not self.gamepads.rumble_enabled
                if not self.gamepads.rumble_enabled:self.gamepads.stop_rumble()
                self.save_settings()
            elif index==4:
                self.show_fps=not self.show_fps;self.save_settings()
            elif action=='activate' and index==5:self.enter_menu('controls')
            elif action=='activate' and index==6:
                self.menu.selected['languages']=CODES.index(self.settings.language);self.enter_menu('languages')
            elif action in ('left','right') and index==6:
                offset=-1 if action=='left' else 1
                self.set_language(CODES[(CODES.index(self.settings.language)+offset)%len(CODES)])
            elif index==7:
                if action=='activate':self.toggle_music()
                else:self.adjust_volume('music',-1 if action=='left' else 1)
            elif action=='activate' and index==8:
                self.menu.selected['bezels']=BEZEL_MODES.index(self.settings.bezel);self.enter_menu('bezels')
            elif action in ('left','right') and index==8:
                offset=-1 if action=='left' else 1
                self.set_bezel(BEZEL_MODES[(BEZEL_MODES.index(self.settings.bezel)+offset)%len(BEZEL_MODES)])
            elif action=='activate' and index==9:self.enter_menu(self.menu.origin)
        elif action=='activate':
            if page=='title' and index==4:
                self.menu.help_origin=page;self.menu.selected['help']=self.menu.help_tab;self.enter_menu('help')
            elif page=='highscores':self.leave_score_page()
            elif page=='controls':self.enter_menu('settings')
            elif index==0:
                if page=='title':self.enter_menu('players')
                else:self.resume_from_menu()
            elif index==1:
                self.menu.origin=page;self.enter_menu('settings')
            elif index==2:
                if page=='title' and not self.saves_available():return self.no_save_yet()
                self.enter_menu('load')
            elif page=='title' and index==3:
                self.score_origin='title';self.score_highlight=None;self.enter_menu('highscores')
            elif page=='title' and index==5:
                self.menu.selected['about']=2;self.enter_menu('about')
            else:self.quit_requested=True

    def save_slot(self,index):
        if not self.can_save():return False
        try:self.saves.write(index,capture_save(self))
        except (OSError,ValueError,TypeError):
            self.enter_menu('save');self.menu.message='Échec de la sauvegarde. La case précédente est conservée.'
            return False
        else:
            self.settings.quick_slot=index;self.save_settings()
            self.menu.refresh_slots(self)
            self.menu.selected['win']=0;self.finish_results_reveal()
            self.enter_menu('win');self.menu.message=f'Partie sauvegardée dans l’emplacement {index+1}.'
            return True

    def load_slot(self,index):
        slot=self.saves.read(index)
        if slot.status!='ready':
            self.menu.refresh_slots(self)
            self.menu.message='Cette case est vide ou ne peut pas être chargée.'
            return False
        try:restore_save(self,slot.data)
        except (ValueError,TypeError,KeyError):
            self.menu.message='Impossible de charger cette sauvegarde.'
            return False
        self.pending_world_intro=False
        self.settings.quick_slot=index
        self.save_settings()
        if slot.data.get('between_levels',False):
            self.state='win';self.continue_or_restart()
        else:self.resume_from_menu()
        return True

    def game_over_results(self):
        shards=self.run_totals['shards']+len(self.taken)
        elapsed=int(self.run_totals['elapsed']+self.elapsed)
        deaths=self.run_totals['deaths']+self.deaths
        if self.in_crypt or self.in_malibu:
            parent=self.secret_state['parent'];bank=self.secret_state['banked']
            # Earlier visits are already credited to the suspended fight.
            shards=self.run_totals['shards']+parent['level_stats']['shards']+bank['shards']+self.level_stats['shards']
            elapsed+=int(parent['elapsed']+bank['elapsed'])
            deaths+=parent['deaths']+bank['deaths']
        elif self.secret_malibu:
            summary=self.level_summary()
            shards=self.run_totals['shards']+summary['shards']
            elapsed=int(self.run_totals['elapsed']+summary['elapsed'])
            deaths=self.run_totals['deaths']+summary['deaths']
        elif self.secret_crypt:
            shards=self.run_totals['shards']+self.level_stats['shards']
        if self.in_secret_zeus:
            parent=self.secret_zeus['parent']
            elapsed+=int(parent['elapsed']);deaths+=parent['deaths']
        if self.in_hades:
            bank=self.secret_hades['banked'];shards+=bank['shards'];elapsed+=int(bank['elapsed']);deaths+=bank['deaths']
            parent=self.secret_hades['parent']
            while parent is not None:
                shards+=parent['level_stats']['shards'];elapsed+=int(parent['elapsed']);deaths+=parent['deaths']
                parent=parent.get('secret_olympus',{}).get('parent')
        return f'{shards} éclats solaires   ·   {elapsed//60:02}:{elapsed%60:02}   ·   {deaths} morts'

    def draw_game_over(self):
        self.canvas.blit(self.overlay_shade,(0,0))
        self.text('GAME OVER',(VIEW_W/2+3,243),88,(25,13,12),True,True,max_width=VIEW_W-100)
        self.text('GAME OVER',(VIEW_W/2,240),88,(247,154,70),True,True,max_width=VIEW_W-100)
        self.text('Vous avez perdu toutes vos vies.',(VIEW_W/2,330),24,center=True)
        self.text(f'{translate("Niveau",self.settings.language)} {self.level_id:02}',(VIEW_W/2,379),18,GOLD,center=True)
        self.text(self.game_over_results(),
                  (VIEW_W/2,420),22,center=True,max_width=VIEW_W-100)
        self.text(f'SCORE  {self.score:,}'.replace(',',' '),(VIEW_W/2,461),24,GOLD,center=True,max_width=VIEW_W-100)
        self.text('Entrée, Start ou A pour continuer' if self.hotseat is not None else 'Entrée, Start ou A pour une nouvelle partie',(VIEW_W/2,505),18,center=True,max_width=VIEW_W-100)

    def overlay(self,title,sub,helptext,subtitle_y=365):
        self.canvas.blit(self.overlay_shade,(0,0))
        self.text(title,(VIEW_W/2,280),44,GOLD,True,True,max_width=VIEW_W-100)
        self.text(sub,(VIEW_W/2,subtitle_y),24,center=True,max_width=VIEW_W-100)
        self.text(helptext,(VIEW_W/2,605),18,center=True,max_width=VIEW_W-100)

