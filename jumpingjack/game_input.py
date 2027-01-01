"""Keyboard, mouse and gamepad input for Game, and its main loop."""
from __future__ import annotations
import time
import pygame as pg
from jumpingjack.attract import input_event as attract_input,pad_activity as attract_pad
from jumpingjack.cheat_codes import BOSSES as BOSS_CODES,HADES_STAGES,SEWER_STAGES
from jumpingjack.gamepad import merge_axis
from jumpingjack.localization import fill
from jumpingjack.gpu_render import SCALE
from jumpingjack.menu import PAGES as MENU_PAGES
from jumpingjack import name_keyboard
from jumpingjack.pad_prompts import pad_style
from jumpingjack.rendering import integer_viewport
from jumpingjack.time_control import SPEED as TIME_SPEED

# Same values as in main.py; tests/test_regressions.py checks that they match.
W,H=1920,1080
STEP=1/120
GOLD=(237,194,105)


class GameInput:
    @property
    def pad(self):return self._pad

    @pad.setter
    def pad(self,snapshot):
        self._pad=snapshot
        self.bindings.style=pad_style(snapshot.name,self.settings.controller_type)

    def update_menu_hold(self,dt,keys,mouse_down=False):
        if self.menu.hold.source is None:return
        if self.state not in MENU_PAGES:self.menu.hold.cancel();return
        source,button=self.menu.hold.source
        if source=='keyboard':held=bool(keys[button])
        elif source=='keyboard-shortcut':held=self.bindings.held('quit',keys)
        elif source=='mouse':held=mouse_down
        elif button=='quit':held='quit' in self.pad.actions_held
        elif button=='start':held=self.pad.start_held
        elif button=='cancel':held=self.pad.cancel_held or 'cancel' in self.pad.actions_held
        else:held=self.pad.jump_held if self.pad.confirm_held is None else self.pad.confirm_held
        if self.menu.hold.update(dt,self.state,self.menu.selected[self.state],held):
            self.menu_action('activate',confirmed=True)

    def menu_key(self,key,text='',mods=0,repeat=False):
        if self.system_key(key,mods):return
        if self.state=='players' and self.menu.selected['players']==2 and key==pg.K_f:
            if not repeat:self.menu_action('friendly_fire')
            return
        if self.state=='achievements' and key==pg.K_m:
            if not repeat:self.menu_action('medals')
            return
        if self.state=='win':
            for binding,action in (('menu_left','left'),('menu_right','right'),('menu_up','up'),('menu_down','down'),('confirm','activate'),('cancel','back')):
                if self.bindings.key(binding,key,mods):self.results_action(action);break
            return
        if self.state=='controls':self.menu.controls.key(self,key,mods=mods);return
        if self.state=='initials':
            if key in (pg.K_RETURN,pg.K_KP_ENTER):self.initials_action('submit')
            elif key==pg.K_SPACE:self.initials_action(' ')
            elif key==pg.K_ESCAPE:self.cancel_initials()
            elif key==pg.K_BACKSPACE:self.initials_action('backspace')
            elif key in (pg.K_LEFT,pg.K_RIGHT,pg.K_UP,pg.K_DOWN):
                self.initials_action({pg.K_LEFT:'left',pg.K_RIGHT:'right',pg.K_UP:'up',pg.K_DOWN:'down'}[key])
            else:
                char=text or pg.key.name(key)
                if len(char)==1:self.initials_action(char)
            return
        if self.state=='title':
            character=text or ({getattr(pg,f'K_KP{i}'):str(i) for i in range(10)}.get(key,pg.key.name(key)))
            typed=len(character)==1 and character.isascii() and character.isalnum()
            if not typed and key not in (pg.K_LSHIFT,pg.K_RSHIFT,pg.K_LCTRL,pg.K_RCTRL,
                                         pg.K_LALT,pg.K_RALT,pg.K_CAPSLOCK,pg.K_NUMLOCK):self.menu.code=''
            if typed and self.menu.feed_code(character,self.time):
                code=self.menu.code_used;level_id=self.menu.code_level
                if code in BOSS_CODES and self.encounter_class(level_id) is None:
                    self.menu.message=fill('{code} : ce boss n’est pas encore disponible.',self.settings.language,code=code)
                    self.cache_text(self.menu.message,12,GOLD)
                    self.menu_sound('denied')
                    return
                self.new_game();self.start_level(level_id)
                self.cheats=[code]
                if code=='SP01':self.enter_secret_cave()
                elif code in SEWER_STAGES:self.start_sewer(SEWER_STAGES[code])
                elif code in ('SP02','BOS6','BOS7') or code in HADES_STAGES:
                    self.enter_secret_olympus()
                    if code=='BOS6':self.enter_secret_zeus()
                    elif code=='BOS7':
                        self.enter_hades(stage=4)
                        self.enter_sobek()
                    elif code in HADES_STAGES:self.enter_hades(stage=HADES_STAGES[code])
                elif code in BOSS_CODES:self.enter_sobek()
                self.resume_from_menu()
                return
            if typed and self.menu.code and not any(self.bindings.key(action,key,mods) for action in ('menu_up','menu_down','menu_left','menu_right','confirm','cancel')):return
        if self.bindings.key('menu_up',key,mods):self.menu_action('up',repeat=repeat)
        elif self.bindings.key('menu_down',key,mods):self.menu_action('down',repeat=repeat)
        elif self.bindings.key('menu_left',key,mods):self.menu_action('left')
        elif self.bindings.key('menu_right',key,mods):self.menu_action('right')
        elif self.bindings.key('confirm',key,mods):self.menu_action('activate',source=('keyboard',key))
        elif self.bindings.key('cancel',key,mods) or self.state=='pause' and self.bindings.key('pause',key,mods):self.menu_action('back',source=('keyboard',key))
        elif self.bindings.key('restart',key,mods) and self.state=='pause' and not (self.hero_death.active or self.resurrection.active):self.restart_level();self.state='play'

    def menu_pointer(self,position):
        if self.native_canvas.gpu:
            factor=self.native_canvas.pointer_size[0]/W*SCALE
            return position[0]/factor,position[1]/factor
        size,offset=integer_viewport(self.screen.get_size(),(W,H))
        factor=size[0]/W*SCALE
        return (position[0]-offset[0])/factor,(position[1]-offset[1])/factor

    def handle_pad(self, pad):
        attract=getattr(self,'attract',None)
        if attract is not None and attract_pad(pad):
            if attract.wake(fade=True):
                self.pad=pad;return
        if pad.activity or pad.menu_axis or pad.confirm_pressed or pad.cancel_pressed or pad.start_pressed or pad.back_pressed or pad.actions_pressed:
            self.input_device='pad'
        if self.state=='controls':
            self.pad=pad
            if not self.menu.controls.mode and self.system_pad(pad):return
            self.menu.controls.pad(self,pad);return
        previous_inputs=self.pad.raw_inputs
        lost=pad.disconnected or (self.pad.connected and not pad.connected)
        if lost:self.menu.hold.cancel()
        reconnected=pad.connected and not self.pad.connected and self.controller_lost
        self.pad=pad
        if pad.connected:self.controller_lost=False
        # Reconnecting clears the warning, but a button held during reconnect
        # must not resume the paused game. The next deliberate press can resume.
        if reconnected and self.state=='pause':return
        if self.state=='play' and lost:
            self.menu.selected['pause']=0;self.enter_menu('pause')
            self.controller_lost=True
            return
        if self.state=='initials' and not pad.actions_held.intersection(('quick_save','quick_load')):
            # One edit per press, even if the player holds the button down.
            pressed=pad.raw_inputs-previous_inputs
            _,_,(erase,space)=self.bindings.style
            if f'b:{erase}' in pressed:
                self.initials_action('erase');return
            if f'b:{space}' in pressed:
                self.initials_action(' ');return
        if self.system_pad(pad):return
        if pad.time_direction and self.state in ('play','win','game_over') and (pad.time_direction<0 or self.state!='play'):
            # A temporal chord must not also move, restart, pause or acknowledge
            # a death/victory screen through a configurable button binding.
            self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
            return
        if pad.activity or pad.axis or pad.jump_held or pad.jump_pressed or pad.down_held or pad.fire_pressed or pad.sound_pressed or pad.start_pressed or pad.back_pressed:
            self.pending_activity=True
        if self.state=='play' and (self.rest.active or self.wake_blocked):return
        if self.state=='play' and pad.fire_pressed and not (pad.start_pressed or pad.back_pressed):
            self.pending_fire=True
        if pad.sound_pressed:self.toggle_sound()
        for action in pad.actions_pressed:
            if action in ('fullscreen','capture','fps','stats'):self.shortcut(action)
        if self.state=='play' and 'drop' in pad.actions_pressed and 'combo' not in self.bindings.data['pad']['drop']:
            self.pending_jump=self.pending_drop=True
        if self.state=='play' and 'glide' in pad.actions_pressed and not self.hero.grounded:self.pending_jump=True
        if self.state=='travel':
            if lost:self.controller_lost=True
            if self.world_journey.can_skip and (pad.confirm_pressed or pad.cancel_pressed or not pad.mapped and (pad.jump_pressed or pad.start_pressed or pad.back_pressed)):
                self.finish_world_journey()
            return
        if pad.back_pressed and not pad.start_pressed and self.state in ('play','pause') and not (self.hero_death.active or self.resurrection.active):
            self.restart_level();self.state='play'
            return
        if self.state=='initials':
            horizontal=pad.axis if pad.menu_horizontal is None else pad.menu_horizontal
            direction=(pad.menu_axis,0) if pad.menu_axis else (0,horizontal)
            waiting=self.menu.wait_for_release
            if direction==(0,0):self.menu.wait_for_release=False
            if pad.start_pressed:self.initials_action('submit')
            elif pad.confirm_pressed or pad.jump_pressed and not pad.menu_axis and not pad.mapped:self.initials_action('next')
            elif pad.cancel_pressed or pad.back_pressed and not pad.mapped:self.initials_action('back')
            elif not waiting and direction!=(0,0) and (direction!=self.initials.direction or self.time>=self.initials.next_repeat):
                self.initials.next_repeat=self.time+(.38 if direction!=self.initials.direction else .12)
                self.initials_action(('down' if direction[0]>0 else 'up') if direction[0] else ('right' if direction[1]>0 else 'left'))
            self.initials.direction=direction
            return
        if self.state in (*MENU_PAGES,'win'):
            if pad.cancel_pressed or (pad.back_pressed and not pad.mapped) or (pad.start_pressed and self.state=='pause'):
                self.menu_action('back',source=('pad','cancel') if pad.cancel_pressed else None);return
            horizontal=pad.axis if pad.menu_horizontal is None else pad.menu_horizontal
            selected=self.menu.selected[self.state]
            if self.state=='players' and selected==2 and pad.fire_pressed and not pad.confirm_pressed:
                self.menu_action('friendly_fire')
                return
            adjust=self.menu.pad_move(self.state,pad.menu_axis,horizontal,self.time)
            if selected!=self.menu.selected[self.state]:self.menu_sound('move')
            if adjust and self.state=='character' and pad.menu_axis:
                self.menu_action('down' if pad.menu_axis>0 else 'up')
            elif adjust:self.menu_action('right' if horizontal>0 else 'left')
            if pad.confirm_pressed or (pad.start_pressed and not pad.mapped) or (pad.jump_pressed and not pad.menu_axis and not pad.mapped):
                self.menu_action('activate',source=('pad','start' if pad.start_pressed else 'confirm'))
            return
        if self.state=='game_over':
            horizontal=pad.axis if pad.menu_horizontal is None else pad.menu_horizontal
            before=self.menu.selected['game_over']
            # Either stick direction steps through the buttons, with its sound.
            sideways=self.menu.pad_move('game_over',pad.menu_axis,horizontal,self.time)
            stepped=before!=self.menu.selected['game_over']
            self.menu.selected['game_over']=before
            if sideways:self.game_over_action('right' if horizontal>0 else 'left')
            elif stepped:self.game_over_action('down' if pad.menu_axis>0 else 'up')
            if pad.confirm_pressed or (not pad.mapped and (pad.start_pressed or pad.jump_pressed)):
                self.game_over_action('activate')
        elif self.state=='win' and (pad.confirm_pressed or (not pad.mapped and (pad.start_pressed or pad.jump_pressed))):
            self.continue_or_restart()
        elif self.state=='play' and pad.start_pressed:
            self.menu.selected['pause']=0;self.enter_menu('pause')
        elif self.state=='play' and pad.jump_pressed:
            self.pending_jump=True
            self.pending_drop=pad.down_held and 'combo' in self.bindings.data['pad']['drop']

    def shortcut(self,action):
        if action=='capture':self.screenshots.request()
        elif action=='fullscreen':self.toggle_fullscreen()
        elif action=='sound':self.toggle_sound()
        elif action=='stats':
            self.show_stats=not self.show_stats
            self.diagnostic_time=-1.
        elif action=='fps':self.step_fps(1)

    def step_fps(self,offset):
        from jumpingjack.settings import FpsMode
        self.show_fps=FpsMode((self.show_fps+offset)%len(FpsMode))
        self.show_stats=False
        self.fps_updated=self.diagnostic_time=-1.
        self.save_settings()

    def advance_simulation(self,dt,axis=0,held=False,down=False,activity=False):
        mode=self.timeline.requested_mode(self)
        self.timeline.set_mode(self,mode)
        if mode<0:
            self.timeline.rewind(self,dt)
        elif self.state=='play' and not self.attract.active:
            self.acc+=dt*(TIME_SPEED if mode>0 else 1)
            if mode>0:self.time+=dt*(TIME_SPEED-1)
            while self.acc>=STEP:
                was_dying=self.hero_death.active or self.resurrection.active
                self.update(STEP,axis,held,self.pending_jump,self.pending_drop,self.pending_fire,
                            self.pending_activity or activity or self.pad.activity,down=down)
                self.pending_jump=False;self.pending_drop=False;self.pending_fire=False;self.pending_activity=False;self.acc=max(0.,self.acc-STEP)
                if was_dying and not (self.hero_death.active or self.resurrection.active):self.acc=0.;break
                if self.state!='play':break
        return mode

    def run(self,frames=0,screenshot=None):
        if getattr(self,'startup_intro',None) is not None:
            from jumpingjack.origin_story import play_startup
            play_startup(self,frames)
        running=not self.quit_requested;count=0
        previous=time.perf_counter()
        monitor=getattr(self,'freeze_monitor',None)
        while running:
            if monitor is not None:monitor.tick(time.perf_counter(),self.state in ('play','duo'))
            self.pacer.wait(self.presentation.vsync,self.presentation.refresh_hz)
            now=time.perf_counter()
            wall_dt=now-previous
            dt=min(wall_dt,.1)
            previous=now
            self.time+=dt
            attract_activity=False;attract_woke=False
            for e in pg.event.get():
                if e.type==pg.KEYDOWN:self.input_device='keyboard'
                elif e.type==pg.MOUSEBUTTONDOWN:self.input_device='mouse'
                if self.state=='duo':
                    if e.type==pg.QUIT:running=False
                    elif e.type in (pg.JOYDEVICEADDED,pg.JOYDEVICEREMOVED,pg.CONTROLLERDEVICEADDED,pg.CONTROLLERDEVICEREMOVED):
                        self.gamepads.refresh()
                    elif e.type==pg.WINDOWFOCUSLOST:self.duo.paused=True
                    elif e.type in (pg.MOUSEMOTION,pg.MOUSEBUTTONDOWN) and self.duo.page:
                        self.update_cursor(time.perf_counter(),moved=True)
                        if self.menu.pointer(self.duo.page,self.menu_pointer(e.pos)) and e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                            self.duo.key(pg.K_RETURN)
                    elif e.type==pg.KEYDOWN and not getattr(e,'repeat',False):
                        if self.bindings.key('capture',e.key,getattr(e,'mod',0)):self.screenshots.request()
                        else:self.duo.key(e.key)
                    continue
                if self.state=='controls' and not self.attract.active and not self.attract.input_blocked and self.menu.controls.event(self,e):
                    attract_activity=True;continue
                if e.type==pg.WINDOWFOCUSGAINED:self.attract.focused=True
                if e.type==pg.WINDOWFOCUSLOST:
                    self.attract.focused=False
                    attract_woke=self.attract.wake() or attract_woke
                if attract_input(e):
                    attract_activity=True
                    attract_woke=self.attract.wake(fade=True) or attract_woke
                if attract_woke and e.type!=pg.QUIT:continue
                if e.type==pg.MOUSEMOTION and any(getattr(e,'rel',(0,0))):
                    self.update_cursor(time.perf_counter(),moved=True)
                if e.type==pg.QUIT:running=False
                elif e.type in (pg.JOYDEVICEADDED,pg.JOYDEVICEREMOVED,pg.CONTROLLERDEVICEADDED,pg.CONTROLLERDEVICEREMOVED,pg.CONTROLLERDEVICEREMAPPED):
                    self.gamepads.refresh()
                elif e.type in (pg.WINDOWMOVED,pg.WINDOWSIZECHANGED):self.refresh_display_status()
                elif e.type==pg.WINDOWFOCUSLOST:
                    self.menu.hold.cancel()
                    self.menu.end_volume_drag(self)
                    self.gamepads.stop_rumble()
                    if self.state=='play':self.menu.selected['pause']=0;self.enter_menu('pause')
                elif self.state=='travel' and e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                    if self.world_journey.can_skip:self.finish_world_journey()
                elif self.state=='game_over' and self.hotseat is not None and e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                    # Same as Enter / A: the results and world journey screens accept a click too.
                    self.continue_or_restart()
                elif self.state=='game_over' and self.hotseat is None and e.type in (pg.MOUSEMOTION,pg.MOUSEBUTTONDOWN):
                    selected=self.menu.selected['game_over']
                    hovered=self.menu.pointer('game_over',self.menu_pointer(e.pos))
                    if hovered and selected!=self.menu.selected['game_over']:self.menu.message='';self.menu_sound('move')
                    if hovered and e.type==pg.MOUSEBUTTONDOWN and e.button==1:self.game_over_action('activate')
                elif e.type==pg.MOUSEBUTTONUP and e.button==1:
                    if self.menu.hold.source==('mouse',0):self.menu.hold.cancel()
                    self.menu.drag_volume(self,self.menu_pointer(e.pos))
                    self.menu.end_volume_drag(self)
                elif e.type==pg.MOUSEMOTION and self.menu.drag_volume(self,self.menu_pointer(e.pos)):
                    pass
                elif e.type in (pg.MOUSEMOTION,pg.MOUSEBUTTONDOWN) and self.state in (*MENU_PAGES,'win'):
                    if self.state=='players' and self.menu.selected['players']==2 and e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                        from jumpingjack.difficulty import MODES
                        if self.menu.friendly_fire_box.collidepoint(self.menu_pointer(e.pos)):
                            self.menu_action('friendly_fire')
                            continue
                        for mode,box in zip(MODES,self.menu.duo_boxes()):
                            if box.collidepoint(self.menu_pointer(e.pos)):
                                self.menu.select_duo_difficulty(mode)
                                self.menu_sound('difficulty_'+mode)
                    if self.state=='character' and e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                        from jumpingjack.difficulty import MODES
                        for mode,box in zip(MODES,self.menu.difficulty_boxes()):
                            if box.collidepoint(self.menu_pointer(e.pos)):
                                self.new_difficulties[len(self.new_names)]=mode
                                self.menu_sound('difficulty_'+mode)
                    if self.state=='initials':
                        point=self.menu_pointer(e.pos)
                        for index,rect in enumerate(name_keyboard.BOXES):
                            if rect.collidepoint(point):
                                if index!=self.initials.index and e.type==pg.MOUSEMOTION:self.menu_sound('cursor')
                                self.initials.index=index
                                if e.type==pg.MOUSEBUTTONDOWN and e.button==1:self.initials_action('next')
                                break
                        continue
                    selected=self.menu.selected[self.state]
                    hovered=self.menu.pointer(self.state,self.menu_pointer(e.pos))
                    if e.type==pg.MOUSEMOTION and hovered and selected!=self.menu.selected[self.state]:self.menu_sound('move')
                    if hovered and e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                        if self.state=='load' and self.menu.achievement_link(self.menu_pointer(e.pos)):
                            self.menu_action('right')
                        elif not self.menu.click_volume(self,self.menu_pointer(e.pos)):
                            self.menu_action('activate',source=('mouse',0))
                        else:self.menu_sound('move')
                elif e.type==pg.KEYDOWN:
                    mods=getattr(e,'mod',0)
                    if self.system_key(e.key,mods,getattr(e,'repeat',False)):continue
                    if self.code_key(e.key,mods):
                        if not getattr(e,'repeat',False):self.menu_key(e.key,getattr(e,'unicode',''),mods)
                        continue
                    if (getattr(e,'repeat',False) and (self.state in MENU_PAGES or self.state in ('win','game_over','travel'))
                            and any(self.bindings.key(a,e.key,mods) for a in ('confirm','cancel','pause'))):continue
                    if getattr(e,'repeat',False) and any(self.bindings.key(a,e.key,mods) for a in ('fullscreen','sound','capture','fps','stats','restart')):continue
                    if (self.state=='initials' and getattr(e,'repeat',False)
                            and e.key not in (pg.K_LEFT,pg.K_RIGHT,pg.K_UP,pg.K_DOWN,pg.K_BACKSPACE)):continue
                    if self.state!='initials' and self.bindings.key('capture',e.key,mods):
                        if not getattr(e,'repeat',False):self.screenshots.request()
                        continue
                    if self.state=='travel' and (self.bindings.key('confirm',e.key,mods) or self.bindings.key('cancel',e.key,mods)):
                        if self.world_journey.can_skip:self.finish_world_journey()
                        continue
                    self.pending_activity=True
                    if self.state=='play' and (self.rest.active or self.wake_blocked):continue
                    if self.state=='initials':self.menu_key(e.key,getattr(e,'unicode',''),mods)
                    elif self.bindings.key('fullscreen',e.key,mods):
                        self.toggle_fullscreen()
                    elif self.bindings.key('stats',e.key,mods):self.shortcut('stats')
                    elif self.bindings.key('fps',e.key,mods):self.shortcut('fps')
                    elif self.bindings.key('sound',e.key,mods):self.toggle_sound()
                    elif self.state in (*MENU_PAGES,'win'):self.menu_key(e.key,getattr(e,'unicode',''),mods,getattr(e,'repeat',False))
                    elif self.bindings.key('fire',e.key,mods) and self.state=='play':self.pending_fire=True
                    elif self.bindings.key('pause',e.key,mods):
                        if self.state=='play':
                            self.menu.selected['pause']=0;self.enter_menu('pause')
                        elif self.state=='pause':self.resume_from_menu()
                        # Like the pad's main menu action: never quit from Game Over,
                        # which would also skip the high score entry.
                        elif self.state=='game_over':self.continue_or_restart()
                        self.acc=0
                    elif self.bindings.key('confirm',e.key,mods) and self.state=='game_over':
                        self.game_over_action('activate')
                    elif self.state=='game_over' and any(self.bindings.key(b,e.key,mods) for b in ('menu_left','menu_right','menu_up','menu_down')):
                        self.game_over_action('left' if self.bindings.key('menu_left',e.key,mods) or self.bindings.key('menu_up',e.key,mods) else 'right')
                    elif self.bindings.key('confirm',e.key,mods) and self.state=='win':
                        self.continue_or_restart()
                    elif self.bindings.key('restart',e.key,mods) and self.state in ('play','pause') and not (self.hero_death.active or self.resurrection.active):
                        self.restart_level();self.state='play'
                    elif self.bindings.key('drop',e.key,mods) and self.state=='play':
                        self.pending_jump=self.pending_drop=True
                    elif (self.bindings.key('jump',e.key,mods) or self.bindings.key('glide',e.key,mods) and not self.hero.grounded) and self.state=='play':
                        self.pending_jump=True
                        keys=pg.key.get_pressed()
                        self.pending_drop=self.bindings.held('down',keys) and 'combo' in self.bindings.data['keyboard']['drop']
                elif e.type==pg.KEYUP:
                    if self.menu.hold.source==('keyboard',e.key):self.menu.hold.cancel()
            polled=self.gamepads.poll()
            if self.state=='duo':
                if polled.disconnected:self.duo.paused=True
                self.pad=polled
                self.duo.frame(dt,pg.key.get_pressed(),self.gamepads.individual)
                count+=1
                if frames and count>=frames:running=False
                continue
            attract_activity=attract_activity or attract_pad(polled)
            if attract_woke:self.pad=polled
            else:self.handle_pad(polled)
            keys=pg.key.get_pressed()
            keyboard_actions=self.bindings.keyboard_actions(keys)
            self.keyboard_time_direction=int('fast_forward' in keyboard_actions)-int('rewind' in keyboard_actions)
            attract_activity=attract_activity or any(keys) or any(pg.mouse.get_pressed())
            self.attract.update(wall_dt,activity=attract_activity,simulation_dt=dt)
            if self.state=='controls':self.menu.controls.update(self,dt)
            if self.state=='travel' and self.attract.focused and self.world_journey.update(dt):
                self.finish_world_journey()
            self.update_menu_hold(dt,keys,pg.mouse.get_pressed()[0])
            axis=merge_axis(int('right' in keyboard_actions)-int('left' in keyboard_actions),self.pad.axis)
            held='glide' in keyboard_actions or ('glide' in self.pad.actions_held if self.pad.mapped else self.pad.jump_held)
            down='down' in keyboard_actions or self.pad.down_held
            if getattr(self,'menu_gameplay_blocked',False):
                if not (axis or held or down or any(keys) or self.pad.activity or self.pad.jump_held):
                    self.menu_gameplay_blocked=False
                axis=0;held=False;down=False
                self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
            if self.quit_requested:running=False
            mode=self.advance_simulation(dt,axis,held,down,any(keys))
            self.achievements.tick(dt,self)
            self.update_world_loading()
            self.update_cursor(time.perf_counter())
            self.draw(self.acc/STEP if self.state=='play' and mode>=0 else 1)
            count+=1
            if frames and count>=frames:running=False
        if screenshot:pg.image.save(self.capture(),str(screenshot))
        medal=getattr(self,'quit_medal',None)
        if medal is not None and not self.headless:
            deadline=time.perf_counter()+.85
            while time.perf_counter()<deadline and medal.get_sound() is self.sounds.get('veteran_medal'):
                pg.event.pump()
                pg.time.wait(10)
        self.close()

