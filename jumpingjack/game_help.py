"""Static, illustrated help: all text, thumbnails and panels prepared at loading."""
import pygame as pg
from jumpingjack.pad_prompts import render_prompt
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas,SCALE,draw
from jumpingjack.balance import CYCLE_MULTIPLIER_CAP

GOLD=(237,194,105)
WHITE=(246,236,210)
MUTED=(174,191,191)
TABS=('Histoire','Jouer','Énergie et vies','Boss','Score','Partie et cycles')
RECTANGLES=tuple(pg.Rect(108+i*178,16,168,44) for i in range(len(TABS)))+(pg.Rect(108,670,220,34),)

# Canonical source strings are localized before measuring and baking the panels.
EN_TABS=('Story','Play','Energy and lives','Bosses','Score','Games and cycles')
TEXTS={'Aide':'Help','AIDE':'HELP','Énergie et vies':'Energy and lives',
       'Partie et cycles':'Games and cycles','Boss':'Bosses',
       '← → / Stick : rubriques · Échap / B : retour':'← → / Stick: sections · Escape / B: back'}
FR=(
    (
        'Traversez cinq mondes de quatre niveaux et affrontez leurs gardiens.',
        'Se déplacer : ← → ou Q / D · Stick gauche ou croix directionnelle.',
        'Sauter : Espace ou ↑ · A ou croix haut.',
        'Planer : maintenez Saut pendant la descente. Le plané consomme de l’énergie.',
        'S’accroupir : ↓ ou S · Stick ou croix bas.',
        'Descendre d’une plateforme suspendue : Bas + Saut · Bas + A.',
        'Rayon solaire : F · RT ou B. Pause : Échap · Start.',
        'Le rayon suit la direction du héros. Tirez debout, accroupi ou en sautant, mais pas pendant le plané. Les obstacles peuvent arrêter le rayon.',
    ),
    (
        'La jauge solaire alimente le rayon et le plané.',
        'Énergie maximale : 100 · Début de partie et reprise après une mort : 60.',
        'Un éclat donne 10 points. Un rayon coûte 30 points et le vol 4 points par seconde.',
        'Novice · 5 vies, rayon à 20, vol à 2 par seconde, hors classement. À pleine énergie, les éclats rapportent encore des points.',
        'Normal · 3 vies. Vétéran · 1 vie, cycle 2 et médaille au classement. Trois médaillons donnent une vie supplémentaire.',
        'Les ennemis, leurs tirs et les dangers du décor peuvent vous coûter une vie.',
        'Tant qu’il reste des vies, reprenez au dernier point de reprise activé, ou au début du niveau. À zéro vie : Game Over définitif.',
    ),
    (
        'Un boss vous attend après les niveaux 04, 08, 12, 16 et 20.',
        'Utilisez les deux plateformes de tir à gauche : elles correspondent aux zones haute et basse du boss.',
        'Sa garde bloque alternativement le haut ou le bas, au hasard. Visez la zone découverte : chaque rayon solaire retire un seul point de vie.',
        'Depuis le sol, vous ne pouvez pas le blesser. Depuis la plateforme la plus haute, le rayon passe au-dessus de lui.',
        'Trois éclats réapparaissent rapidement sur l’un des quatre emplacements : le sol et les trois plateformes. Récupérez-les pour recharger.',
        'Le contact est mortel. Observez les signaux qui annoncent ses attaques et ses invocations, puis esquivez avant de tirer.',
        'Les dégâts infligés au boss sont conservés entre vos vies.',
    ),
    (),
    (
        'Après le niveau 20, reprenez au niveau 01 dans le cycle suivant, avec votre score et vos vies restantes.',
        'Les ennemis et leurs tirs ordinaires accélèrent avec les cycles. Le piqué des vautours garde sa vitesse normale ; les boss ont leurs réglages propres.',
        'Tous les nouveaux gains de score sont multipliés par le numéro du cycle, jusqu’à ×{cap}. Les points déjà acquis restent conservés.',
        'À deux joueurs, chacun conserve son score, ses vies, son niveau et son cycle. Une vie perdue passe la main à l’autre joueur.',
        'Sauvegardez uniquement depuis le bilan de fin de niveau. Le chargement reprend à l’étape suivante. À deux joueurs, les deux parcours sont enregistrés ensemble.',
        'À la fin d’une partie, un score admissible peut entrer dans les 15 meilleurs scores.',
    ),
)
EN=(
    (
        'Travel through five worlds of four levels and challenge their guardians.',
        'Move: ← → or Q / D · Left stick or D-pad.',
        'Jump: Space or ↑ · A or D-pad up.',
        'Glide: hold Jump while falling. Gliding consumes solar energy.',
        'Crouch: ↓ or S · Stick or D-pad down.',
        'Drop through a suspended platform: Down + Jump · Down + A.',
        'Solar ray: F · RT or B. Pause: Escape · Start.',
        'Fire in the direction you face, standing, crouching or jumping. You cannot fire while gliding. Obstacles can stop the ray.',
    ),
    (
        'Solar energy powers your ray and your glide.',
        'Maximum energy: 100 · Starting energy and energy after a lost life: 60.',
        'One shard: +10 · One ray: −30 · Gliding: −4 per second.',
        'Novice · 5 lives, rays cost 20, gliding costs 2 per second, no high scores. Shards still earn points at full energy.',
        'Normal · 3 lives. Veteran · 1 life, cycle 2 and a high score medal. Collect three medallions to earn an extra life.',
        'Enemies, projectiles and environmental hazards can cost you a life.',
        'With lives remaining, restart at your activated checkpoint or the beginning of the level. With no lives remaining, the game ends.',
    ),
    (
        'Bosses await after levels 04, 08, 12, 16 and 20.',
        'Use the two firing platforms on the left to reach the upper and lower target zones.',
        'The guard randomly blocks either height. Aim at the exposed zone: each solar ray removes one health point.',
        'Shots from the ground cannot hurt the boss. Shots from the highest platform pass above it.',
        'Three shards quickly return at one of four sites: the ground and the three platforms. Collect them to recharge.',
        'Contact is lethal. Watch the signals announcing attacks and summons, then dodge before firing.',
        'Damage dealt to the boss is preserved between your lives.',
    ),
    (),
    (
        'After level 20, return to level 01 in the next cycle, keeping your score and remaining lives.',
        'Ordinary enemies and their projectiles accelerate each cycle. Vulture dives retain their normal speed; bosses use their own settings.',
        'All new point awards are multiplied by the current cycle number, up to ×{cap}. Points already earned are preserved.',
        'In two-player mode, each player keeps their own score, lives, level and cycle. Losing a life passes control to the other player.',
        'Save only from the end-of-level results. Loading resumes at the next stage. In two-player mode, both runs are saved together.',
        'When a game ends, an eligible score can enter the top 15.',
    ),
)


def localized(text,language):
    from jumpingjack.localization import translate
    text=translate(text,language)
    if '{cap}' in text:text=text.format(cap=CYCLE_MULTIPLIER_CAP)
    return text


BOSS_ICON_BAKE='help-boss-icons'


class HelpBook:
    def __init__(self):
        self.icons={};self.boss_icons=[];self.panels=[];self.language=None

    def prepare_icons(self,game):
        if self.icons:return
        def icon(name,image):
            bounds=image.get_bounding_rect(min_alpha=24)
            if not bounds.w:raise ValueError(f'Empty help thumbnail: {name}')
            image=image.subsurface(bounds)
            ratio=min(62/image.get_width(),62/image.get_height())
            self.icons[name]=pg.transform.smoothscale(image,(max(1,round(image.get_width()*ratio)),max(1,round(image.get_height()*ratio))))
        icon('shard',game.crystal_sprites.atlas.subsurface(game.crystal_sprites.areas[12]))
        icon('medal',game.medallion_sprites.atlas.subsurface(game.medallion_sprites.world[12]))
        icon('life',game.life_symbol)
        # Guards and props of the five worlds come baked: the help needs no world lot.
        from jumpingjack.portable_data import ASSETS_DIR
        from jumpingjack.results_art import world_icons
        worlds=world_icons(game,ASSETS_DIR)
        for name in ('vase','barrel','press','bin'):icon(name,worlds[name])
        icon('beetle',game.beetle_sprites.frame(('flight',1,0,0)))
        icon('croc',game.crocodile_sprites.walk[0].images[0])
        for name in ('hoplite','knight','guard','film'):icon(name,worlds[name])
        icon('vulture',game.vulture_sprites.atlas.subsurface(game.vulture_sprites.areas[('flight',1,0,0)]))
        from jumpingjack.gyrosphere import DIAMETER
        icon('gyro',game.gyrosphere_sprites.atlas.subsurface((0,0,DIAMETER,DIAMETER)))
        # Render the whole scorpion (including its tail) once into a transparent
        # software canvas. Never sample or transform resources while drawing help.
        from jumpingjack.scorpion import Scorpion
        native=NativeCanvas();native.surface=pg.Surface(native.size,pg.SRCALPHA).convert_alpha()
        game.scorpion_sprites.draw(DesignCanvas(native),Scorpion(0,((640,600,700,400,1),)),0)
        icon('scorpion',native.surface)

    def prepare_boss_icons(self,game):
        if self.boss_icons:return
        from jumpingjack import baked_art
        from jumpingjack.boss_encounters import LEVELS,encounter_class
        baked=baked_art.load(BOSS_ICON_BAKE)
        if baked is not None and len(baked[0])==len(LEVELS):
            names=[encounter_class(level).name for level in LEVELS.values()]
            self.boss_icons=list(zip(names,baked[0]));return
        self.compute_boss_icons(game)
        baked_art.record(BOSS_ICON_BAKE,[image for _name,image in self.boss_icons])

    def compute_boss_icons(self,game):
        from jumpingjack.boss_encounters import LEVELS,encounter_class
        native=NativeCanvas();native.surface=pg.Surface(native.size,pg.SRCALPHA).convert_alpha()
        canvas=DesignCanvas(native)
        for key,level in LEVELS.items():
            native.surface.fill((0,0,0,0))
            boss=encounter_class(level)();boss.state='idle'
            getattr(game,key+'_art').draw(canvas,boss,1.)
            # Sobek's draw also paints his exit door to the left of the boss.
            # Keep only the character region, with the full silhouette intact.
            image=native.surface.subsurface((900,0,1020,1080))
            image=image.subsurface(image.get_bounding_rect(min_alpha=24)).copy()
            self.boss_icons.append((boss.name,image))

    def prepare(self,game):
        from jumpingjack.localization import translate
        game.story_art.prepare(game)
        self.prepare_icons(game)
        self.prepare_boss_icons(game)
        language=game.settings.language
        signature=(language,repr(game.bindings.data),game.bindings.style)
        if self.language==signature:return
        for panel in self.panels:game.native_canvas.textures.pop(id(panel),None)
        self.language=signature;self.panels=[]
        self.fr=language=='fr'
        b=game.bindings
        for index,paragraphs in enumerate(FR if self.fr else EN):
            if index==0:
                def pair(action):
                    labels=[]
                    for device in ('keyboard','pad'):
                        label=b.label(device,action,language,icons=True).split(' / ')
                        labels.append(' / '.join(label[:2])+(' / …' if len(label)>2 else ''))
                    return ' · '.join(labels)
                paragraphs=(paragraphs[0],
                    translate('Gauche',language)+' : '+pair('left'),
                    translate('Droite',language)+' : '+pair('right'),
                    translate('Saut',language)+' : '+pair('jump'),
                    translate('Planer (maintenir)',language)+' : '+pair('glide'),
                    translate('S’accroupir',language)+' : '+pair('down'),
                    translate('Descendre',language)+' : '+pair('drop'),
                    translate('Rayon solaire',language)+' : '+pair('fire'),
                    translate('Pause',language)+' : '+pair('pause'),paragraphs[-1])
            panel=pg.Surface((1590,615),pg.SRCALPHA).convert_alpha()
            panel.fill((11,28,37,240))
            if index==3:self.score_panel(game,panel)
            else:
                y=15
                for paragraph in paragraphs:
                    size=16 if index==0 else 17 if index==2 else 18
                    gap=6 if index==0 else 8 if index==2 else 12
                    y=self.paragraph(game,panel,paragraph,18,y,1024,size,WHITE)+gap
                if index==2:self.boss_gallery(game,panel,max(268,y+3))
                if y>410:raise ValueError(f'Help page {index} overflows: {y}')
            self.panels.append(panel)
        game.native_canvas.preload(self.panels)

    def boss_gallery(self,game,panel,top):
        height=384-top
        if height<60:raise ValueError(f'Boss gallery overlaps help text: {top}')
        for index,(name,image) in enumerate(self.boss_icons):
            center=106+index*212
            pg.draw.rect(panel,(23,43,50),pg.Rect(round((center-100)*SCALE),round((top-8)*SCALE),300,round((414-top)*SCALE)))
            ratio=min(184*SCALE/image.get_width(),height*SCALE/image.get_height())
            thumbnail=pg.transform.smoothscale(image,(max(1,round(image.get_width()*ratio)),max(1,round(image.get_height()*ratio))))
            panel.blit(thumbnail,thumbnail.get_rect(midbottom=(round(center*SCALE),round(384*SCALE))))
            label=game.font(13).render(name,True,GOLD)
            panel.blit(label,label.get_rect(midtop=(round(center*SCALE),round(387*SCALE))))

    @staticmethod
    def line(game,panel,text,x,y,size=17,color=WHITE):
        text=localized(text,game.settings.language)
        image=render_prompt(game.font(size),text,color)
        panel.blit(image,(round(x*SCALE),round(y*SCALE)))

    def paragraph(self,game,panel,text,x,y,width,size=17,color=MUTED):
        text=localized(text,game.settings.language)
        font=game.font(size);line=''
        for word in text.split():
            candidate=f'{line} {word}'.strip()
            if line and font.size(candidate)[0]>width*SCALE:
                self.line(game,panel,line,x,y,size,color);y+=size+6;line=word
            else:line=candidate
        if line:self.line(game,panel,line,x,y,size,color);y+=size+6
        return y

    def score_panel(self,game,panel):
        self.line(game,panel,'BARÈME DU CYCLE 1' if self.fr else 'CYCLE 1 POINTS',18,10,16,GOLD)
        rows=(
            (('beetle','croc','hoplite','knight','guard','film'),'Scarabée, crocodile, gardien','Beetle, crocodile, foot guard','100'),
            (('vulture',),'Vautour robot','Robot vulture','200'),
            (('gyro',),'Gyrosphère','Gyrosphere','200'),
            (('scorpion',),'Scorpion robot','Robot scorpion','300'),
            (('shard',),'Éclat solaire','Solar shard','10'),
            (('vase','barrel','press','bin'),'Objet cassable','Breakable object','10'),
            (('medal',),'Médaillon','Medallion','500'),
            (('life',),'Vie restante en fin de niveau','Life left at level end','100'),
        )
        for index,(icons,fr,en,value) in enumerate(rows):
            x=16+(index//4)*526;y=38+(index%4)*57
            pg.draw.rect(panel,(23,43,50),pg.Rect(round(x*SCALE),round(y*SCALE),771,80))
            # Small groups identify all variants without hiding any silhouette.
            for n,key in enumerate(icons):
                image=self.icons[key]
                if len(icons)>4:
                    image=pg.transform.smoothscale(image,(max(1,round(image.get_width()*.61)),max(1,round(image.get_height()*.61))))
                cx=(x+15+n*(25 if len(icons)>4 else 29))*SCALE
                panel.blit(image,image.get_rect(midleft=(round(cx),round((y+27)*SCALE))))
            label=fr if self.fr else en
            self.paragraph(game,panel,label,x+172,y+9,244,16,WHITE)
            image=game.font(20).render(value,True,GOLD)
            panel.blit(image,image.get_rect(topright=(round((x+505)*SCALE),round((y+13)*SCALE))))
        lines=(
            'Fin de niveau : numéro du niveau × 1 000, plus 100 par vie restante.',
            'Tous les gains × numéro du cycle, jusqu’à ×{cap}. Niveau 04, 3 vies, cycle 2 : (4 000 + 300) × 2 = 8 600.',
            'Les points déjà acquis restent conservés ; seul le nouveau gain est multiplié.',
            'Arènes : éclats renouvelables et invocations sans points. Vaincre le boss donne le bonus de fin de niveau.',
        ) if self.fr else (
            'Level completion: level number × 1,000, plus 100 per remaining life.',
            'All awards × cycle number, up to ×{cap}. Level 04, 3 lives, cycle 2: (4,000 + 300) × 2 = 8,600.',
            'Points already earned are preserved; only new awards are multiplied.',
            'Arenas: renewable shards and summoned enemies award no points. Victory gives the level completion bonus.',
        )
        y=274
        for index,line in enumerate(lines):y=self.paragraph(game,panel,line,18,y,1024,16,GOLD if index<2 else MUTED)+4
        if y>410:raise ValueError(f'Score help overflows: {y}')

    def draw(self,game,tab,selected):
        if self.language is None or self.language[-1]!=game.bindings.style:self.prepare(game)
        if tab==0:game.story_art.draw(game,journal=True)
        else:
            game.text('AIDE',(108,92),38,WHITE,True)
            game.canvas.blit_native(self.panels[tab-1],(108,222))
        for index,rect in enumerate(RECTANGLES):
            active=index==selected
            draw.rect(game.canvas,(34,52,58) if active else (15,34,42),rect)
            if active:draw.rect(game.canvas,GOLD,rect,1)
            if index==tab:draw.rect(game.canvas,GOLD,(rect.x,rect.bottom-3,rect.w,3))
            label=TABS[index] if index<len(TABS) else 'Retour'
            game.text(label,(rect.x+12,rect.y+8),17,GOLD if active else WHITE,max_width=rect.w-24)
        game.text('← → / Stick : rubriques · Échap / B : retour',
                  (360,680),14,MUTED,max_width=820)
