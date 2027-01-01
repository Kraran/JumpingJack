"""Menus for Game: pages, settings, volume, save slots, high scores and Game Over screen."""
from __future__ import annotations
import time
import pygame as pg
from jumpingjack import about
from jumpingjack.bezel_catalog import MODES as BEZEL_MODES
from jumpingjack.gpu_render import DESIGN,draw
from jumpingjack.localization import translate,fill,CODES
from jumpingjack.menu import PAGES as MENU_PAGES,ACTIONS,LABELS,DISABLED,WHITE,row,visual_index
from jumpingjack.savegame import AUTO_SAVE,SLOT_COUNT,capture as capture_save,restore as restore_save
from jumpingjack.high_scores import Initials,valid_initials
from jumpingjack import name_keyboard
from jumpingjack.menu_footer import confirm_label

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
        paused_menu=(attract_music or self.state in ('pause','save','overwrite','win','game_over','initials','character','skip_score','handoff','matchover','travel') or
                     self.state=='achievements' and self.menu.origin in ('pause','game_over') or
                     self.state=='help' and self.menu.help_origin=='pause' or
                     self.state=='highscores' and self.score_origin in ('win','game_over') or
                     self.state in ('settings','controls','languages','bezels','load','load_confirm') and self.menu.origin=='pause' or
                     self.state=='load' and self.menu.origin=='game_over')
        # After a boss falls, its results stay silent so its last line is heard alone;
        # the music starts on the world map instead.
        boss_results=self.state=='win' and self.menu.results_boss and not self.menu.results_cycle
        if self.music_ready:self.menu_music.update(self.settings.music and not boss_results and
                                                  (attract_music or self.state in MENU_PAGES or self.state in ('win','game_over','travel')),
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
        previous=self.state
        if page in ('pause','title'):self.menu.origin=page
        self.menu.end_volume_drag(self)
        self.gamepads.stop_rumble()
        self.state=page;self.acc=0.
        self.sync_menu_music()
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
        self.menu.enter(page,wait_for_release=bool(self.pad.menu_axis or (self.pad.axis if self.pad.menu_horizontal is None else self.pad.menu_horizontal)))
        self.controller_lost=False
        if page in ('save','load','title','pause'):self.menu.refresh_slots(self)
        if page=='load' and previous not in ('achievements','load_confirm'):
            if self.menu.slots[SLOT_COUNT].status=='ready':self.menu.selected[page]=SLOT_COUNT
            elif self.menu.selected[page]>=SLOT_COUNT:self.menu.selected[page]=0
        if page in ('highscores','initials'):self.menu.prepare_scores(self)

    def update_cursor(self,now,moved=False):
        if self.state not in (*MENU_PAGES,'win','game_over'):self.mouse_last_motion=None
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
        if kind in ('move','cursor'):
            if self.time-getattr(self,'last_menu_move',-1000.)<.035:return
            self.last_menu_move=self.time
        self.sound('menu_'+kind)

    def saves_available(self):
        # The list read on entering the page can be stale (a save written since): read again before refusing.
        if not self.menu.has_saves():self.menu.refresh_slots(self)
        return self.menu.has_saves()

    def no_save_yet(self):
        self.menu.message='Aucune sauvegarde pour l’instant.';return False

    def player_names(self):
        """Initials of every player of the current game, in turn order (None when unknown)."""
        player=getattr(self,'player',None);session=getattr(self,'hotseat',None)
        if session is None:return [player]
        names=list(session.names);names[session.active]=player
        return names

    def ask_player_initials(self,players):
        """A new game first asks each player's initials: saves and high scores then carry them."""
        self.new_players=players;self.new_names=[];self.new_characters=[]
        self.new_difficulties=['normal']*players
        self.show_player_initials(self.settings.last_player)

    def show_player_initials(self,text):
        self.initials_mode='player';self.initials=Initials(text)
        self.menu.selected['initials']=0;self.enter_menu('initials')

    def confirm_player_initials(self):
        if self.initials.text in self.new_names:
            self.menu.message='Ce nom est déjà pris par le joueur 1.' if self.settings.language=='fr' else 'Player 1 already uses this name.';self.menu_sound('denied');return
        preferred=self.settings.last_character_p2 if self.new_names else self.settings.last_character
        self.menu.selected['character']=ACTIONS['character'].index(preferred)
        self.enter_menu('character');self.menu_sound('name_ok')

    def _menu_character(self,action,choice,index):
        if action in ('left','right'):
            self.menu.move('character',-1 if action=='left' else 1);return
        if action!='activate':return
        self.new_names.append(self.initials.text)
        self.new_characters.append(choice)
        if len(self.new_names)<self.new_players:
            self.show_player_initials(self.settings.last_player_p2 or 'JENNY');return
        self.settings.last_player=self.new_names[0]
        self.settings.last_character=self.new_characters[0]
        if self.new_players==2:
            self.settings.last_player_p2=self.new_names[1]
            self.settings.last_character_p2=self.new_characters[1]
        self.save_settings()
        self.start_players(self.new_players,self.new_names,self.new_characters,self.new_difficulties)

    def cancel_initials(self):
        if self.initials_mode!='player':self.ask_skip_score();return
        # Back from player 2 returns to player 1's initials, as typed.
        if self.new_names:
            self.new_characters.pop()
            self.show_player_initials(self.new_names.pop())
        else:self.enter_menu('players')
        self.menu_sound('back')

    def claim_high_score(self,origin):
        """Record the run's score: directly under the player's initials, or ask for them (old saves)."""
        self.score_origin=origin
        self.pending_high_score=dict(score=self.score,level=self.level_id,outcome='game_over',run_id=self.run_id,difficulty=self.difficulty)
        self.initials_mode='score';self.initials=Initials(self.player);self.menu.selected['initials']=0
        if self.player is not None:self.submit_high_score()
        else:self.enter_menu('initials')

    def offer_high_score(self,then):
        """Leaving a run (main menu or quit) first records its high score, like Game Over does."""
        if (self.hotseat is not None or self.cheats or self.time_assisted or self.run_score_handled
                or not self.high_scores.qualifies(self.score,self.run_id,self.difficulty)):return False
        self.claim_high_score(then);return True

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
            # The initials page lets the player retry or skip the score.
            if self.state!='initials':self.enter_menu('initials')
            self.menu.message='Impossible d’enregistrer le score. Réessayez.'
            self.cache_text(self.menu.message,16,GOLD);self.menu_sound('denied');return
        medal=stored and self.pending_high_score.get('difficulty')=='veteran'
        channel=self.sound('veteran_medal') if medal else None
        self.score_highlight=self.run_id if stored else None
        self.run_score_handled=True;self.pending_high_score=None
        if self.score_origin=='quit' and self.state!='initials':
            # Keep the medal audible when the score is recorded on the way out.
            self.quit_medal=channel
            self.quit_requested=True;return
        manual=self.state=='initials'
        self.enter_menu('highscores')
        if manual:self.menu_sound('name_ok')
        elif not medal:self.menu_sound('confirm')

    def initials_action(self,action):
        editor=self.initials
        if action=='next':action=name_keyboard.keys(self.settings.language)[editor.index]
        if action=='submit':
            editor.text=editor.text.rstrip()
            if not valid_initials(editor.text):
                self.menu.message='Saisissez un nom.' if self.settings.language=='fr' else 'Enter a name.'
                self.menu_sound('denied');return
            if self.initials_mode=='player':self.confirm_player_initials()
            else:self.submit_high_score()
            return
        if action=='back':self.cancel_initials();return
        if action in ('left','right','up','down'):
            editor.index=name_keyboard.move(editor.index,action)
            self.menu_sound('cursor')
            return
        if action in ('erase','backspace'):
            if not editor.text:return
            editor.erase(selection=action=='backspace')
            self.menu_sound('erase')
        elif editor.type_letter(action):self.menu_sound('key')
        else:self.menu_sound('denied');return
        self.menu.message=''

    def menu_action(self,action,source=None,confirmed=False,repeat=False):
        if self.state=='win':return self.results_action(action)
        if self.state not in MENU_PAGES:return
        page=self.state
        if page=='initials':
            if action=='activate':
                if self.menu.selected[page]==0:self.initials_action('submit')
                else:self.cancel_initials()
            elif action=='back':self.cancel_initials()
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
        confirm='confirm'
        if page=='character' and action=='activate':
            confirm='difficulty_'+self.new_difficulties[len(self.new_names)]
        result=self._menu_action(action)
        if repeat and action in ('up','down') and page!='controls' and self.state==page:
            # A held key stops at the end of the list, like a held stick: only a new press wraps.
            if (visual_index(page,self.menu.selected[page])-visual_index(page,before[0]))*(1 if action=='down' else -1)<0:
                self.menu.selected[page]=before[0]
                if page=='help' and before[0]<len(self.menu.help_tabs):self.menu.help_tab=before[0]
        if result is False:self.menu_sound('denied')
        elif action=='back':self.menu_sound('back')
        elif action=='activate':
            if page!='pause' or self.state!='highscores' and not self.quit_requested:self.menu_sound(confirm)
        elif before!=(self.menu.selected[page],vars(self.settings).copy(),self.fullscreen,self.show_fps,self.sound_on,self.gamepads.rumble_enabled):
            self.menu_sound('move')

    # Back from each page that does not handle it itself; a callable target is
    # resolved when Back is pressed.
    MENU_BACK={
        'character':lambda self:self.enter_menu('initials'),
        'help':lambda self:self.enter_menu(self.menu.help_origin),
        'players':'title','matchover':'title','about':'title',
        'highscores':lambda self:self.leave_score_page(),
        'skip_score':'initials','controls':'settings','languages':'settings','bezels':'settings',
        'settings':lambda self:self.enter_menu(self.menu.origin),
        'load':lambda self:self.enter_menu(self.menu.origin),
        'save':'win','overwrite':'save','load_confirm':'load',
        'pause':lambda self:self.resume_from_menu(),
    }

    def _menu_action(self,action):
        page=self.state
        if page not in MENU_PAGES:return
        if page=='achievements':
            if action in ('up','down'):self.menu.move(page,-1 if action=='up' else 1)
            else:self.menu.achievements.action(self,action)
            return
        if self.quick_operation and page in ('overwrite','load_confirm'):
            if action=='back':return self.finish_quick_action(cancel=True)
            if action=='activate':return self.finish_quick_action(cancel=self.menu.selected[page]!=0)
        if page=='controls':self.menu.controls.action(self,action);return
        if page=='character' and action in ('up','down'):
            from jumpingjack.difficulty import MODES
            player=len(self.new_names)
            index=MODES.index(self.new_difficulties[player])
            self.new_difficulties[player]=MODES[(index+(-1 if action=='up' else 1))%len(MODES)]
            self.menu_sound('difficulty_'+self.new_difficulties[player])
            return
        if action in ('up','down'):
            self.menu.move(page,-1 if action=='up' else 1);return
        if action=='back':
            target=self.MENU_BACK.get(page)
            if callable(target):target(self)
            elif target is not None:self.enter_menu(target)
            return
        handler=getattr(self,'_menu_'+page,None)
        if handler is None:return
        index=self.menu.selected[page]
        return handler(action,self.menu.actions[page][index],index)

    def _menu_title(self,action,choice,index):
        if action!='activate':return
        if choice=='continue':return self.load_slot(AUTO_SAVE)
        if choice=='play':self.enter_menu('players')
        elif choice=='settings':self.menu.origin='title';self.enter_menu('settings')
        elif choice=='load':
            if not self.saves_available():return self.no_save_yet()
            self.enter_menu('load')
        elif choice=='highscores':
            self.score_origin='title';self.score_highlight=None;self.enter_menu('highscores')
        elif choice=='help':
            self.menu.help_origin='title';self.menu.selected['help']=self.menu.help_tab;self.enter_menu('help')
        elif choice=='about':self.menu.selected['about']=row('about','back');self.enter_menu('about')
        elif choice=='quit':self.quit_requested=True

    def _menu_pause(self,action,choice,index):
        if action=='right':self.menu.selected['pause']=row('pause','achievements');return
        if action=='left' and choice=='achievements':self.menu.selected['pause']=0;return
        if action!='activate':return
        if choice=='resume':self.resume_from_menu()
        elif choice=='achievements':self.menu.achievements.open(self)
        elif choice=='settings':self.menu.origin='pause';self.enter_menu('settings')
        elif choice=='load':
            if not self.saves_available():return self.no_save_yet()
            self.enter_menu('load')
        elif choice=='new_game':self.resume_from_menu(new_game=True)
        elif choice=='main_menu':
            self.menu.selected['title']=0
            if not self.offer_high_score('title'):self.enter_menu('title')
        elif choice=='help':self.menu.help_origin='pause';self.enter_menu('help')
        elif choice=='quit' and not self.offer_high_score('quit'):self.quit_requested=True

    def _menu_help(self,action,choice,index):
        if action in ('left','right'):
            self.menu.help_tab=(self.menu.help_tab+(-1 if action=='left' else 1))%len(self.menu.help_tabs)
            self.menu.selected['help']=self.menu.help_tab
        elif action=='activate':
            if choice=='back':self.enter_menu(self.menu.help_origin)
            else:self.menu.help_tab=index

    def _menu_about(self,action,choice,index):
        if action!='activate':return
        if choice=='back':self.enter_menu('title');return
        try:opened=about.open_link(index)
        except OSError:opened=False
        if not opened:
            self.menu.message='Impossible d’ouvrir le navigateur.'
            return False
        self.menu.message=''

    def _menu_skip_score(self,action,choice,index):
        if action!='activate':return
        if choice=='skip':self.leave_score_page()
        else:self.enter_menu('initials')

    def _menu_players(self,action,choice,index):
        if choice=='duo' and action=='friendly_fire':
            self.menu.friendly_fire=not self.menu.friendly_fire
            self.menu_sound('move')
            return
        if choice=='duo' and action in ('left','right'):
            from jumpingjack.difficulty import MODES
            n=MODES.index(self.menu.duo_difficulty)
            self.menu.select_duo_difficulty(MODES[(n+(1 if action=='right' else -1))%len(MODES)])
            self.menu_sound('difficulty_'+self.menu.duo_difficulty)
            return
        if action!='activate':return
        if choice=='back':self.enter_menu('title')
        elif choice=='duo':
            from jumpingjack.duo import Duo
            self.duo=Duo(self,self.menu.duo_difficulty,friendly_fire=self.menu.friendly_fire)
            self.state='duo'
            self.sync_menu_music()
        else:self.ask_player_initials(2 if choice=='two_players' else 1)

    def _menu_handoff(self,action,choice,index):
        if action=='activate':self.resume_from_menu()

    def _menu_matchover(self,action,choice,index):
        if action=='activate':self.enter_menu('title')

    def _menu_highscores(self,action,choice,index):
        if action=='activate':self.leave_score_page()

    def _menu_bezels(self,action,choice,index):
        if action=='activate':
            if choice=='back':self.enter_menu('settings')
            else:self.set_bezel(BEZEL_MODES[index])
        elif action in ('left','right'):
            self.step_bezel(-1 if action=='left' else 1)
            self.menu.selected['bezels']=BEZEL_MODES.index(self.settings.bezel)

    def _menu_languages(self,action,choice,index):
        if action in ('left','right') and choice=='language':self.menu.selected['languages']=index^1
        elif action=='activate':
            if choice=='back':self.enter_menu('settings')
            else:self.set_language(CODES[index])

    def _menu_save(self,action,choice,index):
        if action!='activate':return
        if choice=='back':self.enter_menu('win');return
        self.menu.slot_index=index
        if self.menu.slots[index].status!='empty':
            self.menu.selected['overwrite']=row('overwrite','cancel');self.enter_menu('overwrite')
        else:return self.save_slot(index)

    def _menu_load(self,action,choice,index):
        if action=='right' and choice=='slot' and self.menu.slots[index].status=='ready':
            self.menu.achievements.open(self,index);return
        if action!='activate':return
        if choice=='back':self.enter_menu(self.menu.origin);return
        if self.menu.origin=='pause' and self.menu.slots[index].status=='ready':
            # Loading from a run asks first: it replaces the game in progress.
            self.quick_operation='quick_load';self.quick_return='load'
            self.menu.slot_index=index;self.menu.selected['load_confirm']=row('load_confirm','cancel')
            self.enter_menu('load_confirm');return
        return self.load_slot(index)

    def _menu_overwrite(self,action,choice,index):
        if action!='activate':return
        if choice=='confirm':return self.save_slot(self.menu.slot_index)
        self.enter_menu('save')

    def _menu_load_confirm(self,action,choice,index):
        if action!='activate':return
        if choice=='confirm':return self.load_slot(self.menu.slot_index)
        self.enter_menu('load')

    def step_bezel(self,offset):
        self.set_bezel(BEZEL_MODES[(BEZEL_MODES.index(self.settings.bezel)+offset)%len(BEZEL_MODES)])

    def _menu_settings(self,action,choice,index):
        activate=action=='activate';offset=-1 if action=='left' else 1
        if choice=='display':self.toggle_fullscreen()
        elif choice=='resolution':return self.step_resolution(offset)
        elif choice=='vsync':self.toggle_vsync()
        elif choice=='rumble':
            self.gamepads.rumble_enabled=not self.gamepads.rumble_enabled
            if not self.gamepads.rumble_enabled:self.gamepads.stop_rumble()
            self.save_settings()
        elif choice=='fps':self.step_fps(offset)
        elif choice in ('sound','music'):
            if activate:self.toggle_sound() if choice=='sound' else self.toggle_music()
            else:self.adjust_volume(choice,offset)
        elif choice=='language':
            if activate:self.menu.selected['languages']=CODES.index(self.settings.language);self.enter_menu('languages')
            else:self.set_language(CODES[(CODES.index(self.settings.language)+offset)%len(CODES)])
        elif choice=='bezel':
            if activate:self.menu.selected['bezels']=BEZEL_MODES.index(self.settings.bezel);self.enter_menu('bezels')
            else:self.step_bezel(offset)
        elif activate and choice=='controls':self.enter_menu('controls')
        elif activate and choice=='back':self.enter_menu(self.menu.origin)

    def save_slot(self,index):
        if self.state=='duo':return self.duo.save_slot(index)
        if index==AUTO_SAVE or not self.can_save():return False
        try:self.saves.write(index,capture_save(self))
        except (OSError,ValueError,TypeError):
            self.enter_menu('save');self.menu.message='Échec de la sauvegarde. La case précédente est conservée.'
            return False
        else:
            self.settings.quick_slot=index;self.save_settings()
            self.menu.refresh_slots(self)
            self.menu.selected['win']=0;self.finish_results_reveal()
            self.enter_menu('win');self.menu.message=fill('Partie sauvegardée dans l’emplacement {slot}.',self.settings.language,slot=index+1)
            return True

    def load_slot(self,index):
        automatic=index in (SLOT_COUNT,AUTO_SAVE)
        slot=self.saves.read(AUTO_SAVE if automatic else index)
        if slot.status!='ready':
            self.menu.refresh_slots(self)
            self.menu.message='Cette case est vide ou ne peut pas être chargée.'
            return False
        try:restore_save(self,slot.data)
        except (ValueError,TypeError,KeyError):
            self.menu.message='Impossible de charger cette sauvegarde.'
            return False
        self.pending_world_intro=False
        if not automatic:
            self.settings.quick_slot=index
            self.save_settings()
        if 'duo' in slot.data:return True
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
        return fill('{shards} éclats solaires   ·   {time}   ·   {deaths} morts',self.settings.language,
                    shards=shards,time=f'{elapsed//60:02}:{elapsed%60:02}',deaths=deaths)

    def draw_game_over(self):
        self.canvas.blit(self.overlay_shade,(0,0))
        self.text('GAME OVER',(VIEW_W/2+3,243),88,(25,13,12),True,True,max_width=VIEW_W-100)
        self.text('GAME OVER',(VIEW_W/2,240),88,(247,154,70),True,True,max_width=VIEW_W-100)
        self.text('Vous avez perdu toutes vos vies.',(VIEW_W/2,330),24,center=True)
        self.text(f'{translate("Niveau",self.settings.language)} {self.level_id:02}',(VIEW_W/2,379),18,GOLD,center=True)
        self.text(self.game_over_results(),
                  (VIEW_W/2,420),22,center=True,max_width=VIEW_W-100,translated=True)
        self.text(f'SCORE  {self.score:,}'.replace(',',' '),(VIEW_W/2,461),24,GOLD,center=True,max_width=VIEW_W-100)
        if getattr(self,'duo_player',False):return
        if self.hotseat is not None:
            # A match goes on with the next player: nothing to choose.
            self.text('Entrée, Start ou A pour continuer',(VIEW_W/2,505),18,center=True,max_width=VIEW_W-100);return
        for index,(label,rect) in enumerate(zip(LABELS['game_over'],self.menu.rectangles('game_over'))):
            selected=index==self.menu.selected['game_over']
            draw.rect(self.canvas,(34,52,58) if selected else (15,34,42),rect)
            draw.rect(self.canvas,GOLD if selected else (58,76,80),rect,1)
            unavailable=ACTIONS['game_over'][index]=='load' and not self.menu.has_saves()
            self.text(confirm_label(self,label) if selected else label,rect.center,21,DISABLED if unavailable else GOLD if selected else WHITE,center=True,max_width=rect.w-24,translated=selected)
        if self.menu.message:self.text(self.menu.message,(VIEW_W/2,566),16,GOLD,center=True,max_width=VIEW_W-100)

    def game_over_action(self,action):
        """Game Over offers a new game, loading a save or the main menu; a match only goes on."""
        if self.hotseat is not None:
            if action=='activate':self.continue_or_restart()
            return
        if action in ('left','right','up','down'):
            step=-1 if action in ('left','up') else 1
            self.menu.selected['game_over']=(self.menu.selected['game_over']+step)%len(ACTIONS['game_over'])
            self.menu.message='';self.menu_sound('move');return
        if action!='activate':return
        choice=ACTIONS['game_over'][self.menu.selected['game_over']]
        if choice=='new_game':
            self.continue_or_restart();return
        if choice=='main_menu':
            # Like the pause's main menu: the high score page, if any, leads to the title.
            self.menu.selected['title']=0
            if not self.offer_high_score('title'):
                self.run_score_handled=True;self.enter_menu('title');self.menu_sound('confirm')
            return
        # The lost run's high score is recorded first, as for a new game:
        # its page comes back here, still on « Charger une partie ».
        if not self.cheats and not self.time_assisted and not self.run_score_handled and self.high_scores.qualifies(self.score,self.run_id,self.difficulty):
            self.claim_high_score('game_over');return
        self.run_score_handled=True
        if not self.saves_available():
            self.no_save_yet();self.cache_text(self.menu.message,16,GOLD);self.menu_sound('denied');return
        self.menu.origin='game_over';self.enter_menu('load');self.menu_sound('confirm')

    def overlay(self,title,sub,helptext,subtitle_y=365):
        self.canvas.blit(self.overlay_shade,(0,0))
        self.text(title,(VIEW_W/2,280),44,GOLD,True,True,max_width=VIEW_W-100)
        self.text(sub,(VIEW_W/2,subtitle_y),24,center=True,max_width=VIEW_W-100)
        self.text(helptext,(VIEW_W/2,605),18,center=True,max_width=VIEW_W-100)

