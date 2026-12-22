"""Keyboard/controller rebinding with capture, conflicts and a safe reset."""
import pygame as pg
from jumpingjack.pad_prompts import CONTROLLER_TYPES,CONTROLLER_LABELS,pad_style,render_prompt
from jumpingjack.localization import translate
from jumpingjack.gpu_render import SCALE,draw
from jumpingjack.input_bindings import Bindings,GROUPS,LABELS,EN,retrobat,key_token,MODIFIER_KEYS

GOLD=(237,194,105);WHITE=(246,236,210);MUTED=(174,191,191)
TYPE_BOX=pg.Rect(804,86,364,48)
TYPE_LABELS={
    'fr':'Type de manette','en':'Controller type','de':'Controllertyp','es':'Tipo de mando',
    'it':'Tipo di controller','pt':'Tipo de controle','nl':'Controllertype','pl':'Typ kontrolera',
    'cs':'Typ ovladače','ro':'Tip de controler','hu':'Kontroller típusa','tr':'Kontrolcü türü',
    'sv':'Kontrolltyp','da':'Controllertype','nb':'Kontrollertype','fi':'Ohjaimen tyyppi',
    'is':'Gerð stýripinna','ru':'Тип геймпада','bg':'Тип на контролера','sr':'Тип контролера',
}


class ControlsMenu:
    def __init__(self):
        self.tab=0;self.selected=len(GROUPS);self.cell=(0,0);self.mode=None;self.message=''
        self.panels=[];self.dialog=None;self.dialog_choice=0
        self.add=False;self.elapsed=0.;self.wait_key=None;self.armed=False
        self.previous_pad=frozenset();self.direction=(0,0);self.repeat=0.
        self.modifier_candidate=None

    def change_tab(self,offset):
        self.tab=(self.tab+offset)%len(GROUPS);self.cell=(0,0);self.selected=len(GROUPS)

    @property
    def actions(self):return GROUPS[self.tab][1]

    def rectangles(self):
        return [pg.Rect(108+i*266,154,254,40) for i in range(len(GROUPS))]+[
            pg.Rect(420+c*380,242+r*42,364,36) for r in range(len(self.actions)) for c in range(2)]+[
            pg.Rect(108,618,210,42),pg.Rect(330,618,180,42),pg.Rect(522,618,290,42),pg.Rect(824,618,210,42),pg.Rect(1046,618,122,42),TYPE_BOX]

    def select(self,index):
        self.selected=index
        if len(GROUPS)<=index<len(GROUPS)+len(self.actions)*2:self.cell=divmod(index-len(GROUPS),2)

    def render_text(self,game,target,text,x,y,size=17,color=WHITE,width=None,center=False,translated=False):
        if not translated:
            aliases={value:key for key,value in EN.items()}
            aliases.update({'CONTROLS':'COMMANDES','KEYBOARD':'CLAVIER','CONTROLLER':'MANETTE','Back':'Retour','Cancel':'Annuler'})
            text=translate(aliases.get(text,text),game.settings.language)
        image=render_prompt(game.font(size),text,color)
        if width and image.get_width()>width*SCALE:
            image=pg.transform.smoothscale(image,(round(width*SCALE),image.get_height()))
        rect=image.get_rect(**{'midtop' if center else 'topleft':(round(x*SCALE),round(y*SCALE))})
        target.blit(image,rect)

    def prepare(self,game):
        self.style=game.bindings.style
        old=self.panels+([self.dialog] if self.dialog is not None else [])
        for image in old:game.native_canvas.textures.pop(id(image),None)
        self.panels=[];fr=game.settings.language=='fr'
        for tab,(_,actions) in enumerate(GROUPS):
            image=pg.Surface((1920,1080),pg.SRCALPHA).convert_alpha()
            self.render_text(game,image,'COMMANDES' if fr else 'CONTROLS',108,88,36)
            titles=('Jeu','Menus','Raccourcis','RetroBat') if fr else ('Gameplay','Menus','Shortcuts','RetroBat')
            for i,title in enumerate(titles):
                pg.draw.rect(image,(15,34,42),pg.Rect(round((108+i*266)*SCALE),231,381,60))
                self.render_text(game,image,title,120+i*266,164,18,GOLD if i==tab else WHITE)
            self.render_text(game,image,'ACTION' if fr else 'ACTION',110,213,12,GOLD)
            self.render_text(game,image,'CLAVIER' if fr else 'KEYBOARD',432,213,12,GOLD)
            family='PlayStation' if self.style[0]=='×○□△' else 'Nintendo' if self.style[1]=='+' else 'Xbox'
            self.render_text(game,image,translate('MANETTE',game.settings.language)+'  ·  '+family,812,213,12,GOLD)
            for r,action in enumerate(actions):
                y=242+r*42
                self.render_text(game,image,LABELS[action] if fr else EN[LABELS[action]],110,y+8,17,width=296)
                for c,device in enumerate(('keyboard','pad')):
                    pg.draw.rect(image,(15,34,42),pg.Rect(round((420+c*380)*SCALE),round(y*SCALE),546,54))
                    self.render_text(game,image,game.bindings.label(device,action,game.settings.language,icons=True),432+c*380,y+8,16,width=338,translated=True)
            buttons=('Ajouter une commande','Effacer cette case','Rétablir les commandes par défaut','Profil RetroBat','Retour') if fr else ('Add a binding','Clear this cell','Restore default controls','RetroBat preset','Back')
            for rect,title in zip(self.rectangles()[-6:-1],buttons):
                pg.draw.rect(image,(15,34,42),pg.Rect(round(rect.x*SCALE),927,round(rect.w*SCALE),63))
                self.render_text(game,image,title,rect.x+10,629,14,GOLD,width=rect.w-20)
            def pair(action):return game.bindings.pair(action,game.settings.language)
            helptext=translate('Valider : {confirm} · Retour : {cancel} · Tab : onglet.',game.settings.language).format(confirm=pair('confirm'),cancel=pair('cancel'))
            self.render_text(game,image,self.message or helptext,110,679,12,MUTED,width=1058)
            self.render_text(game,image,'Pour une combinaison : maintenez HOTKEY puis pressez le second bouton.',110,701,11,MUTED,width=1058)
            self.panels.append(image)
        self.dialog=None
        if self.mode:
            dialog=pg.Surface((1440,390),pg.SRCALPHA).convert_alpha();dialog.fill((8,22,30,253))
            if self.mode=='capture':
                device='clavier' if self.cell[1]==0 else 'manette'
                title=('Appuyez sur une commande '+device) if fr else ('Press a keyboard key' if self.cell[1]==0 else 'Press a controller button or tilt an axis')
                lines=(title,'Relâchez d’abord les commandes déjà maintenues.' if fr else 'Release any held controls first.',
                       'Boutons, croix, sticks et gâchettes acceptés. Annulation après 10 secondes.' if fr else 'Buttons, D-pad, sticks and triggers are accepted. Cancels after 10 seconds.')
                if self.cell[1]==0:
                    lines=(title,lines[1],('Échap annule. Le bouton « Attribuer Échap » permet de choisir cette touche.' if fr else 'Escape cancels. Use the Bind Escape button to assign that key.'))
                buttons=('Attribuer Échap','Annuler') if fr else ('Bind Escape','Cancel')
                if self.cell[1]==1:buttons=('Annuler',) if fr else ('Cancel',)
            elif self.mode in ('reset','retrobat'):
                title=('Appliquer le profil RetroBat ?' if fr else 'Apply RetroBat preset?') if self.mode=='retrobat' else ('Rétablir les commandes par défaut ?' if fr else 'Restore default controls?')
                lines=(title,
                       'Clavier et manette uniquement. Les autres réglages seront conservés.' if fr else 'Keyboard and controller only. Other settings will be preserved.')
                buttons=('Rétablir','Annuler') if fr else ('Restore','Cancel')
                if self.mode=='retrobat':buttons=('Appliquer','Annuler') if fr else ('Apply','Cancel')
            else:
                names=', '.join(LABELS[a] if fr else EN[LABELS[a]] for a in self.peers)
                lines=('Commande déjà utilisée' if fr else 'Binding already in use',names,
                       'Transférer cette commande ou annuler.' if self.add and fr else 'Transfer this binding or cancel.' if self.add else
                       'Échanger les affectations ou annuler.' if fr else 'Swap bindings or cancel.')
                buttons=(('Transférer' if self.add else 'Échanger'),'Annuler') if fr else (('Transfer' if self.add else 'Swap'),'Cancel')
            for i,line in enumerate(lines):self.render_text(game,dialog,line,24,22+i*40,22 if i==0 else 17,GOLD if i==0 else WHITE,width=910)
            for i,label in enumerate(buttons):
                # Same boxes as dialog_rects(), in dialog coordinates, with the label centred.
                pg.draw.rect(dialog,(24,46,54),pg.Rect(round((50+i*286)*SCALE),round(202*SCALE),round(250*SCALE),round(42*SCALE)))
                self.render_text(game,dialog,label,50+i*286+125,212,18,GOLD,width=230,center=True)
            self.dialog=dialog
        game.native_canvas.preload(self.panels+([self.dialog] if self.dialog is not None else []))

    def begin(self,game,add=False,key=None):
        self.mode='capture';self.add=add;self.elapsed=0.;self.wait_key=key;self.armed=False
        self.dialog_choice=0 if self.cell[1] else 1;self.prepare(game)
        self.modifier_candidate=None

    def save(self,game,message=''):
        game.bindings.style=pad_style(game.pad.name,game.settings.controller_type)
        game.settings.controls=game.bindings.document();game.gamepads.bindings=game.bindings
        game.save_settings();self.message=message
        if game.menu.save_failed:self.message='Échec de l’enregistrement des commandes.' if game.settings.language=='fr' else 'Could not save controls.'
        self.mode=None;self.wait_key=None
        game.menu.help.language=None;game.menu.prepare(game);game.menu_sound('confirm')

    def cycle_controller(self,game,delta):
        index=CONTROLLER_TYPES.index(game.settings.controller_type)
        game.settings.controller_type=CONTROLLER_TYPES[(index+delta)%len(CONTROLLER_TYPES)]
        game.bindings.style=pad_style(game.pad.name,game.settings.controller_type)
        game.save_settings()
        self.message=translate('Impossible d’enregistrer les réglages.',game.settings.language) if game.menu.save_failed else ''
        self.prepare(game)
        game.menu_sound('move')

    def accept(self,game,token):
        action=self.actions[self.cell[0]];device=('keyboard','pad')[self.cell[1]]
        self.token=token;self.peers=game.bindings.conflicts(device,action,token)
        if self.add and len(game.bindings.data[device][action])>=8:
            self.mode=None;self.message='Maximum : 8 commandes par case.' if game.settings.language=='fr' else 'Maximum: 8 bindings per cell.';self.prepare(game);return
        if self.peers:
            self.mode='conflict';self.dialog_choice=1;self.prepare(game)
        else:self.commit(game)

    def commit(self,game,swap=False):
        action=self.actions[self.cell[0]];device=('keyboard','pad')[self.cell[1]]
        old=game.bindings.data[device][action][:]
        if swap:
            for peer in self.peers:
                game.bindings.data[device][peer]=[v for v in game.bindings.data[device][peer] if v!=self.token] if self.add else old[:]
        values=old if self.add else []
        if self.token not in values:values.append(self.token)
        game.bindings.data[device][action]=values[:8]
        self.save(game)

    def action(self,game,action,key=None):
        if self.mode:
            if action=='back':self.mode=None;self.prepare(game)
            elif self.mode!='capture':
                count=2
                if action in ('left','right'):self.dialog_choice=(self.dialog_choice+(-1 if action=='left' else 1))%count
                elif action=='activate':
                    choice=self.dialog_choice
                    if self.mode in ('reset','retrobat') and choice==0:
                        game.bindings=Bindings(retrobat() if self.mode=='retrobat' else None);self.save(game)
                    elif self.mode=='conflict' and choice==0:self.commit(game,swap=True)
                    else:self.mode=None;self.prepare(game)
            return
        count=len(self.actions);first=len(GROUPS);last=first+count*2
        if action=='back':game.enter_menu('settings');return
        if self.selected==last+5:
            if action in ('left','right','activate'):self.cycle_controller(game,-1 if action=='left' else 1)
            elif action=='down':self.select(self.tab)
            elif action=='up':self.select(last)
            return
        if action in ('left','right','up','down'):
            delta=-1 if action in ('left','up') else 1
            if action in ('left','right'):
                if self.selected<first:self.tab=(self.tab+delta)%first;self.selected=self.tab
                elif self.selected<last:
                    r,c=self.cell;self.select(first+r*2+(1-c))
                else:self.selected=last+(self.selected-last+delta)%5
            elif self.selected<first:self.select(first if delta>0 else last+5)
            elif self.selected<last:
                r,c=self.cell;target=r+delta
                self.select(first+target*2+c if 0<=target<count else self.tab if target<0 else last)
            else:self.select(first+(count-1)*2+self.cell[1] if delta<0 else last+5)
            if self.selected<first:self.cell=(0,0)
            return
        if action!='activate':return
        if self.selected<first:
            self.tab=self.selected;self.cell=(0,0);self.selected=first
        elif self.selected<last:self.begin(game,key=key)
        elif self.selected==last:self.begin(game,add=True,key=key)
        elif self.selected==last+1:
            game.bindings.data[('keyboard','pad')[self.cell[1]]][self.actions[self.cell[0]]]=[];self.save(game)
        elif self.selected==last+2:self.mode='reset';self.dialog_choice=1;self.prepare(game)
        elif self.selected==last+3:self.mode='retrobat';self.dialog_choice=1;self.prepare(game)
        else:game.enter_menu('settings')

    def key(self,game,key,repeat=False,mods=0):
        if repeat:return
        if self.mode=='capture':
            if key==pg.K_ESCAPE:self.action(game,'back')
            elif self.cell[1]==0 and self.wait_key is None:
                action=self.actions[self.cell[0]]
                if key in MODIFIER_KEYS and action!='hotkey':self.modifier_candidate=key;return
                self.modifier_candidate=None
                token=key if action=='hotkey' else f'hk+{key}' if game.bindings.held('hotkey',pg.key.get_pressed()) else key_token(key,mods)
                self.accept(game,token)
            return
        if not self.mode and game.system_key(key,mods,repeat):return
        if key==pg.K_TAB and self.mode is None:
            self.change_tab(1);return
        action={pg.K_LEFT:'left',pg.K_RIGHT:'right',pg.K_UP:'up',pg.K_DOWN:'down',pg.K_RETURN:'activate',pg.K_SPACE:'activate',pg.K_ESCAPE:'back'}.get(key)
        for binding,command in (('menu_left','left'),('menu_right','right'),('menu_up','up'),('menu_down','down'),('confirm','activate'),('cancel','back')):
            if game.bindings.key(binding,key,mods):action=command;break
        if action:self.action(game,action,key=key if action=='activate' else None)

    def event(self,game,event):
        if event.type==pg.WINDOWFOCUSLOST and self.mode:self.action(game,'back');return False
        if event.type==pg.KEYUP:
            if event.key==self.wait_key:self.wait_key=None
            if self.mode=='capture' and self.cell[1]==0 and event.key==self.modifier_candidate:
                self.modifier_candidate=None;self.accept(game,event.key)
            return True
        if event.type==pg.KEYDOWN:self.key(game,event.key,getattr(event,'repeat',False),getattr(event,'mod',0));return True
        if event.type==pg.MOUSEBUTTONDOWN and event.button==1:
            point=game.menu_pointer(event.pos)
            if self.mode:
                for i,rect in enumerate(self.dialog_rects()):
                    if rect.collidepoint(point):
                        if self.mode=='capture':
                            if i==0 and self.cell[1]==0:self.accept(game,pg.K_ESCAPE)
                            else:self.action(game,'back')
                        else:self.dialog_choice=i;self.action(game,'activate')
                        break
            else:
                for i,rect in enumerate(self.rectangles()):
                    if rect.collidepoint(point):
                        self.select(i)
                        self.action(game,'left' if rect==TYPE_BOX and point[0]<rect.centerx else 'activate')
                        break
            return True
        if event.type==pg.MOUSEWHEEL:
            if self.mode is None:self.change_tab(-event.y)
            return True
        if event.type==pg.MOUSEMOTION:
            if self.mode is None:
                point=game.menu_pointer(event.pos)
                for i,rect in enumerate(self.rectangles()):
                    if rect.collidepoint(point):
                        if self.selected!=i:game.menu_sound('move')
                        self.select(i);break
            return True
        if event.type==pg.MOUSEBUTTONUP:return True
        return False

    def pad(self,game,pad):
        if pad.disconnected and self.mode=='capture' and self.cell[1]==1:
            self.action(game,'back');return
        raw=pad.capture_inputs
        if self.mode=='capture':
            if not raw:self.armed=True
            elif self.armed and self.cell[1]==1:
                modifiers=set(game.bindings.data['pad']['hotkey'])&raw
                choices=raw-modifiers if modifiers and self.actions[self.cell[0]]!='hotkey' else raw
                if choices:
                    token=sorted(choices,key=lambda t:(not t.startswith('b:'),t))[0]
                    self.accept(game,('hk+' if modifiers and self.actions[self.cell[0]]!='hotkey' else '')+token)
            self.previous_pad=raw;return
        pressed=raw-self.previous_pad;self.previous_pad=raw
        if pad.mapped:
            x=int('a:0:+' in raw or 'b:14' in raw)-int('a:0:-' in raw or 'b:13' in raw)
            y=int('a:1:+' in raw or 'b:12' in raw)-int('a:1:-' in raw or 'b:11' in raw)
            confirm='b:0' in pressed or pad.confirm_pressed;cancel='b:1' in pressed or pad.cancel_pressed
        else:
            x=pad.axis if pad.menu_horizontal is None else pad.menu_horizontal;y=pad.menu_axis
            confirm=pad.confirm_pressed or pad.start_pressed;cancel=pad.cancel_pressed or pad.back_pressed
        if cancel:self.action(game,'back')
        elif confirm:self.action(game,'activate')
        else:
            direction=(x,y)
            if direction!=(0,0) and (direction!=self.direction or game.time>=self.repeat):
                self.action(game,('down' if y>0 else 'up') if y else ('right' if x>0 else 'left'))
                self.repeat=game.time+(.4 if direction!=self.direction else .18)
            self.direction=direction

    def update(self,game,dt):
        if self.mode=='capture':
            self.elapsed+=dt
            if self.elapsed>=10:self.action(game,'back')

    def dialog_rects(self):
        return [pg.Rect(210+i*286,432,250,42) for i in range(1 if self.mode=='capture' and self.cell[1] else 2)]

    def draw(self,game):
        if self.style!=game.bindings.style:self.prepare(game)
        game.canvas.blit_native(self.panels[self.tab],(0,0))
        rects=self.rectangles();selected=min(self.selected,len(rects)-1)
        label=TYPE_LABELS.get(game.settings.language,TYPE_LABELS['en'])
        game.text(label,(680,TYPE_BOX.centery),18,WHITE,center=True,translated=True,max_width=220)
        draw.rect(game.canvas,(15,34,42),TYPE_BOX)
        draw.rect(game.canvas,(81,108,113),TYPE_BOX,1)
        mode=CONTROLLER_LABELS[CONTROLLER_TYPES.index(game.settings.controller_type)]
        game.text(translate(mode,game.settings.language),TYPE_BOX.center,19,GOLD,center=True,translated=True,max_width=272)
        for x,arrow in ((TYPE_BOX.left+25,'←'),(TYPE_BOX.right-25,'→')):
            game.text(arrow,(x,TYPE_BOX.centery),20,GOLD,center=True,translated=True)
        draw.rect(game.canvas,GOLD,rects[selected],2)
        if self.mode:
            game.canvas.blit_native(self.dialog,(160,230))
            draw.rect(game.canvas,GOLD,self.dialog_rects()[self.dialog_choice],2)
            if self.mode=='capture':draw.rect(game.canvas,GOLD,(184,470,round(850*max(0,1-self.elapsed/10)),3))
