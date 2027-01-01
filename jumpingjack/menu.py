"""Start, pause and settings menus, with one navigation model."""
from jumpingjack import difficulty
from jumpingjack.image_loading import load_image
from jumpingjack.campaign import PLAYABLE_LEVELS
from jumpingjack.cheat_codes import LEVELS as CHEAT_LEVELS
import pygame as pg
from datetime import datetime
from jumpingjack.gpu_render import draw
from jumpingjack.localization import LANGUAGES,CODES,fill,translate
from jumpingjack.language_flags import LanguageFlags
from jumpingjack.bezel_catalog import MODES as BEZEL_MODES,LABELS as BEZEL_LABELS
from jumpingjack.menu_confirmation import HoldConfirmation
from jumpingjack.high_scores import LIMIT
from jumpingjack import name_keyboard
from jumpingjack.score_layout import cached_image,draw_text as score_text,row_rect,columns
from jumpingjack import about
from jumpingjack import game_help
from jumpingjack.controls_menu import ControlsMenu
from jumpingjack.menu_footer import draw_footer,confirm_label
from jumpingjack.menu_atmosphere import TitleAtmosphere
from jumpingjack.rendering import RESOLUTIONS
from jumpingjack.savegame import AUTO_SAVE,SLOT_COUNT

GOLD=(237,194,105)
WHITE=(246,236,210)
MUTED=(174,191,191)
DISABLED=(104,118,118)
TITLE_WORLDS=(
    (None,'LES SABLES D’HORUS'),
    ('greece.png','LES HAUTEURS D’HÉLIOS'),
    ('bavaria.png','LES CIMES DU ROI'),
    ('new-york.png','LES HAUTS DE MANHATTAN'),
    ('hollywood.png','HOLLYWOOD · L’ENVERS DU RÊVE'),
)


def resume_world(data):
    """Only a main boss victory moves the save into the next world."""
    from jumpingjack.boss_encounters import LEVELS
    level=data['level']
    world=(level-1)//4
    if data.get('between_levels') and any(key in data and level==end for key,end in LEVELS.items()):
        return (world+1)%len(TITLE_WORLDS)
    return world


PAGES=('title','settings','controls','pause','save','load','overwrite','load_confirm','languages','bezels','highscores','initials','character','players','handoff','matchover','about','help','skip_score','achievements')
# Every entry is (action id, label): code acts on the id, so adding or moving an
# entry never shifts what another one does. Ids repeat only for lists of the same
# kind (save slots, languages, bezels, help tabs), where the position is the value.
ITEMS={
    'players':(('one_player','Un joueur'),('two_players','Deux joueurs à tour de rôle'),('duo','Deux joueurs simultanés'),('back','Retour')),
    'character':(('jack','Capitaine Jack'),('jenny','Capitaine Jenny')),
    'handoff':(('start_turn','Commencer mon tour'),),
    'matchover':(('main_menu','Menu principal'),),
    'title':(('play','Nouvelle partie'),('settings','Configuration'),('load','Charger une partie'),('highscores','High Score'),
             ('help','Aide'),('about','À propos'),('quit','Quitter')),
    'help':(*(('tab',tab) for tab in game_help.TABS),('back','Retour')),
    'about':tuple(zip(about.ACTIONS,about.LABELS)),
    'pause':(('resume','Reprendre'),('settings','Configuration'),('load','Charger une partie'),('new_game','Nouvelle partie'),
             ('main_menu','Menu principal'),('help','Aide'),('quit','Quitter'),('achievements','Hauts faits')),
    'win':(('continue','Continuer'),('save','Sauvegarder')),
    'game_over':(('new_game','Nouvelle partie'),('load','Charger une partie'),('main_menu','Menu principal')),
    'settings':(('display','Affichage'),('resolution','Résolution'),('vsync','Synchro verticale'),('sound','Effets sonores'),('rumble','Vibrations manette'),
                ('fps','Compteur FPS'),('controls','Commandes'),('language','Langue'),('music','Musique des menus'),
                ('bezel','Cadre d’écran'),('back','Retour')),
    'bezels':(*(('bezel',label) for label in BEZEL_LABELS),('back','Retour')),
    'controls':(('back','Retour'),),
    'save':(*(('slot',f'Emplacement {i+1}') for i in range(5)),('back','Retour')),
    'load':(*(('slot',f'Emplacement {i+1}') for i in range(SLOT_COUNT)),('slot','Sauvegarde automatique'),('back','Retour')),
    'overwrite':(('confirm','Écraser cette sauvegarde'),('cancel','Annuler')),
    'load_confirm':(('confirm','Charger cette sauvegarde'),('cancel','Annuler')),
    'languages':(*(('language',name) for code,name in LANGUAGES),('back','Retour')),
    'highscores':(('back','Retour'),),
    'initials':(('submit','Enregistrer'),('skip','Ignorer')),
    'skip_score':(('skip','Ignorer ce score'),('cancel','Retour')),
}
LABELS={page:tuple(label for _action,label in items) for page,items in ITEMS.items()}
ACTIONS={page:tuple(action for action,_label in items) for page,items in ITEMS.items()}
# The manual row IDs stay aligned with the five quick-slot shortcuts.
LOAD_ORDER=(SLOT_COUNT,*range(SLOT_COUNT),ACTIONS['load'].index('back'))


def visual_index(page,index):
    return LOAD_ORDER.index(index) if page=='load' else index


def row(page,action):
    """Position of an action on a page (its first one for repeated ids)."""
    return ACTIONS[page].index(action)


SETTINGS_HELP={
    'display':'Jouer en plein écran ou dans une fenêtre. F11 bascule à tout moment.',
    'resolution':'Taille de la fenêtre. En plein écran, l’image s’adapte à l’écran.',
    'vsync':'Cale les images sur l’écran pour éviter les déchirures. Coupée, la cadence peut monter.',
    'sound':'Volume des bruitages. ← → règle le volume, Entrée coupe ou rétablit le son.',
    'rumble':'Fait vibrer la manette aux chocs, aux morts et aux explosions.',
    'fps':'Affiche en jeu le nombre d’images par seconde.',
    'controls':'Change les touches du clavier et les boutons de la manette.',
    'language':'Langue des textes du jeu. ← → change directement, Entrée ouvre la liste.',
    'music':'Volume de la musique des menus. ← → règle le volume, Entrée la coupe ou la rétablit.',
    'bezel':'Décor des bandes autour de l’image quand l’écran n’est pas au format 16:9.',
    'back':'Revenir au menu précédent.',
}


def wrap_text(game,text,size,width):
    """Translate, then split into lines no wider than width (design pixels)."""
    from jumpingjack.localization import translate
    from jumpingjack.gpu_render import SCALE
    font=game.font(size);lines=[];line=''
    language=game.settings.language
    translated=translate(text,language)
    if 'Entrée' in text:
        confirm=game.bindings.pair('confirm',language,game.hint_device())
        translated=translated.replace(translate('Entrée',language),confirm)
    for word in translated.split():
        candidate=f'{line} {word}'.strip()
        if line and font.size(candidate)[0]>width*SCALE:lines.append(line);line=word
        else:line=candidate
    return lines+([line] if line else [])




def title_portraits(assets):
    sheet=load_image(str(assets/'hero-atlas-v2.png')).convert_alpha()
    y=round(sheet.get_height()*.465)
    cell=sheet.subsurface((0,y,sheet.get_width()//4,sheet.get_height()-y))
    image=cell.subsurface(cell.get_bounding_rect(min_alpha=32))
    jenny=load_image(str(assets/'jenny-menu-v1.png')).convert_alpha()
    def portrait(pic,h):
        return pg.transform.smoothscale(pic,(round(pic.get_width()*h/pic.get_height()),h))
    heroes={'jack':portrait(image,620),'jenny':portrait(jenny,601)}
    portraits={'jack':portrait(image,434),'jenny':portrait(jenny,421)}
    return heroes,portraits


class StartMenu:
    def __init__(self,assets):
        self.author_portrait=about.load_portrait(assets)
        self.flags=LanguageFlags()
        self.selected={page:0 for page in PAGES}
        self.actions=ACTIONS.copy()
        self.labels=LABELS.copy()
        self.selected['win']=0
        self.selected['game_over']=0
        self.results_boss=False
        self.results_cycle=False
        self.origin='title';self.direction=(0,0);self.next_repeat=0.
        self.help_origin='title';self.help_tab=0;self.help_tabs=game_help.TABS;self.help=game_help.HelpBook()
        self.controls=ControlsMenu()
        self.wait_for_release=False
        self.hold=HoldConfirmation()
        self.volume_drag=None
        self.duo_difficulty='normal'
        self.friendly_fire=True
        self.save_failed=False
        self.slots=[];self.slot_index=0;self.message=''
        self.title_folder=assets/'ui/title-worlds'
        self.title_world=0
        self.title_image=None
        self.atmosphere=None
        self.score_rows=[]
        self.score_texts={}
        self.code='';self.code_time=0.
        self.code_level=2
        self.code_used=''
        self.shade=pg.Surface((1920,1080),pg.SRCALPHA)
        for x in range(1920):
            alpha=round(235-140*min(1,x/1600))
            pg.draw.line(self.shade,(7,23,31,alpha),(x,0),(x,1080))
        from jumpingjack.menu_wind import WindPortrait
        heroes,portraits=title_portraits(assets)
        from jumpingjack.achievement_view import AchievementView
        self.achievements=AchievementView(assets,heroes)
        self.heroes={name:WindPortrait(assets,name,pic,portraits[name]) for name,pic in heroes.items()}

    @property
    def images(self):
        wind=[image for hero in self.heroes.values() for image in (hero.still,hero.small,hero.atlas)]
        return [self.shade,*wind,self.flags.atlas,self.author_portrait]

    def enter(self,page,wait_for_release=False):
        if page=='players':self.friendly_fire=self.duo_difficulty!='novice'
        self.hold.cancel()
        self.wait_for_release=wait_for_release
        self.volume_drag=None
        self.direction=(0,0);self.next_repeat=0.
        self.code=''
        self.message=''

    def refresh_slots(self,game):
        self.slots=game.saves.list()+[game.saves.read(AUTO_SAVE)]
        if game.state=='title':self.prepare_title_world(game)
        ready=self.slots[SLOT_COUNT].status=='ready'
        if ready!=('continue' in self.actions['title']):
            self.actions['title']=('continue',*ACTIONS['title']) if ready else ACTIONS['title']
            self.labels['title']=('Continuer',*LABELS['title']) if ready else LABELS['title']
            self.selected['title']=0
        language=game.settings.language
        self.slot_rows=[self.slot_text(index,language) for index in range(len(self.slots))]
        for header,detail,date in self.slot_rows:
            for color in (GOLD,WHITE):game.cache_text(header,17,color,translated=True)
            game.cache_text(detail,12,MUTED,translated=True)
            if date:game.cache_text(date,13,GOLD)
        line=self.last_save_line(language)
        if line:game.cache_text(line,12,GOLD,translated=True)
        for color in (GOLD,WHITE):game.cache_text('Retour',20,color)

    def has_saves(self):return any(slot.status=='ready' for slot in self.slots)

    def latest_slot(self):
        ready=((datetime.fromisoformat(slot.timestamp),i) for i,slot in enumerate(self.slots) if slot.status=='ready')
        return max(ready,default=(None,None))[1]

    def prepare_title_world(self,game):
        index=self.latest_slot()
        world=resume_world(self.slots[index].data) if index is not None else 0
        if world==self.title_world and self.atmosphere is not None:return
        if self.atmosphere is not None:game.native_canvas.evict(self.atmosphere.images)
        if self.title_image is not None:game.native_canvas.evict([self.title_image])
        self.title_image=None
        self.title_world=world
        filename,label=TITLE_WORLDS[world]
        if filename:
            image=load_image(self.title_folder/filename).convert()
            if filename=='hollywood.png':
                # Anchor the overlook at the bottom and clear the menu's right edge.
                frame=image.get_rect()
                crop=frame.scale_by(.91)
                crop.bottomleft=frame.bottomleft
                image=image.subsurface(crop)
            self.title_image=pg.transform.smoothscale(image,self.shade.get_size())
            game.native_canvas.preload([self.title_image])
        source=self.title_image if filename else game.background_layers[0].image
        self.atmosphere=TitleAtmosphere(source,world)
        game.native_canvas.preload(self.atmosphere.images)
        game.cache_text(label,14,GOLD)

    def last_save_line(self,language='fr'):
        """Title-screen reminder of the most recent save, or nothing when there is none."""
        index=self.latest_slot()
        if index is None:return ''
        return fill('Dernière sauvegarde : {save}',language,save=self.slot_rows[index][0])

    def select_duo_difficulty(self,mode):
        if self.duo_difficulty!=mode:
            self.duo_difficulty=mode
            self.friendly_fire=mode!='novice'

    friendly_fire_box=pg.Rect(610,586,524,46)

    @staticmethod
    def friendly_fire_label(enabled,language):
        name='Tirs alliés' if language=='fr' else 'Friendly fire'
        return name+'    '+translate('Activés' if enabled else 'Coupés',language)+'     [F / RT]'

    @staticmethod
    def duo_difficulty_hint(mode,language):
        return '←  →   '+difficulty.description(mode,language).rsplit(' · ',1)[0]

    @staticmethod
    def duo_boxes():
        return [pg.Rect(610+i*178,482,168,54) for i in range(3)]

    @staticmethod
    def difficulty_boxes():
        return [pg.Rect(258+258*i,599,248,36) for i in range(3)]

    def slot_text(self,index,language='fr'):
        """Translated header, detail and date of one save slot."""
        slot=self.slots[index]
        automatic=index==SLOT_COUNT
        if automatic:title=translate('Sauvegarde automatique',language)
        if slot.status!='ready':
            detail={'empty':'Case vide','corrupt':'Fichier illisible ou endommagé','incompatible':'Version de sauvegarde incompatible'}[slot.status]
            return (title if automatic else fill('Emplacement {slot}',language,slot=index+1)),translate(detail,language),''
        data=slot.data;level=data['level']
        mode=difficulty.label(data.get('difficulty','normal'),language)
        date=datetime.fromisoformat(slot.timestamp).astimezone().strftime('%d/%m/%Y  %H:%M:%S')
        if 'duo' in data:
            other=data['duo']['jenny']
            slot_name=title if automatic else str(index+1)
            header=f"{slot_name}   ·   DUO   ·   Jack  N°{level:02}    /    Jenny  N°{other['level']:02}   ·   {mode}"
            detail='     /     '.join(f"{p['player']}    {p['score']} pts    × {p['lives']}    ·    Cycle {p['cycle']}" for p in (data,other))
            return header,detail,date
        if automatic:
            from jumpingjack.boss_encounters import encounter_keys
            cycle=data.get('cycle',1)
            stage=f'{translate("Niveau",language)} {level:02}'
            if data.get('between_levels'):
                hades=data.get('secret_hades',{})
                sewer=data.get('sewers',{}).get('stage',0)
                if hades.get('active'):
                    if hades['stage']<4:stage=f'H{hades["stage"]+1}'
                elif 0<sewer<4:
                    from jumpingjack.sewer_levels import title as sewer_title
                    stage=sewer_title(sewer+1,language)
                elif level%4==0 and not encounter_keys(data):stage+=' · Boss'
                else:
                    if level==20:cycle+=1
                    stage=f'{translate("Niveau",language)} {level%20+1:02}'
            header=f'{title} · {stage} · {mode}'
            if 'hotseat' in data:header+=f' · 2P / P{data["hotseat"]["active"]+1}'
            if data.get('player'):header+=' · '+data['player']
            detail=f'{data.get("character","jack").title()} · Cycle {cycle} · {translate("Vies",language)} {data["lives"]} · Score {data["score"]}'
            return header,detail,date
        # Get the actual collectible count from level geometry, without loading art.
        from jumpingjack.main import level as geometry
        total=len(geometry(level)[1])
        from jumpingjack.greece_levels import LEVELS
        duration=int(data['elapsed']);length=LEVELS[level].LENGTH if level in LEVELS else 9600 if level==1 else 14400
        if level==4:
            from jumpingjack.tower_level import progress as ascent_progress
            progress=ascent_progress(data['hero']['y'])
        else:progress=max(0,min(100,round(data['hero']['x']/length*100)))
        header=fill('Emplacement {slot} · Niveau {level} · {lives} vies',language,slot=index+1,level=f'{level:02}',lives=data['lives'])
        if data.get('secret_hades',{}).get('active',False):
            from jumpingjack.hades_levels import LEVELS as HADES_LEVELS
            from jumpingjack.main import Platform
            stage=data['secret_hades']['stage'];config=HADES_LEVELS[stage]
            total=len(config.build(Platform)[1])
            progress=100 if data['secret_hades']['completed'] else config.progress(data['hero']['y']) if stage==4 else max(0,min(100,round(data['hero']['x']/config.LENGTH*100)))
            header=fill('Emplacement {slot} · {stage} · {lives} vies',language,slot=index+1,stage=f'H{stage}',lives=data['lives'])
        if data.get('between_levels',False) and not data.get('secret_hades',{}).get('active',False):
            from jumpingjack.boss_encounters import encounter_keys
            pending_boss=level%4==0 and not encounter_keys(data)
            next_level=level if pending_boss else 1 if level==20 else level+1
            header=fill('Emplacement {slot} · Niveau {level} · {lives} vies',language,slot=index+1,level=f'{next_level:02}',lives=data['lives'])
        if 'hotseat' in data:header+=f' · 2P / P{data["hotseat"]["active"]+1}'
        header+=' · '+mode
        if data.get('player'):header+=f' · {data["player"]}'
        detail_template='Parcours {progress} % · Éclats {shards} · Médaillons {medallions} · Énergie {energy} % · Temps {time}'
        medallions=f'{data["medallions"]["count"]}/3';energy=round(data['energy']['value'])
        detail=fill(detail_template,language,progress=progress,shards=f'{len(data["taken"])}/{total}',medallions=medallions,
                    energy=energy,time=f'{duration//60:02}:{duration%60:02}')
        if data.get('between_levels',False) and not data.get('secret_hades',{}).get('active',False):
            total=3 if pending_boss else len(geometry(next_level)[1])
            detail=fill(detail_template,language,progress=0,shards=f'0/{total}',medallions=medallions,energy=energy,time='00:00')
        return header,detail,date

    def feed_code(self,text,now):
        if now-self.code_time>8:self.code=''
        self.code_time=now
        for character in text.upper():
            self.code=(self.code+character)[-4:]
            codes=CHEAT_LEVELS
            while self.code and not any(code.startswith(self.code) for code in codes):self.code=self.code[1:]
            if self.code in codes:
                self.code_used=self.code
                self.code_level=CHEAT_LEVELS[self.code]
                self.code='';return True
        return False

    def achievement_link(self,pos):
        i=self.selected['load']
        if i>=len(self.slots) or self.slots[i].status!='ready':return False
        rect=self.rectangles('load')[i]
        return pg.Rect(rect.right-170,rect.centery,170,rect.height//2).collidepoint(pos)

    def rectangles(self,page):
        if page=='achievements':
            return [pg.Rect(round(r.x/1.5),round(r.y/1.5),round(r.w/1.5),round(r.h/1.5))
                    for r in self.achievements.rectangles()]
        if page=='win':
            if self.results_cycle:
                from jumpingjack.cycle_finale import buttons
                return buttons()
            from jumpingjack.results_art import buttons
            return buttons(self.results_boss)
        if page=='game_over':return [pg.Rect(230+i*280,492,260,48) for i in range(3)]
        if page=='help':return list(game_help.RECTANGLES)
        if page=='about':return list(about.RECTANGLES)
        if page in ('handoff','matchover'):return [pg.Rect(108,570,460,54)]
        if page=='languages':
            return [pg.Rect(108+i%2*540,258+i//2*33,520,30) for i in range(len(LANGUAGES))]+[pg.Rect(108,608,280,42)]
        if page=='save':return [pg.Rect(108,268+i*59,1060,52) for i in range(6)]
        if page=='load':
            return [pg.Rect(108,302+i*54,1060,50) for i in range(SLOT_COUNT)]+[
                pg.Rect(108,239,1060,54),pg.Rect(108,578,1060,50)]
        if page=='controls':return self.controls.rectangles()
        if page=='highscores':return [pg.Rect(108,622,280,42)]
        if page=='initials':return [name_keyboard.BOXES[43],name_keyboard.BOXES[42]]
        if page=='character':return [pg.Rect(220+432*i,179,408,410) for i in range(2)]
        if page=='settings':return [pg.Rect(108,254+i*36,760,34) for i in range(len(LABELS[page]))]
        if page=='bezels':return [pg.Rect(108,268+i*42,760,38) for i in range(len(LABELS[page]))]
        if page=='pause':return [pg.Rect(108,300+i*46,460,42) for i in range(7)]+[pg.Rect(735,300,432,42)]
        if page=='title':
            step=41 if 'continue' in self.actions[page] else 46
            return [pg.Rect(108,300+i*step,460,step-4) for i in range(len(self.labels[page]))]
        start=322 if page=='pause' else 336 if page=='title' else 350
        step=60 if page in ('pause','title') else 66
        return [pg.Rect(108,start+i*step,460,54) for i in range(len(LABELS[page]))]

    def move(self,page,direction):
        self.hold.cancel()
        if page=='load':
            position=visual_index(page,self.selected[page])
            self.selected[page]=LOAD_ORDER[(position+direction)%len(LOAD_ORDER)]
            return
        if page=='achievements':
            self.selected[page]=self.achievements.move(self.selected[page],0,direction)
            return
        if page=='languages':
            index=self.selected[page]
            if index==len(CODES):self.selected[page]=len(CODES)-2 if direction<0 else 0
            else:
                target=index+direction*2
                self.selected[page]=target if 0<=target<len(CODES) else len(CODES)
            return
        self.selected[page]=(self.selected[page]+direction)%len(self.labels[page])
        if page=='help' and self.selected[page]<len(self.help_tabs):self.help_tab=self.selected[page]

    def pointer(self,page,position):
        if page=='controls':
            for index,rect in enumerate(self.controls.rectangles()):
                if rect.collidepoint(position):
                    self.controls.select(index);self.selected[page]=index;return True
            return False
        if self.hold.source==('mouse',0) and not self.rectangles(page)[self.selected[page]].collidepoint(position):self.hold.cancel()
        for index,rect in enumerate(self.rectangles(page)):
            if rect.collidepoint(position):
                if index!=self.selected[page]:self.hold.cancel()
                self.selected[page]=index;return True
        return False

    def needs_hold(self,page,index=None):
        index=self.selected[page] if index is None else index
        return page in ('title','pause') and self.actions[page][index] in ('quit','new_game','main_menu')

    def prepare_scores(self,game):
        self.score_texts.clear()
        self.score_rows=[dict(row) for row in game.high_scores.entries]
        for color in (GOLD,WHITE):
            for row in self.score_rows:
                cached_image(game,row['initials'],18,color,literal=True)
                cached_image(game,f'{row["score"]:,}'.replace(',',' '),18,color,True)
            for rank in range(1,LIMIT+1):cached_image(game,f'{rank:02}',18,color,True)
            for level in PLAYABLE_LEVELS:cached_image(game,f'{level:02}',18,color,True)
            cached_image(game,'—',18,color)

    def volume_gauge(self,index):
        rect=self.rectangles('settings')[index]
        return pg.Rect(rect.x+580,rect.y+16,96,5)

    def click_volume(self,game,position):
        if game.state!='settings':return False
        for kind in ('sound','music'):
            index=row('settings',kind);gauge=self.volume_gauge(index)
            if gauge.inflate(2,30).collidepoint(position):
                self.selected['settings']=index
                self.volume_drag=index
                game.set_volume(kind,round((position[0]-gauge.left)/gauge.width*100))
                return True
        return False

    def drag_volume(self,game,position):
        if self.volume_drag is None or game.state!='settings':return False
        index=self.volume_drag;gauge=self.volume_gauge(index)
        self.selected['settings']=index
        kind=ACTIONS['settings'][index];before=getattr(game.settings,kind+'_volume')
        game.set_volume(kind,
                        round((position[0]-gauge.left)/gauge.width*100),persist=False)
        if before!=getattr(game.settings,kind+'_volume'):game.menu_sound('move')
        return True

    def end_volume_drag(self,game):
        if self.volume_drag is not None:
            self.volume_drag=None
            game.save_settings()

    def pad_move(self,page,vertical,horizontal,now):
        direction=(vertical,0) if vertical else (0,horizontal)
        if self.wait_for_release:
            if direction==(0,0):self.wait_for_release=False;self.direction=(0,0)
            return False
        if direction==(0,0):self.direction=direction;return False
        changed=direction!=self.direction
        if not changed and now<self.next_repeat:return False
        self.direction=direction;self.next_repeat=now+(.50 if changed else .22)
        if page=='character':return changed
        if vertical:
            before=self.selected[page];self.move(page,vertical)
            if not changed and (visual_index(page,self.selected[page])-visual_index(page,before))*vertical<0:
                self.selected[page]=before
        return not vertical and bool(horizontal) and changed

    def values(self,game):
        """Shown value of each settings row, in ACTIONS['settings'] order ('' for none)."""
        values=dict(display='Plein écran' if game.fullscreen else 'Fenêtre',
                    resolution='{} × {}'.format(*(game.output_size() if game.fullscreen else game.window_resolution())),
                    vsync='Activée' if game.settings.vsync else 'Coupée',
                    sound=f'{game.settings.sound_volume if game.sound_on else 0} %',
                    rumble='Activées' if game.gamepads.rumble_enabled else 'Coupées',
                    fps=('Masqué','Normal','Complet')[game.show_fps],language=dict(LANGUAGES)[game.settings.language],
                    music=f'{game.settings.music_volume if game.settings.music else 0} %',
                    bezel=BEZEL_LABELS[BEZEL_MODES.index(game.settings.bezel)])
        return tuple(values.get(action,'') for action in ACTIONS['settings'])

    def prepare(self,game):
        self.achievements.prepare(game)
        game.cache_text('Hauts faits  →',13,GOLD)
        game.prepare_results()
        self.help.prepare(game)
        self.controls.prepare(game)
        for player in (1,2):game.cache_text(f'JOUEUR {player}',23,GOLD,True,outlined=True)
        game.cache_text('Jack   Q / D   S   Z   E      •      Jenny   ← / →   ↓   ↑   Ctrl',20,GOLD)
        for enabled in (True,False):
            game.cache_text(self.friendly_fire_label(enabled,game.settings.language),18,GOLD if enabled else WHITE,translated=True)
        game.cache_text('Déplacement, bas, saut, tir   •   Une manette pour Jenny ou deux dans l’ordre Jack, Jenny.',17,MUTED)
        for mode in difficulty.MODES:
            game.cache_text(self.duo_difficulty_hint(mode,game.settings.language),16,WHITE,translated=True)
            for color in (WHITE,GOLD):
                game.cache_text(difficulty.label(mode,game.settings.language),19,color,translated=True)
            game.cache_text(difficulty.description(mode,game.settings.language),18,GOLD if mode=='novice' else WHITE,translated=True)
            for color in (WHITE,GOLD):game.cache_text(difficulty.label(mode,game.settings.language),18,color,translated=True)
        for label in LABELS['character']:
            for color in (WHITE,GOLD):game.cache_text(label,25,color,True)
        for page in ('players','handoff','matchover','about'):
            for label in LABELS[page]:
                for color in (WHITE,GOLD):game.cache_text(label,20,color)
        for label in ('Maintenir','Maintenir le clic'):game.cache_text(label,16,GOLD)
        for text in SETTINGS_HELP.values():
            for line in wrap_text(game,text,15,250):game.cache_text(line,15,WHITE,translated=True)
        for text,size,color in (('Aucune sauvegarde pour l’instant.',12,GOLD),('Sauvegarde à la fin de chaque niveau.',12,MUTED),
                                ('Sauvegarde à la fin de chaque niveau.',13,MUTED)):game.cache_text(text,size,color)
        self.prepare_scores(game)
        # Preload both choices, all rows and both highlight colors before play.
        # Save rows draw their own slot summaries, not these labels.
        labels=[label for page,rows in ITEMS.items() for action,label in rows if action!='slot']
        game.cache_text('CHARGER LA SAUVEGARDE ?',34,WHITE,True)
        for slot in range(1,6):
            game.cache_text(fill('Reprendre la case {slot} et remplacer la partie en cours.',game.settings.language,slot=slot),18,MUTED,translated=True)
            game.cache_text(fill('L’emplacement {slot} contient déjà une partie.',game.settings.language,slot=slot),18,MUTED,translated=True)
        for label in labels:
            for color in (WHITE,GOLD):game.cache_text(label,22,color)
        for value in ('Plein écran','Fenêtre','Activés','Coupés','Activées','Coupées','Activée','Coupée','Normal','Complet','Masqué'):
            game.cache_text(value,17,GOLD)
        for value in range(101):game.cache_text(f'{value} %',17,GOLD)
        for size in (*RESOLUTIONS,game.desktop_size,game.output_size()):game.cache_text('{} × {}'.format(*size),17,GOLD)
        for label in BEZEL_LABELS:game.cache_text(label,17,GOLD)
        for _code,name in LANGUAGES:
            for color in (GOLD,WHITE):game.cache_text(name,19,color)
        self.refresh_slots(game)
        # Footers name the device in use: warm both versions.
        device=getattr(game,'input_device',None)
        for game.input_device in ('keyboard','pad'):
            for page in PAGES:self.draw(game,page)
            # The initials page in its new-game form, for one and two players.
            mode,players=game.initials_mode,game.new_players
            game.initials_mode='player'
            for game.new_players in (1,2):self.draw(game,'initials')
            game.initials_mode,game.new_players=mode,players
        game.input_device=device
        selected=self.selected['about']
        for index in range(3):
            self.selected['about']=index;self.draw(game,'about')
        self.selected['about']=selected
        for index in range(len(self.help_tabs)+1):self.help.draw(game,min(index,len(self.help_tabs)-1),index)
        game.cache_text('Impossible d’enregistrer les réglages.',12,GOLD)
        game.cache_text('MANETTE CONNECTÉE',12,GOLD)
        game.cache_text('Manette déconnectée. Rebranchez-la ou reprenez au clavier.',17,MUTED)

    def draw(self,game,page=None):
        page=page or game.state
        if page=='achievements':
            self.achievements.draw(game)
            return
        game.canvas.blit_native(self.shade,(0,0))
        if page=='controls':
            self.controls.draw(game)
            return
        if page=='help':
            self.help.draw(game,self.help_tab,self.selected['help'])
            return
        if page=='about':
            about.render(game,self.author_portrait,self.selected['about'])
            return
        if page=='character':
            now=pg.time.get_ticks()
            game.text('Choix du personnage',(640,106),38,WHITE,True,True,max_width=840)
            game.text(game.initials.text,(640,150),19,GOLD,center=True,translated=True,max_width=800)
            for index,rect in enumerate(self.rectangles(page)):
                active=index==self.selected[page]
                color=GOLD if active else MUTED
                draw.rect(game.canvas,(30,56,66) if active else (13,32,41),rect)
                draw.rect(game.canvas,color,rect,2 if active else 1)
                self.heroes[ACTIONS[page][index]].draw(game.canvas,now,(rect.centerx,504),small=True)
                draw.line(game.canvas,color,(rect.x+38,525),(rect.right-38,525),1)
                game.text(LABELS[page][index],(rect.centerx,555),25,GOLD if active else WHITE,True,True,max_width=360)
            # Menu preparation also draws this page after all players confirmed.
            selected=game.new_difficulties[len(game.new_names)] if len(game.new_names)<game.new_players else 'normal'
            game.text('↑ ↓',(231,617),18,GOLD,center=True,translated=True)
            for mode,box in zip(difficulty.MODES,self.difficulty_boxes()):
                active=mode==selected
                draw.rect(game.canvas,(30,56,66) if active else (13,32,41),box)
                draw.rect(game.canvas,GOLD if active else MUTED,box,2 if active else 1)
                label=difficulty.label(mode,game.settings.language)
                game.text(label,box.center,18,GOLD if active else WHITE,center=True,translated=True)
            draw.rect(game.canvas,(13,32,41),(220,642,840,34))
            game.text(difficulty.description(selected,game.settings.language),(640,659),18,
                      GOLD if selected=='novice' else WHITE,center=True,max_width=812,translated=True)
            game.text('← → / Stick  Choisir     Entrée / A  Valider     Échap / B  Retour',
                      (640,694),16,WHITE,center=True,max_width=840,outlined=True)
            return
        if page in ('players','handoff','matchover'):
            session=game.hotseat
            title=('NOMBRE DE JOUEURS' if page=='players' else 'FIN DE LA PARTIE' if page=='matchover' else
                   f'JOUEUR {session.active+1 if session else 1}')
            game.text(title,(108,156),42,WHITE,True,max_width=1060)
            if page=='players' and self.selected[page]==2:
                for mode,box in zip(difficulty.MODES,self.duo_boxes()):
                    picked=mode==self.duo_difficulty
                    draw.rect(game.canvas,(34,52,58) if picked else (15,34,42),box)
                    if picked:draw.rect(game.canvas,GOLD,box,1)
                    game.text(difficulty.label(mode,game.settings.language),box.center,19,GOLD if picked else WHITE,center=True,translated=True)
                game.text(self.duo_difficulty_hint(self.duo_difficulty,game.settings.language),
                          (610,550),16,WHITE,max_width=530,translated=True)
                box=self.friendly_fire_box
                draw.rect(game.canvas,(15,34,42),box)
                draw.rect(game.canvas,GOLD if self.friendly_fire else MUTED,box,1)
                game.text(self.friendly_fire_label(self.friendly_fire,game.settings.language),box.center,
                          18,GOLD if self.friendly_fire else WHITE,center=True,max_width=500,translated=True)
                game.text('Jack   Q / D   S   Z   E      •      Jenny   ← / →   ↓   ↑   Ctrl',(110,238),20,GOLD,max_width=1060)
                game.text('Déplacement, bas, saut, tir   •   Une manette pour Jenny ou deux dans l’ordre Jack, Jenny.',(110,280),17,MUTED,max_width=1060)
            elif page=='players':
                game.text('Une vie perdue : on change de joueur.',(110,238),20,GOLD,max_width=1060)
                game.text('Clavier et toutes les manettes : contrôles libres ou partagés.',(110,280),17,MUTED,max_width=1060)
            elif page=='handoff':
                game.text('À vous de jouer !',(110,238),24,GOLD,max_width=1060)
                game.text('Passez le clavier ou la manette, puis confirmez.',(110,280),18,MUTED,max_width=1060)
                if getattr(game,'player',None):game.text(game.player,(110,360),34,WHITE,True,translated=True)
                game.text(f'SCORE  {game.score:,}'.replace(',',' '),(110,430),24,GOLD)
                game.text(f'Niveau {game.level_id:02}',(110,480),20,WHITE)
            else:
                names=session.names if session else [None,None]
                for index,result in enumerate(session.results if session else [dict(score=0,level=1)]*2):
                    game.text(f'JOUEUR {index+1}',(110+index*550,250),24,GOLD,True)
                    if names[index]:
                        from jumpingjack.gpu_render import SCALE
                        width=game.cache_text(f'JOUEUR {index+1}',24,GOLD,True).get_width()/SCALE
                        game.text(names[index],(110+index*550+width+22,246),30,WHITE,True,max_width=490-width,translated=True)
                    game.text(f'SCORE  {result["score"]:,}'.replace(',',' '),(110+index*550,300),24,WHITE)
                    game.text(f'Niveau {result["level"]:02}',(110+index*550,350),20,MUTED)
            for index,(label,rect) in enumerate(zip(LABELS[page],self.rectangles(page))):
                active=index==self.selected[page]
                draw.rect(game.canvas,(34,52,58) if active else (15,34,42),rect)
                if active:draw.rect(game.canvas,GOLD,rect,1)
                if page!='players' and game.hint_device()=='pad':
                    game.text(confirm_label(game,label),(rect.x+16,rect.y+14),20,GOLD,max_width=rect.w-32,translated=True)
                else:score_text(game,label,rect.inflate(-32,0),20,GOLD if active else WHITE)
            if page=='players':draw_footer(game,'Retour')
            return
        if page=='initials':
            name_keyboard.render(game)
            return
        if page=='highscores':
            game.text('High Score',(108,156),42,WHITE,True,max_width=1060)
            if game.hotseat is not None and game.score_origin in ('win','game_over'):
                game.text(f'JOUEUR {game.hotseat.active+1}',(1070,180),23,GOLD,True,True,max_width=260)
            header=columns(pg.Rect(108,224,1064,28))
            for label,rect,alignment in zip(('#','NOM','SCORE','NIVEAU'),header,('center','left','right','center')):
                score_text(game,label,rect,13,GOLD,alignment)
            if not self.score_rows:
                # Empty table: one centred line instead of fifteen rows of dashes.
                top,bottom=row_rect(0),row_rect(LIMIT-1)
                score_text(game,'Aucun score enregistré.',pg.Rect(top.x,top.y,top.w,bottom.bottom-top.y),22,MUTED,'center')
            for index in range(LIMIT if self.score_rows else 0):
                band=row_rect(index);cells=columns(band);row=self.score_rows[index] if index<len(self.score_rows) else None
                fresh=row is not None and row['run_id']==game.score_highlight
                color=GOLD if fresh else WHITE
                if fresh:draw.rect(game.canvas,(65,56,36),band)
                score_text(game,f'{index+1:02}',cells[0],18,color,'center',True)
                name=score_text(game,row['initials'] if row else '—',cells[1],18,color,'name')
                if row and row.get('difficulty')=='veteran':
                    from jumpingjack.gpu_render import SCALE
                    x,y=cells[1].left+round(name.w/SCALE)+18,band.centery
                    draw.polygon(game.canvas,(195,53,47),[(x-7,y-9),(x+7,y-9),(x+5,y-2),(x,y+2),(x-5,y-2)])
                    draw.rect(game.canvas,WHITE,(x-2,y-9,4,8))
                    draw.circle(game.canvas,GOLD,(x,y+3),6)
                    draw.circle(game.canvas,(145,82,24),(x,y+3),5,1)
                    draw.polygon(game.canvas,WHITE,[(x,y),(x+2,y+3),(x,y+6),(x-2,y+3)])
                score_text(game,f'{row["score"]:,}'.replace(',',' ') if row else '—',cells[2],18,color,'right',True)
                score_text(game,f'{row["level"]:02}' if row else '—',cells[3],18,color,'center',True)
            labels=LABELS[page]
            for index,(label,rect) in enumerate(zip(labels,self.rectangles(page))):
                active=index==self.selected[page]
                draw.rect(game.canvas,(34,52,58) if active else (15,34,42),rect)
                if active:draw.rect(game.canvas,GOLD,rect,1)
                if game.hint_device()=='pad':
                    game.text(confirm_label(game,label),(rect.x+16,rect.y+8),20,GOLD,max_width=rect.w-32,translated=True)
                else:score_text(game,label,rect.inflate(-32,0),20,GOLD if active else WHITE,'left')
            if self.message:game.text(self.message,(108,665),16,GOLD,max_width=1060)
            return
        # The pause HUD already shows the world name at this spot.
        if page!='pause':game.text(TITLE_WORLDS[self.title_world if self.origin=='title' else 0][1],(110,88),14,GOLD)
        if page=='title':
            game.text('JUMPING JACK',(104,152),62,WHITE,True)
            game.text('Un saut vers les dieux. Une cape contre le vent.',(110,248),17,MUTED)
            draw.line(game.canvas,GOLD,(110,299),(230,299),2)
            self.heroes[game.character].draw(game.canvas,pg.time.get_ticks())
            if self.message:game.text(self.message,(110,640),12,GOLD,max_width=1060)
            else:
                line=self.last_save_line(game.settings.language)
                if line:game.text(line,(110,640),12,GOLD,max_width=1060,translated=True)
        elif page=='pause':
            game.text('PAUSE',(104,155),58,WHITE,True)
            message='Manette déconnectée. Rebranchez-la ou reprenez au clavier.' if game.controller_lost else 'L’aventure vous attend.'
            game.text(message,(110,247),17,MUTED)
            game.text(self.message or 'Sauvegarde à la fin de chaque niveau.',(110,640),12,GOLD if self.message else MUTED,max_width=1060)
        elif page=='languages':
            game.text('LANGUE',(108,156),42,WHITE,True,max_width=1040)
            game.text('Le changement est immédiat et conservé.',(110,222),17,MUTED,max_width=1040)
            for index,rect in enumerate(self.rectangles(page)):
                selected=index==self.selected[page]
                draw.rect(game.canvas,(34,52,58) if selected else (15,34,42),rect)
                if selected:draw.rect(game.canvas,GOLD,rect,1)
                if index==len(LANGUAGES):
                    game.text('Retour',(rect.x+20,rect.y+8),20,GOLD if selected else WHITE)
                else:
                    code,name=LANGUAGES[index]
                    self.flags.draw(game.canvas,code,(rect.x+16,rect.y+5))
                    game.text(name,(rect.x+62,rect.y+4),19,GOLD if selected else WHITE,max_width=390)
                    if code==game.settings.language:
                        draw.line(game.canvas,GOLD,(rect.right-29,rect.y+17),(rect.right-24,rect.y+22),2)
                        draw.line(game.canvas,GOLD,(rect.right-24,rect.y+22),(rect.right-14,rect.y+10),2)
            if self.save_failed:game.text('Impossible d’enregistrer les réglages.',(110,648),12,GOLD,max_width=1060)
            draw_footer(game,'Retour')
            return
        elif page in ('save','load'):
            game.text('SAUVEGARDER' if page=='save' else 'CHARGER UNE PARTIE',(108,156),40,WHITE,True,max_width=1060)
            game.text('Choisissez un emplacement.' if page=='save' else 'Choisissez la partie à reprendre.',(110,222 if page=='save' else 207),17,MUTED)
            for index,rect in enumerate(self.rectangles(page)):
                selected=index==self.selected[page]
                automatic=page=='load' and index==SLOT_COUNT
                color=(29,72,72) if selected else (15,51,55)
                draw.rect(game.canvas,color if automatic else (34,52,58) if selected else (15,34,42),rect)
                if automatic:draw.rect(game.canvas,GOLD,(rect.x,rect.y,4,rect.height))
                if selected:draw.rect(game.canvas,GOLD,rect,1)
                if ACTIONS[page][index]=='back':
                    game.text('Retour',(rect.x+20,rect.y+12),20,GOLD if selected else WHITE)
                    continue
                header,detail,date=self.slot_rows[index]
                game.text(header,(rect.x+20,rect.y+4),17,GOLD if selected else WHITE,max_width=760,translated=True)
                ready=page=='load' and self.slots[index].status=='ready'
                game.text(detail,(rect.x+20,rect.y+29),12,MUTED,max_width=855 if ready else 1020,translated=True)
                if date:game.text(date,(rect.right-245,rect.y+7),13,GOLD,max_width=220)
                if ready:game.text('Hauts faits  →',(rect.right-164,rect.y+29),13,GOLD,max_width=157)
            if self.message:game.text(self.message,(110,638),13,GOLD)
            elif page=='load':game.text('Sauvegarde à la fin de chaque niveau.',(110,638),13,MUTED)
            draw_footer(game,'Retour')
            return
        elif page=='overwrite':
            game.text('REMPLACER LA SAUVEGARDE ?',(108,156),34,WHITE,True)
            game.text(fill('L’emplacement {slot} contient déjà une partie.',game.settings.language,slot=self.slot_index+1),(110,238),18,MUTED,translated=True)
            game.text('Cette action remplace uniquement cette case.',(110,274),16,MUTED)
        elif page=='skip_score':
            game.text('IGNORER CE SCORE ?',(108,156),34,WHITE,True,max_width=1060)
            game.text('Votre score ne sera pas enregistré dans le classement.',(110,238),18,MUTED,max_width=1060)
        elif page=='load_confirm':
            game.text('CHARGER LA SAUVEGARDE ?',(108,156),34,WHITE,True)
            if self.slot_index==SLOT_COUNT:
                game.text('Reprendre la sauvegarde automatique et remplacer la partie en cours.',(110,238),18,MUTED,max_width=1060)
            else:
                game.text(fill('Reprendre la case {slot} et remplacer la partie en cours.',game.settings.language,slot=self.slot_index+1),(110,238),18,MUTED,max_width=1060,translated=True)
        elif page=='bezels':
            game.text('CADRE D’ÉCRAN',(108,156),42,WHITE,True,max_width=1040)
            game.text('Décor adapté aux marges de l’écran.',(110,222),17,MUTED,max_width=1040)
        elif page=='settings':
            game.text('CONFIGURATION',(108,156),42,WHITE,True)
            game.text('Réglez votre aventure.',(110,222),17,MUTED)
            # Right panel: what the selected row does, instead of repeating its value.
            index=min(self.selected['settings'],len(LABELS['settings'])-1);action=ACTIONS['settings'][index]
            game.text(LABELS['settings'][index],(1026,286),22,GOLD,center=True,max_width=250)
            y=326
            for line in wrap_text(game,SETTINGS_HELP[action],15,250):
                game.canvas.blit_native(game.cache_text(line,15,WHITE,translated=True),(1026,y),'center');y+=24
            if action in ('display','resolution'):
                width,height=game.output_size()
                game.text(f'{width} × {height}',(1026,y+14),18,WHITE,center=True)
                if (width,height)!=(1920,1080):game.text('Rendu 1920 × 1080',(1026,y+44),13,MUTED,center=True)
            if game.settings.vsync and not game.presentation.vsync:
                note='VSync au prochain changement' if getattr(game,'vsync_pending',False) else 'VSync : cadence logicielle'
                game.text(note,(1026,520),13,GOLD,center=True)
            game.text('Les choix sont conservés',(1026,560),13,MUTED,center=True)
            game.text('au prochain lancement.',(1026,583),13,MUTED,center=True)
        values=self.values(game) if page=='settings' else None
        for index,(label,rect) in enumerate(zip(self.labels[page],self.rectangles(page))):
            selected=index==self.selected[page]
            draw.rect(game.canvas,(34,52,58) if selected else (15,34,42),rect)
            if selected:
                draw.rect(game.canvas,GOLD,rect,1)
                draw.rect(game.canvas,GOLD,(rect.x,rect.y,4,rect.h))
            if self.needs_hold(page,index) and selected:
                progress=self.hold.progress if self.hold.target==(page,index) else 0.
                if progress:draw.rect(game.canvas,(63,58,40),(rect.x+5,rect.y+2,round((rect.w-10)*progress),rect.h-4))
                draw.rect(game.canvas,(81,80,65),(rect.x+6,rect.bottom-7,rect.w-12,3))
                if progress:draw.rect(game.canvas,GOLD,(rect.x+6,rect.bottom-7,round((rect.w-12)*progress),3))
                game.text('Maintenir le clic' if getattr(game,'input_device',None)=='mouse' else 'Maintenir',(rect.right+18,rect.y+12),16,GOLD)
            unavailable=label=='Charger une partie' and not self.has_saves()
            label_y=rect.centery-13 if page=='title' else rect.y+8
            game.text(label,(rect.x+23,label_y),22,DISABLED if unavailable else GOLD if selected else WHITE,max_width=430)
            if page=='bezels' and index<len(BEZEL_MODES) and game.settings.bezel==BEZEL_MODES[index]:
                draw.line(game.canvas,GOLD,(rect.right-38,rect.y+23),(rect.right-31,rect.y+30),3)
                draw.line(game.canvas,GOLD,(rect.right-31,rect.y+30),(rect.right-19,rect.y+16),3)
            if values and values[index]:
                action=ACTIONS['settings'][index]
                if action in ('sound','music'):
                    amount=(game.settings.sound_volume if game.sound_on else 0) if action=='sound' else (game.settings.music_volume if game.settings.music else 0)
                    gauge=self.volume_gauge(index)
                    draw.rect(game.canvas,(65,78,78),gauge)
                    if amount:draw.rect(game.canvas,GOLD,(gauge.x,gauge.y,round(gauge.width*amount/100),gauge.h))
                if action=='language':self.flags.draw(game.canvas,game.settings.language,(rect.x+456,rect.y+8))
                game.text(values[index],(rect.x+500,rect.y+12),17,GOLD,max_width=185)
                locked=action=='resolution' and game.fullscreen
                if selected and not locked:game.text('←  →',(rect.right-63,rect.y+14),17,GOLD)
        back='Quitter' if page=='title' else 'Reprendre' if page=='pause' else 'Retour'
        draw_footer(game,back)
        if self.save_failed:game.text('Impossible d’enregistrer les réglages.',(110,648),12,GOLD)
        elif game.pad.connected:game.text('MANETTE CONNECTÉE',(970,688) if page=='title' else (988,635),12,GOLD,center=True)
