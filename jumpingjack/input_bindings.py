"""Validated, device-independent action bindings. No campaign/save state here."""
import copy
import re
import pygame as pg

GROUPS=(
    ('Jeu',('left','right','jump','glide','down','drop','fire','pause')),
    ('Menus',('menu_up','menu_down','menu_left','menu_right','confirm','cancel')),
    ('Raccourcis',('restart','sound','fullscreen','capture','fps','stats')),
)
LABELS=dict(zip((a for _,actions in GROUPS for a in actions),(
    'Aller à gauche','Aller à droite','Sauter','Planer','S’accroupir','Descendre d’une plateforme','Rayon solaire','Pause',
    'Menu : haut','Menu : bas','Menu : gauche','Menu : droite','Valider / continuer','Retour / annuler',
    'Recommencer le niveau','Activer / couper le son','Plein écran / fenêtre','Capture d’écran','Afficher les FPS','Diagnostics',
)))
EN=dict(zip(LABELS.values(),(
    'Move left','Move right','Jump','Glide','Crouch','Drop through a platform','Solar ray','Pause',
    'Menu: up','Menu: down','Menu: left','Menu: right','Confirm / continue','Back / cancel',
    'Restart level','Sound on / off','Fullscreen / window','Screenshot','Show FPS','Diagnostics',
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
                allowed=token=='combo' and action=='drop'
                if device=='keyboard':
                    allowed=allowed or (type(token) is int and 0<token<2**31 and bool(pg.key.name(token)))
                else:
                    allowed=allowed or (isinstance(token,str) and bool(re.fullmatch(r'b:(?:[0-5]?\d|6[0-3])|a:[0-5]:[+-]|j:[0-5]?\d|ja:[0-9]:[+-]|h:[0-3]:[xy]:[+-]',token)))
                if allowed and token not in valid:valid.append(token)
            # A malformed list never silently removes an existing action.
            if not choices or len(valid)==len(choices):actions[action]=valid
    return result


class Bindings:
    def __init__(self,value=None):self.data=validated(value)
    def document(self):return copy.deepcopy(self.data)
    def key(self,action,key):return key in self.data['keyboard'][action]
    def held(self,action,keys):
        for token in self.data['keyboard'][action]:
            if token=='combo':
                if self.held('down',keys) and self.held('jump',keys):return True
            else:
                try:
                    if keys[token]:return True
                except (IndexError,KeyError):pass
        return False
    def pad(self,action,tokens):
        choices=self.data['pad'][action]
        return bool(set(choices)&tokens) or ('combo' in choices and self.pad('jump',tokens) and self.pad('down',tokens))
    def conflicts(self,device,action,token):
        group=next(i for i,(_,actions) in enumerate(GROUPS) if action in actions)
        result=[]
        for other,values in self.data[device].items():
            if other==action or token not in values or {action,other}=={'jump','glide'}:continue
            other_group=next(i for i,(_,actions) in enumerate(GROUPS) if other in actions)
            if other_group==group or group==2 or other_group==2:result.append(other)
        return result
    def label(self,device,action,language='fr'):
        from jumpingjack.localization import translate
        def name(token):
            if token=='combo':return 'Bas + Saut' if language=='fr' else translate('Bas + saut',language)
            if device=='keyboard':
                labels={pg.K_LEFT:'←',pg.K_RIGHT:'→',pg.K_UP:'↑',pg.K_DOWN:'↓',pg.K_SPACE:'Espace' if language=='fr' else 'Space',pg.K_ESCAPE:'Échap' if language=='fr' else 'Escape',pg.K_RETURN:'Entrée' if language=='fr' else 'Enter',pg.K_KP_ENTER:'Entrée pavé' if language=='fr' else 'Keypad Enter'}
                canonical={pg.K_SPACE:'Espace',pg.K_ESCAPE:'Échap',pg.K_RETURN:'Entrée',pg.K_KP_ENTER:'Entrée pavé'}
                return translate(canonical[token],language) if token in canonical else labels.get(token,pg.key.name(token).upper())
            bits=token.split(':')
            if bits[0]=='b':text=PAD_NAMES.get(int(bits[1]),'Bouton '+bits[1])
            elif bits[0]=='a':text=AXIS_NAMES.get((bits[1],bits[2]),token)
            else:text=token
            if language!='fr':
                for source,label in (('Croix','Croix'),('Stick G','Stick gauche'),('Stick D','Stick droit'),('Bouton','Bouton'),('Pavé tactile','Pavé tactile')):
                    text=text.replace(source,translate(label,language))
            return text
        return ' / '.join(name(token) for token in self.data[device][action]) or '—'

    def hint(self,text,language):
        from jumpingjack.localization import translate
        def tr(value):return translate(value,language)
        def pair(action):
            return self.label('keyboard',action,language).split(' / ')[0]+' / '+self.label('pad',action,language).split(' / ')[0]
        if text.startswith('↑ ↓ / Stick  Choisir'):
            back=text.rsplit('  ',1)[-1]
            return pair('menu_up')+' · '+pair('menu_down')+'  '+tr('Choisir')+'     '+pair('confirm')+'  '+tr('Valider')+'     '+pair('cancel')+'  '+tr(back)
        if text.startswith('Entrée, Start ou A pour '):
            suffix=text.removeprefix('Entrée, Start ou A pour ')
            label={'continuer':'Continuer','le cycle suivant':'Cycle suivant','une nouvelle partie':'Nouvelle partie'}.get(suffix,suffix)
            return pair('confirm')+' · '+tr(label)
        if text.startswith('Stick / ← →  Bouger'):
            return tr('Gauche')+' '+pair('left')+' · '+tr('Droite')+' '+pair('right')+' · '+tr('Saut')+' '+pair('jump')+' · '+tr('Tir')+' '+pair('fire')
        if text in ('← → / Stick : rubriques · Échap / B : retour','← → / Stick: sections · Escape / B: back'):
            return pair('menu_left')+' · '+pair('menu_right')+' : '+tr('Rubriques')+' · '+pair('cancel')+' : '+tr('Retour')
        return text
