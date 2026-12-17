"""Startup loading for Game: textures, rendering prewarm, background layers, hero art and sounds."""
from __future__ import annotations
import math
import random
import pygame as pg
from jumpingjack import bavaria_levels,greece_levels,hollywood_levels,new_york_levels,secret_crypt,sewer_levels
from jumpingjack.attract import NOTICE as ATTRACT_NOTICE
from jumpingjack.campaign import LAST_LEVEL
from jumpingjack.cheat_codes import LEVELS as CHEAT_LEVELS
from jumpingjack.gpu_render import draw
from jumpingjack.image_loading import load_image
from jumpingjack.lives import game_over_tune,life_tune
from jumpingjack.loading import LoadingCancelled
from jumpingjack.localization import translate
from jumpingjack.medallion import tune as medallion_tune
from jumpingjack.menu_audio import load_sounds as load_menu_sounds
from jumpingjack.portable_data import GAME_DIR as ROOT
from jumpingjack.rendering import ParallaxLayer
from jumpingjack.robot_explosions import load_sounds as load_robot_sounds,GAINS as ROBOT_EXPLOSION_GAINS

# Same values as in main.py; tests/test_regressions.py checks that they match.
H=1080
GOLD=(237,194,105)
COUNTER_GLYPHS='0123456789/'


class AssetLoading:
    def loading_stage(self,progress,label):
        try:self.loading.show(self.native_canvas,self.screen,progress,label)
        except LoadingCancelled:
            self.close()
            raise

    def preload_textures(self):
        if not hasattr(self,'background_layers'):return
        images=[p.image for p in self.background_layers]+self.tiles
        images += self.egypt_scenery.images
        images += self.desert_art.images
        if hasattr(self,'cycle_art'):images += self.cycle_art.images
        images += self.hero_shadow.images
        images += self.temple_art.images
        images += self.secret_cave_art.images
        images += self.crypt_art.images
        images += self.secret_olympus_art.images
        images += self.hades_art.images
        images += self.sewer_art.images
        images += self.malibu_art.images
        images += self.secret_entry_art.images
        images += self.tower_art.images
        images += self.sobek_art.images
        images += self.ares_art.images
        images += self.zeus_art.images+self.hades_boss_art.images
        images += self.lohengrin_art.images
        images += self.m16_art.images
        images += self.pyroclaste_art.images
        images += self.greece_art.images
        images += self.bavaria_art.images
        images += self.new_york_art.images
        images += self.hollywood_art.images
        images += self.pit_rims.images
        images += self.vase_sprites.images
        images += self.barrel_sprites.images
        images += self.press_sprites.images
        images += self.bin_sprites.images
        images += [self.desert_sign]
        images += self.temple_exit_sprites.images
        images += self.castle_exit_sprites.images
        images += self.hero_death_sprites.images
        images += self.beetle_death_sprites.images
        images += self.blade_death_sprites.images
        images += self.sword_death_sprites.images
        images += self.laser_death_sprites.images
        images += [image for pair in self.hero_sprites for image in pair]
        if self.animation_bank:images += self.animation_bank.images
        if self.solar.effect:images += self.solar.effect.images
        if self.solar.impact:images += self.solar.impact.images
        if self.crocodile_sprites:images += self.crocodile_sprites.images
        images += self.hoplite_sprites.images
        images += self.knight_sprites.images
        images += self.city_guard_sprites.images
        images += self.film_guard_sprites.images
        if self.beetle_sprites:images += self.beetle_sprites.images
        images += self.scorpion_sprites.images
        images += self.gyrosphere_sprites.images
        images += self.fire_death_sprites.images
        images += self.water_death_sprites.images
        images += self.pit_death_sprites.images
        images += self.pit_darkness.images
        images += self.platform_sprites.images
        images += self.spike_sprites.images
        images += self.vulture_sprites.images
        images += self.crystal_sprites.images
        images += self.medallion_sprites.images
        images += [self.life_symbol,self.life_symbol_empty]
        images += self.resurrection_sprites.images
        images += self.solar_gauge.images
        images += self.obelisk_sprites.images
        images += self.menu.images
        images += self.world_atlas.images
        images += [self.haze,self.hud_panel,self.help_panel,self.title_shade,
                   self.overlay_shade,self.diagnostic_panel]
        images += list(self.text_cache.values())
        for label,size in (('SOBEK',19),('LE GARDIEN DES EAUX',22),('LA COLÈRE DU NIL',22),('SOBEK EST VAINCU',22)):
            images.append(self.cache_text(label,size,outlined=True))
        if self.loading.active and self.loading.enabled:
            for start in range(0,len(images),40):
                self.native_canvas.preload(images[start:start+40])
                self.loading_stage(.86+.09*min(len(images),start+40)/len(images),'Transfert des textures vers le rendu…')
        else:self.native_canvas.preload(images)

    def prepare_rendering(self):
        """Warm the real scene, HUD and common effects without advancing play."""
        state=self.state
        music_ready=self.music_ready
        self.music_ready=False
        try:
            self.world_atlas.prepare(self.settings.language)
            self.native_canvas.preload(self.world_atlas.images)
            # HUD counters ('07 / 52', '2 / 3') are drawn glyph by glyph: twelve
            # outlined glyphs per size replace thousands of prepared strings.
            for size in (20,23):
                for glyph in COUNTER_GLYPHS:self.cache_text(glyph,size,GOLD,outlined=True)
            for label in ('NIVEAU 01  /  LE SEUIL DU DÉSERT','NIVEAU 02  /  LE DÉSERT','NIVEAU 03  /  LE TEMPLE','NIVEAU 04  /  LA TOUR'):
                self.cache_text(label,11,(198,209,199),outlined=True)
            from jumpingjack.secret_cave_catalog import LABELS as SECRET_LABELS
            self.cache_text(secret_crypt.LABELS[self.settings.language],11,(198,209,199),outlined=True)
            self.cache_text(SECRET_LABELS[self.settings.language],11,(198,209,199),outlined=True)
            from jumpingjack.secret_olympus_catalog import LABELS as OLYMPUS_LABELS
            self.cache_text(OLYMPUS_LABELS[self.settings.language],11,(198,209,199),outlined=True)
            self.cache_text('LES HAUTEURS D’HÉLIOS',18,outlined=True)
            from jumpingjack.hades_levels import TITLES as HADES_TITLES
            self.cache_text('Malibu Beach',11,(198,209,199),outlined=True)
            for stage in sewer_levels.LEVELS:
                self.cache_text(f'{stage} / '+sewer_levels.title(stage,self.settings.language),11,(198,209,199),outlined=True)
            self.cache_text('LES ABÎMES D’HADÈS',18,outlined=True)
            for stage,title in enumerate(HADES_TITLES,1):
                self.cache_text(f'H{stage} / '+translate(title,self.settings.language),11,(198,209,199),outlined=True)
            from jumpingjack.sobek import Sobek
            from jumpingjack.ares import Ares
            from jumpingjack.lohengrin import Lohengrin
            from jumpingjack.m16 import M16
            from jumpingjack.pyroclaste import Pyroclaste
            from jumpingjack.zeus import Zeus
            from jumpingjack.hades import Hades
            for encounter in (Sobek,Ares,Lohengrin,M16,Pyroclaste,Zeus,Hades):
                self.cache_text(encounter.name,19,outlined=True)
                for label in (encounter.intro_title,encounter.phase_title,encounter.defeat_title):
                    self.cache_text(label,22,outlined=True)
            self.cache_text('LES CIMES DU ROI',18,outlined=True)
            self.cache_text('LES HAUTS DE MANHATTAN',18,outlined=True)
            self.cache_text('HOLLYWOOD · L’ENVERS DU RÊVE',18,outlined=True)
            for code in CHEAT_LEVELS:
                self.cache_text('CHEAT : '+code,12,GOLD,outlined=True)
            for label in (*greece_levels.HUD_LABELS.values(),*bavaria_levels.HUD_LABELS.values(),*new_york_levels.HUD_LABELS.values(),*hollywood_levels.HUD_LABELS.values()):
                self.cache_text(label,11,(198,209,199),outlined=True)
            # Illustrated results prepare their own labels; retired layouts waste HUD cache space.
            for label in ('CYCLE','×'):self.cache_text(label,12,GOLD,outlined=True)
            for digit in '0123456789':self.cache_text(digit,12,GOLD,outlined=True)
            for count in range(LAST_LEVEL+1):
                self.cache_text(f'{translate("Médaillons",self.settings.language)} : {count} / {LAST_LEVEL}',16,GOLD)
            for percent in range(101):self.cache_text(f'ASCENSION : {percent} %',16,GOLD,outlined=True)
            for label,color in (('ÉNERGIE SOLAIRE',GOLD),('ÉNERGIE SOLAIRE',(247,144,65)),
                                ('ÉNERGIE SOLAIRE ÉPUISÉE',(247,144,65)),
                                ('ÉNERGIE INSUFFISANTE',(255,160,91))):
                self.cache_text(label,10,color,outlined=True)
            self.cache_text('POINT DE REPRISE ACTIVÉ',19,GOLD,outlined=True)
            self.cache_text('VIE +1 OBTENUE',10,GOLD,outlined=True)
            self.cache_text('ÉPUISÉE',10,(247,144,65),outlined=True)
            self.cache_text(ATTRACT_NOTICE,16,GOLD,outlined=True)
            self.cache_text('VIES',9,GOLD)
            self.cache_text('GAME OVER',44,GOLD,True)
            for label in ('Capture enregistrée dans data/captures/.','Échec de la capture d’écran.'):
                self.cache_text(label,14,GOLD,outlined=True)
            self.cache_text('Vous avez perdu toutes vos vies.',24)
            # Control hints name only the device in use: warm the keyboard and controller versions.
            device=getattr(self,'input_device',None)
            for self.input_device in ('keyboard','pad'):
                for hint in ('Entrée, Start ou A pour une nouvelle partie','Entrée, Start ou A pour continuer'):self.cache_text(hint,18)
                self.cache_text('Stick / ← →  Bouger    A / Espace  Saut    Bas / S  Accroupir    RT / B / F  Tir    Maintenir A  Planer',16)
            self.input_device=device
            self.native_canvas.begin()
            self.menu.prepare(self)
            self.draw_solar_gauge(low=True)
            for digit in '0123456789':self.cache_text(digit,12,outlined=True)
            for digit in '0123456789':self.cache_text(digit,20,GOLD,outlined=True)
            self.cache_text('FPS',10,GOLD,outlined=True)
            # Include half-pixel rounding variants before their first appearance.
            self.native_canvas.begin()
            for width in (230,231,232):
                for height in (11,12,13):
                    size=(width,height);color=(81,69,44)
                    self.native_canvas.raster(('ellipse',color,size,0),size,
                        lambda image,color=color:pg.draw.ellipse(image,color,image.get_rect()),(100,100))
            for color in (GOLD,(130,224,227),(199,165,108)):
                for radius in (1,2,3):draw.circle(self.canvas,color,(100,100),radius)
            for name in ('title','settings','controls','play','pause','game_over'):
                self.state=name;self.draw(1,present=False)
            self.native_canvas.preload(list(self.text_cache.values()))
        finally:
            self.state=state
            self.music_ready=music_ready
            self.sync_bezel()
            # Submit the offscreen work; no screen swap or GPU readback.
            if self.native_canvas.gpu:self.native_canvas.renderer.target=None

    def load_background_layers(self):
        layers=[]
        for name,num,repeat in [('far',2,False),('middle',6,True),('near',12,True)]:
            path=ROOT/'assets'/f'parallax-{name}.png'
            if path.exists():
                im=load_image(str(path))
                im=im.convert_alpha() if repeat else im.convert()
                im=pg.transform.smoothscale(im,(3240,H))
                if repeat:im.set_alpha(255,pg.RLEACCEL)
            elif repeat:
                im=pg.Surface((3240,H),pg.SRCALPHA).convert_alpha()
            else:
                im=pg.transform.smoothscale(self.bg,(3240,H)) if self.bg else pg.transform.scale(self.sky,(3240,H))
            layers.append(ParallaxLayer(name,im,num,25,repeat))
        return tuple(layers)

    def make_tile(self,w,h,seed):
        r=random.Random(seed)
        s=pg.Surface((w,h)).convert()
        for y in range(h):
            c=1-y/h*.28
            draw.line(s,(int(157*c),int(115*c),int(66*c)),(0,y),(w,y))
        for _ in range(1500):
            x=r.randrange(w); y=r.randrange(h); shade=r.choice([(221,181,117),(117,84,50),(168,129,78)])
            s.set_at((x,y),shade)
        for y in (32,78,123):
            draw.line(s,(83,66,44),(0,y),(w,y),2)
            draw.line(s,(189,146,88),(0,y+2),(w,y+2))
            x=r.randrange(20,110);draw.line(s,(94,72,45),(x,y-44),(x,y),2)
        return s

    def load_hero(self):
        path=ROOT/'assets'/'hero-atlas-v2.png'
        if not path.exists():return []
        sheet=load_image(str(path)).convert_alpha()
        if sheet.get_at((0,0)).a>32:return []
        cw=sheet.get_width()//4
        # The legacy atlas's second row starts above its mathematical midpoint.
        divider=round(sheet.get_height()*.465)
        cells=[]
        for i in range(8):
            y0,y1=(0,divider) if i<4 else (divider,sheet.get_height())
            cell=sheet.subsurface(((i%4)*cw,y0,cw,y1-y0))
            bounds=cell.get_bounding_rect(min_alpha=30)
            if not bounds.w or not bounds.h:return []
            cells.append(cell.subsurface(bounds))
        scale=min(114/max(im.get_height() for im in cells),132/max(im.get_width() for im in cells))
        sprites=[]
        for im in cells:
            bounds=im.get_rect()
            im=pg.transform.smoothscale(im,(max(1,int(bounds.w*scale)),max(1,int(bounds.h*scale))))
            sprites.append((im,pg.transform.flip(im,True,False)))
        return sprites

    def make_sounds(self):
        try:
            from array import array
            if not pg.mixer.get_init(): return
            rate,_,channels=pg.mixer.get_init()
            for name in ('guard','parry','aim','shot','summon','hit','phase','defeat'):
                self.sounds['sobek_'+name]=pg.mixer.Sound(str(ROOT/'assets'/'audio'/f'sobek-{name}-v1.wav'))
            for name,freq,duration in [('gem',880,.13),('jump',260,.13),('fall',140,.25),('win',520,.7),('crocodile',95,.18),('bong',185,.24)]:
                data=array('h')
                for i in range(int(rate*duration)):
                    t=i/rate; env=(1-t/duration)**2
                    f=freq*(1+t*2) if name!='fall' else freq*(1-t)
                    if name=='bong':
                        v=int(3600*math.exp(-19*t)*(math.sin(2*math.pi*freq*t)
                              +.48*math.sin(2*math.pi*freq*2.76*t)+.22*math.sin(2*math.pi*freq*5.4*t)))
                    else:v=int(1900*env*(math.sin(2*math.pi*f*t)+.3*math.sin(4*math.pi*f*t)))
                    for _ in range(channels): data.append(v)
                self.sounds[name]=pg.mixer.Sound(buffer=data)
            self.sounds['medallion']=pg.mixer.Sound(buffer=medallion_tune(rate,channels))
            self.sounds['game_over']=pg.mixer.Sound(buffer=game_over_tune(rate,channels))
            self.sounds['life']=pg.mixer.Sound(buffer=life_tune(rate,channels))
            self.sounds.update(load_menu_sounds(rate,channels))
            self.sounds.update(load_robot_sounds(ROOT/'assets'/'audio'))
            try:self.sounds['barrel']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'royal-barrel-break-v1.wav'))
            except (pg.error,OSError):pass
            try:self.sounds['press_break']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'city-press-break-v1.wav'))
            except (pg.error,OSError):pass
            try:self.sounds['bin_break']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'hollywood-bin-break-v1.wav'))
            except (pg.error,OSError):pass
            try:self.sounds['solar']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'solar-ray-user-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['checkpoint']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'pylon-activation-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['electric_death']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'hero-electric-death-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['scorpion_shot']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'scorpion-shot-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['m16_laser_charge']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'m16-laser-charge-v1.wav'))
            except (pg.error,OSError):pass
            for key,filename in (('m16_explosion','m16-explosion-v1.wav'),('m16_laser_impact','m16-laser-impact-user-v1.wav')):
                try:self.sounds[key]=pg.mixer.Sound(str(ROOT/'assets'/'audio'/filename))
                except (pg.error,OSError):pass
            for key,filename in (('pyroclaste_flame','pyroclaste-flame-user-v1.wav'),('pyroclaste_inferno','pyroclaste-inferno-v1.wav')):
                try:self.sounds[key]=pg.mixer.Sound(str(ROOT/'assets'/'audio'/filename))
                except (pg.error,OSError):pass
            try:self.sounds['crocodile_death']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'hero-crocodile-death-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['water_entry']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'water-entry-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['pit_death']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'hero-pit-death-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['hoplite_destruction']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'hoplite-destruction-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['knight_destruction']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'knight-destruction-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['vulture_dive']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'vulture-dive-cry-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['sword_death']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'hero-sword-death-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['blade_death']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'hero-blade-death-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['fire_death']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'hero-fire-death-v1.ogg'))
            except (pg.error,OSError):pass
            try:self.sounds['cave_waterfall']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'secret-cave-waterfall-v1.ogg'))
            except (pg.error,OSError):pass
            from jumpingjack.cave_audio import load_sounds as load_cave_sounds
            self.cave_sounds=load_cave_sounds(ROOT/'assets'/'audio'/'cave')
        except (pg.error,ImportError): pass

    def sound(self,name,x=None):
        if not self.timeline.mode and self.sound_on and name in self.sounds:
            source=self.solar.sound_pan if name=='solar' else x
            bank=getattr(self,'cave_sounds',{}) if (self.level_id in (3,7) or self.in_sewers) and self.state=='play' else {}
            if name=='solar' and name in bank:
                from jumpingjack.cave_audio import ReverbSource
                source=ReverbSource(source)
            return self.spatial_audio.play(bank.get(name,self.sounds[name]),source,self.hero.x)

    def update_sound_positions(self):
        self.update_waterfall_audio()
        self.spatial_audio.update(self.hero.x,self.sound_on)

    def apply_sound_volume(self):
        for bank in (self.sounds,getattr(self,'cave_sounds',{})):
            for name,sound in bank.items():
                sound.set_volume(self.settings.sound_volume/100*ROBOT_EXPLOSION_GAINS.get(name,1.))

