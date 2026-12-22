"""Validated, device-independent action bindings. No campaign/save state here."""
import copy
import re
import pygame as pg
from jumpingjack.pad_prompts import face_label,pad_style

GROUPS=(
    ('Jeu',('left','right','jump','glide','down','drop','fire','pause')),
    ('Menus',('menu_up','menu_down','menu_left','menu_right','confirm','cancel','section_previous','section_next')),
    ('Raccourcis',('restart','sound','fullscreen','capture','fps','stats','configuration','main_menu')),
    ('RetroBat',('hotkey','rewind','fast_forward','quick_save','quick_load','slot_previous','slot_next','quit')),
)
LABELS=dict(zip((a for _,actions in GROUPS for a in actions),(
    'Aller à gauche','Aller à droite','Sauter','Planer','S’accroupir','Descendre d’une plateforme','Rayon solaire','Pause',
    'Menu : haut','Menu : bas','Menu : gauche','Menu : droite','Valider / continuer','Retour / annuler','Rubrique précédente','Rubrique suivante',
    'Recommencer le niveau','Activer / couper le son','Plein écran / fenêtre','Capture d’écran','Afficher les FPS','Diagnostics','Configuration','Menu principal / pause',
    'HOTKEY','Rewind','Avance rapide (maintenir)','Sauvegarde rapide','Chargement rapide','Case précédente','Case suivante','Quitter (maintenir)',
)))
EN=dict(zip(LABELS.values(),(
    'Move left','Move right','Jump','Glide','Crouch','Drop through a platform','Solar ray','Pause',
    'Menu: up','Menu: down','Menu: left','Menu: right','Confirm / continue','Back / cancel','Previous section','Next section',
    'Restart level','Sound on / off','Fullscreen / window','Screenshot','Show FPS','Diagnostics','Configuration','Main menu / pause',
    'HOTKEY','Rewind','Fast forward (hold)','Quick save','Quick load','Previous slot','Next slot','Quit (hold)',
)))
KEYS={
    'left':[pg.K_LEFT,pg.K_q,pg.K_a],'right':[pg.K_RIGHT,pg.K_d],
    'jump':[pg.K_SPACE,pg.K_UP,pg.K_z,pg.K_w],'glide':[pg.K_SPACE,pg.K_UP,pg.K_z,pg.K_w],
    'down':[pg.K_DOWN,pg.K_s],'drop':['combo'],'fire':[pg.K_f],'pause':[pg.K_ESCAPE],
    'menu_up':[pg.K_UP,pg.K_w,pg.K_z],'menu_down':[pg.K_DOWN,pg.K_s],
    'menu_left':[pg.K_LEFT,pg.K_q,pg.K_a],'menu_right':[pg.K_RIGHT,pg.K_d],
    'confirm':[pg.K_RETURN,pg.K_SPACE,pg.K_KP_ENTER],'cancel':[pg.K_ESCAPE],
    'restart':[pg.K_r],'sound':[pg.K_m],'fullscreen':[pg.K_F11],'capture':[pg.K_F12],
    'fps':[],'stats':[pg.K_F3],
}
PADS={
    'left':['a:0:-','b:13'],'right':['a:0:+','b:14'],
    'jump':['b:0','b:11'],'glide':['b:0','b:11'],'down':['a:1:+','b:12'],
    'drop':['combo'],'fire':['b:1','a:5:+'],'pause':['b:6'],
    'menu_up':['a:1:-','b:11'],'menu_down':['a:1:+','b:12'],
    'menu_left':['a:0:-','b:13'],'menu_right':['a:0:+','b:14'],
    'confirm':['b:0','b:6'],'cancel':['b:1','b:4'],
    'restart':['b:4'],'sound':['b:10'],'fullscreen':[],'capture':[],'fps':[],'stats':[],
}
for _action in ('section_previous','section_next','configuration','main_menu','hotkey','rewind','fast_forward','quick_save','quick_load','slot_previous','slot_next','quit'):
    KEYS[_action]=[];PADS[_action]=[]
PADS.update(hotkey=['b:5'],rewind=['hk+b:13'],fast_forward=['hk+b:14'])

MODIFIERS=((pg.KMOD_CTRL,(pg.K_LCTRL,pg.K_RCTRL),'Ctrl'),(pg.KMOD_SHIFT,(pg.K_LSHIFT,pg.K_RSHIFT),'Shift'),
           (pg.KMOD_ALT,(pg.K_LALT,pg.K_RALT),'Alt'),(pg.KMOD_GUI,(pg.K_LGUI,pg.K_RGUI),'Meta'))
MODIFIER_KEYS=frozenset(key for _,keys,_ in MODIFIERS for key in keys)
KEY_MODS={key:flag for mask,keys,_ in MODIFIERS for key,flag in zip(keys,(mask&-mask,mask^(mask&-mask)))}
PAD_TOKEN=re.compile(r'b:(?:[0-5]?\d|6[0-3])|a:[0-5]:[+-]|j:[0-5]?\d|ja:[0-9]:[+-]|h:[0-3]:[xy]:[+-]')


def modifier_bits(mods):return sum(1<<i for i,(mask,_,_) in enumerate(MODIFIERS) if mods&mask)


def key_token(key,mods=0):
    bits=modifier_bits(mods)
    return f'k:{bits}:{key}' if bits and key not in MODIFIER_KEYS else key


def valid_key(key):return type(key) is int and 0<key<2**31 and bool(pg.key.name(key))


def valid_token(device,action,token):
    if token=='combo':return action=='drop'
    if device=='pad':
        return isinstance(token,str) and bool(PAD_TOKEN.fullmatch(token[3:] if token.startswith('hk+') and action!='hotkey' else token))
    if action=='hotkey':return valid_key(token)
    if valid_key(token):return True
    if not isinstance(token,str):return False
    if token.startswith('hk+') and action!='hotkey':return token[3:].isdigit() and valid_key(int(token[3:]))
    match=re.fullmatch(r'k:([1-9]|1[0-5]):(\d+)',token)
    return bool(match and valid_key(int(match[2])))


def retrobat():
    """Explicit opt-in preset. Loading existing controls never selects it."""
    data=defaults();keys=data['keyboard'];pads=data['pad']
    keys.update(menu_up=[pg.K_UP],menu_down=[pg.K_DOWN],menu_left=[pg.K_LEFT],menu_right=[pg.K_RIGHT],
        confirm=[pg.K_x],cancel=[pg.K_ESCAPE,pg.K_z,pg.K_w],pause=[pg.K_ESCAPE,pg.K_F1,pg.K_p],
        main_menu=[pg.K_RETURN,pg.K_KP_ENTER],configuration=[key_token(pg.K_F12,pg.KMOD_CTRL)],
        section_previous=[pg.K_PAGEUP],section_next=[pg.K_PAGEDOWN],hotkey=[pg.K_RCTRL],
        rewind=[pg.K_BACKSPACE],fast_forward=[pg.K_l],quick_save=[pg.K_F2],quick_load=[pg.K_F4],
        slot_previous=[pg.K_F6],slot_next=[pg.K_F7],capture=[pg.K_F8,pg.K_F12],sound=[pg.K_o])
    pads.update(confirm=['b:0'],cancel=['b:1'],pause=['hk+b:0'],main_menu=['b:6'],
        configuration=['b:4','hk+b:1'],restart=[],sound=[],fullscreen=['hk+b:7'],capture=['hk+b:8'],
        section_previous=['b:9'],section_next=['b:10'],quick_save=['hk+b:2'],quick_load=['hk+b:3'],
        slot_previous=['hk+b:12'],slot_next=['hk+b:11'],quit=['hk+b:6'])
    return data
PAD_NAMES={0:'A',1:'B',2:'X',3:'Y',4:'View',5:'Guide',6:'Start',7:'LS',8:'RS',9:'LB',10:'RB',
           11:'Croix ↑',12:'Croix ↓',13:'Croix ←',14:'Croix →',15:'Share',16:'Palette 1',17:'Palette 2',18:'Palette 3',19:'Palette 4',20:'Pavé tactile'}
AXIS_NAMES={('0','-'):'Stick G ←',('0','+'):'Stick G →',('1','-'):'Stick G ↑',('1','+'):'Stick G ↓',
            ('2','-'):'Stick D ←',('2','+'):'Stick D →',('3','-'):'Stick D ↑',('3','+'):'Stick D ↓',('4','+'):'LT',('5','+'):'RT'}


def defaults():return {'keyboard':copy.deepcopy(KEYS),'pad':copy.deepcopy(PADS)}


def validated(value):
    result=defaults()
    if not isinstance(value,dict):return result
    for device,actions in result.items():
        source=value.get(device)
        if not isinstance(source,dict):continue
        for action in actions:
            choices=source.get(action)
            if not isinstance(choices,list) or len(choices)>8:continue
            valid=[]
            for token in choices:
                allowed=valid_token(device,action,token)
                if allowed and token not in valid:valid.append(token)
            # A malformed list never silently removes an existing action.
            if not choices or len(valid)==len(choices):actions[action]=valid
    return result


class Bindings:
    def __init__(self,value=None):
        self.data=validated(value)
        self.style=pad_style('')

    def button(self,index,icons=False):
        if index<4:return face_label(self.style,index,icons)
        faces,start,_=self.style
        if faces=='×○□△':
            names=('Select' if start=='Start' else 'Share','PS',start,'L3','R3','L1','R1')
        elif start=='+':
            names=('−','Home','+','L3','R3','L','R')
        else:names=()
        if 4<=index<4+len(names):return names[index-4]
        return PAD_NAMES.get(index,'Bouton '+str(index))

    def document(self):return copy.deepcopy(self.data)
    def key(self,action,key,mods=0):
        choices=self.data['keyboard'][action];token=key_token(key,mods)
        try:keys=pg.key.get_pressed()
        except pg.error:keys={}
        hotkey=any(isinstance(k,int) and (bool(mods&KEY_MODS.get(k,0)) or self.down(keys,k)) for k in self.data['keyboard']['hotkey'])
        chord=f'hk+{key}'
        if hotkey and any(chord in values for values in self.data['keyboard'].values()):return chord in choices
        if isinstance(token,str) and any(token in values for values in self.data['keyboard'].values()):return token in choices
        return key in choices
    @staticmethod
    def down(keys,key):
        try:return bool(keys[key])
        except (IndexError,KeyError):return False
    def keyboard_actions(self,keys):
        mods=sum(mask for mask,values,_ in MODIFIERS if any(self.down(keys,k) for k in values))
        hotkey=any(self.down(keys,k) for k in self.data['keyboard']['hotkey'] if isinstance(k,int))
        actions=set();consumed=set()
        for action,tokens in self.data['keyboard'].items():
            for token in tokens:
                if isinstance(token,str) and token.startswith('hk+') and hotkey and self.down(keys,int(token[3:])):
                    actions.add(action);consumed.add(int(token[3:]))
                elif isinstance(token,str) and token.startswith('k:'):
                    _,bits,base=token.split(':')
                    if modifier_bits(mods)==int(bits) and self.down(keys,int(base)):
                        actions.add(action);consumed.add(int(base))
        for action,tokens in self.data['keyboard'].items():
            if any(isinstance(k,int) and k not in consumed and self.down(keys,k) for k in tokens):actions.add(action)
        if 'combo' in self.data['keyboard']['drop'] and {'down','jump'}<=actions:actions.add('drop')
        return frozenset(actions)
    def held(self,action,keys):
        return action in self.keyboard_actions(keys)
    def pad(self,action,tokens):
        choices=self.data['pad'][action]
        return bool(set(choices)&tokens) or ('combo' in choices and self.pad('jump',tokens) and self.pad('down',tokens))
    def pad_actions(self,raw,menu,blocked=frozenset()):
        hotkey=bool(set(self.data['pad']['hotkey'])&raw);chords=set();consumed=set(blocked)
        if hotkey:
            for action,tokens in self.data['pad'].items():
                for token in tokens:
                    if isinstance(token,str) and token.startswith('hk+') and token[3:] in raw:
                        chords.add(action);consumed.add(token[3:])
            if chords:consumed.update(self.data['pad']['hotkey'])
        actions={a for a in self.data['pad'] if self.pad(a,(menu if a.startswith('menu_') else raw)-consumed)}
        return actions|chords,consumed
    def conflicts(self,device,action,token):
        group=next(i for i,(_,actions) in enumerate(GROUPS) if action in actions)
        result=[]
        for other,values in self.data[device].items():
            if other==action or token not in values or {action,other}=={'jump','glide'}:continue
            other_group=next(i for i,(_,actions) in enumerate(GROUPS) if other in actions)
            if other_group==group or group>=2 or other_group>=2:result.append(other)
        return result
    def label(self,device,action,language='fr',first=False,*,icons=False):
        from jumpingjack.localization import translate
        def name(token):
            if token=='combo':
                return ' + '.join(self.label(device,a,language,first=True,icons=icons) for a in ('down','jump'))
            if isinstance(token,str) and token.startswith('hk+'):
                modifiers=self.data[device]['hotkey'][:1] if first else self.data[device]['hotkey']
                modifier=' / '.join(name(v) for v in modifiers) or 'HOTKEY'
                if len(modifiers)>1:modifier='('+modifier+')'
                return modifier+' + '+name(int(token[3:]) if device=='keyboard' else token[3:])
            if isinstance(token,str) and token.startswith('k:'):
                _,bits,base=token.split(':')
                return ' + '.join([label for i,(_,_,label) in enumerate(MODIFIERS) if int(bits)&(1<<i)]+[name(int(base))])
            if device=='keyboard':
                if token in (pg.K_LCTRL,pg.K_RCTRL):return 'Ctrl '+translate('Gauche' if token==pg.K_LCTRL else 'Droite',language)
                labels={pg.K_LEFT:'←',pg.K_RIGHT:'→',pg.K_UP:'↑',pg.K_DOWN:'↓',pg.K_SPACE:'Espace' if language=='fr' else 'Space',pg.K_ESCAPE:'Échap' if language=='fr' else 'Escape',pg.K_RETURN:'Entrée' if language=='fr' else 'Enter',pg.K_KP_ENTER:'Entrée pavé' if language=='fr' else 'Keypad Enter'}
                canonical={pg.K_SPACE:'Espace',pg.K_ESCAPE:'Échap',pg.K_RETURN:'Entrée',pg.K_KP_ENTER:'Entrée pavé'}
                return translate(canonical[token],language) if token in canonical else labels.get(token,pg.key.name(token).upper())
            bits=token.split(':')
            if bits[0]=='b':text=self.button(int(bits[1]),icons)
            elif token in ('a:4:+','a:5:+'):
                triggers=('L2','R2') if self.style[0]=='×○□△' else ('ZL','ZR') if self.style[1]=='+' else ('LT','RT')
                text=triggers[int(bits[1])-4]
            elif bits[0]=='a':text=AXIS_NAMES.get((bits[1],bits[2]),token)
            else:text=token
            if language!='fr':
                for source,label in (('Croix','Croix'),('Stick G','Stick gauche'),('Stick D','Stick droit'),('Bouton','Bouton'),('Pavé tactile','Pavé tactile')):
                    text=text.replace(source,translate(label,language))
            return text
        values=self.data[device][action][:1] if first else self.data[device][action]
        return ' / '.join(name(token) for token in values) or '—'

    def pair(self,action,language,device=None,*,icons=True):
        devices=(device,) if device in ('keyboard','pad') else ('keyboard','pad')
        return ' / '.join(self.label(d,action,language,first=True,icons=icons) for d in devices)

    def hint(self,text,language,device=None,*,icons=False):
        """Footer hints; with a device ('keyboard' or 'pad') only its own controls are named."""
        from jumpingjack.localization import translate
        def tr(value):return translate(value,language)
        def pair(action):return self.pair(action,language,device,icons=icons)
        if text.startswith('← → / Stick  Choisir'):
            return (pair('menu_left')+' · '+pair('menu_right')+'  '+tr('Choisir')+
                    '     '+pair('confirm')+'  '+tr('Valider')+'     '+pair('cancel')+'  '+tr('Retour'))
        if text.startswith('↑ ↓ / Stick  Choisir'):
            back=text.rsplit('  ',1)[-1]
            up,down=pair('menu_up'),pair('menu_down')
            # Arrow keys, D-pad and stick all read as plain arrows; rebound letters stay named.
            choose='↑ ↓' if up.endswith('↑') and down.endswith('↓') else up+' · '+down
            back_label=tr(back)+(' ('+tr('Maintenir').lower()+')' if back=='Quitter' else '')
            return choose+'  '+tr('Choisir')+'     '+pair('confirm')+'  '+tr('Valider')+'     '+pair('cancel')+'  '+back_label
        if text.startswith('Entrée, Start ou A pour '):
            suffix=text.removeprefix('Entrée, Start ou A pour ')
            label={'continuer':'Continuer','le cycle suivant':'Cycle suivant','une nouvelle partie':'Nouvelle partie'}.get(suffix,suffix)
            return pair('confirm')+' · '+tr(label)
        if text.startswith('Stick / ← →  Bouger'):
            return tr('Gauche')+' '+pair('left')+' · '+tr('Droite')+' '+pair('right')+' · '+tr('Saut')+' '+pair('jump')+' · '+tr('Tir')+' '+pair('fire')
        if text in ('← → / Stick : rubriques · Échap / B : retour','← → / Stick: sections · Escape / B: back'):
            return pair('menu_left')+' · '+pair('menu_right')+' : '+tr('Rubriques')+' · '+pair('cancel')+' : '+tr('Retour')
        return text
