"""RetroBat-style shortcuts adapted to the game's existing menus and save slots."""
import time
import pygame as pg
from jumpingjack.cheat_codes import LEVELS as START_CODES
from jumpingjack.localization import translate
from jumpingjack.menu import PAGES,LABELS,LOAD_ORDER
from jumpingjack.savegame import SLOT_COUNT

SYSTEM_ACTIONS=('quit','quick_load','quick_save','main_menu','configuration','slot_previous','slot_next','section_previous','section_next')


class SystemControls:
    def code_key(self,key,mods=0):
        """Existing private title sequences take precedence over letter shortcuts."""
        if self.state!='title' or mods&(pg.KMOD_CTRL|pg.KMOD_ALT|pg.KMOD_GUI):return False
        character=pg.key.name(key).upper()
        prefix=self.menu.code if self.time-self.menu.code_time<=8 else ''
        return len(character)==1 and any(code.startswith(prefix+character) for code in START_CODES)

    def control_notice(self,source,**values):
        self.control_message=translate(source,self.settings.language).format(**values)
        self.control_message_until=time.perf_counter()+3.
        self.cache_text(self.control_message,14,(237,194,105),outlined=True)

    def draw_control_notice(self):
        if time.perf_counter()<getattr(self,'control_message_until',0.):
            self.text(self.control_message,(1096,160),14,(237,194,105),center=True,max_width=330,outlined=True)

    def system_action(self,action,source=None):
        if self.state in ('travel','handoff','matchover','initials','character','skip_score'):return False
        if self.state=='controls' and self.menu.controls.mode:return False
        if action=='quit':
            if self.state not in ('play','pause','title'):return False
            page='pause' if self.state!='title' else 'title'
            if self.state!=page:self.enter_menu(page)
            self.menu.selected[page]=self.menu.actions[page].index('quit')
            self.menu.hold.begin(page,self.menu.selected[page],source or ('pad','quit'))
        elif action=='main_menu':
            if self.quick_operation:self.finish_quick_action(cancel=True)
            if self.state=='play':self.menu.selected['pause']=0;self.enter_menu('pause')
            elif self.state=='pause':self.resume_from_menu()
            elif self.state=='win':self.results_action('activate')
            elif self.state=='game_over':self.continue_or_restart()
            elif self.state in PAGES:
                self.enter_menu('pause' if self.menu.origin=='pause' else 'title')
        elif action=='pause':
            if self.state in ('play',*PAGES):return self.system_action('main_menu')
            return False
        elif action=='configuration':
            if self.state not in ('play','pause','title','settings','controls','help','about','highscores'):return False
            if self.state in ('play','pause'):self.menu.origin='pause'
            elif self.state=='title':self.menu.origin='title'
            self.enter_menu('settings')
        elif action in ('section_previous','section_next'):
            offset=-1 if action=='section_previous' else 1
            if self.state=='controls':self.menu.controls.change_tab(offset)
            elif self.state=='help':self.menu_action('left' if offset<0 else 'right')
            elif self.state=='load':
                position=LOAD_ORDER.index(self.menu.selected['load'])
                self.menu.selected['load']=LOAD_ORDER[max(0,min(len(LOAD_ORDER)-1,position+offset*5))]
            elif self.state in ('languages','bezels','save'):
                self.menu.selected[self.state]=max(0,min(len(LABELS[self.state])-1,self.menu.selected[self.state]+offset*5))
            else:return False
        elif action in ('slot_previous','slot_next'):
            if self.state not in ('play','pause','win','save','load','title'):return False
            self.settings.quick_slot=(self.settings.quick_slot+(-1 if action=='slot_previous' else 1))%5
            for page in ('save','load'):self.menu.selected[page]=self.settings.quick_slot
            self.save_settings()
            self.control_notice('Case de sauvegarde : {slot}/5',slot=self.settings.quick_slot+1)
        elif action in ('quick_save','quick_load'):
            if action=='quick_save':
                if not self.can_save():return True
            elif self.state not in ('play','pause','title','win'):return False
            slot=self.settings.quick_slot;status=self.saves.read(slot).status
            if action=='quick_load' and status!='ready':
                self.control_notice('Cette case est vide ou ne peut pas être chargée.');return True
            self.quick_return=self.state;self.quick_operation=action
            self.menu.slot_index=slot
            if action=='quick_save' and status=='empty':self.finish_quick_action()
            else:
                page='overwrite' if action=='quick_save' else 'load_confirm'
                self.menu.selected[page]=1;self.enter_menu(page)
        else:return False
        return True

    def finish_quick_action(self,cancel=False):
        operation=self.quick_operation;origin=self.quick_return
        self.quick_operation=None;self.quick_return=None
        if cancel:
            if origin=='play':self.resume_from_menu()
            else:self.enter_menu(origin)
            return True
        slot=self.menu.slot_index
        success=self.save_slot(slot) if operation=='quick_save' else self.load_slot(slot)
        if success:
            if operation=='quick_save':
                self.enter_menu('win')
            if slot==SLOT_COUNT:self.control_notice('Sauvegarde automatique')
            else:self.control_notice('Sauvegarde : case {slot}' if operation=='quick_save' else 'Chargement : case {slot}',slot=slot+1)
        elif operation=='quick_load':
            message=self.menu.message
            self.enter_menu(origin if origin in ('win','load') else 'pause' if origin in ('play','pause') else 'title');self.menu.message=message
        return success

    def system_key(self,key,mods=0,repeat=False):
        if self.state=='initials' or self.state=='controls' and self.menu.controls.mode:return False
        if self.code_key(key,mods):return False
        for action in SYSTEM_ACTIONS:
            if self.bindings.key(action,key,mods):
                if repeat:return True
                return self.system_action(action,('keyboard-shortcut',key))
        for action in ('capture','fullscreen','sound','fps','stats'):
            if self.bindings.key(action,key,mods):
                # The sound key only wakes a seated hero, like the legacy input path.
                if action=='sound' and self.state=='play' and (self.rest.active or self.wake_blocked):return False
                if not repeat:self.shortcut(action)
                return True
        if self.state in ('play','win','game_over') and any(self.bindings.key(a,key,mods) for a in ('rewind','fast_forward')):return True
        return False

    def system_pad(self,pad):
        if self.state=='controls' and pad.time_direction:return True
        if self.state=='initials' and 'pause' in pad.actions_pressed and 'confirm' not in pad.actions_pressed:return False
        if 'quit' in pad.actions_held and self.menu.hold.source==('pad','quit'):return True
        for action in SYSTEM_ACTIONS:
            if action in pad.actions_pressed and self.system_action(action,('pad','quit') if action=='quit' else None):return True
        if 'pause' in pad.actions_pressed and self.system_action('pause'):return True
        for action in ('fullscreen','capture','fps','stats','sound'):
            if action=='sound' and self.state=='play' and (self.rest.active or self.wake_blocked):continue
            if action in pad.actions_pressed:self.shortcut(action);return True
        return False
