"""Startup loading for Game: textures, rendering prewarm, background layers, hero art and sounds."""
from __future__ import annotations
import math
import random
import time
import pygame as pg
from jumpingjack.attract import NOTICE as ATTRACT_NOTICE
from jumpingjack.campaign import LAST_LEVEL
from jumpingjack.cheat_codes import LEVELS as CHEAT_LEVELS
from jumpingjack.gpu_render import draw
from jumpingjack.image_loading import load_image
from jumpingjack.lives import game_over_tune,life_tune
from jumpingjack.loading import LoadingCancelled
from jumpingjack.menu import WHITE as MENU_WHITE,DISABLED as MENU_DISABLED
from jumpingjack.localization import translate
from jumpingjack.medallion import tune as medallion_tune
from jumpingjack.menu_audio import load_sounds as load_menu_sounds
from jumpingjack import feedback_audio
from jumpingjack.portable_data import GAME_DIR as ROOT
from jumpingjack.rendering import ParallaxLayer
from jumpingjack import world_assets
from jumpingjack.world_assets import ATTRIBUTE_WORLD
from jumpingjack.robot_explosions import load_sounds as load_robot_sounds,GAINS as ROBOT_EXPLOSION_GAINS

# Same values as in main.py; tests/test_regressions.py checks that they match.
H=1080
GOLD=(237,194,105)
COUNTER_GLYPHS='0123456789/'


class AssetLoading:
    def __getattr__(self,name):
        # Only reached when normal lookup fails: a world attribute whose lot is
        # not loaded yet. Loading it here keeps every path correct; planned
        # loading (world_assets) avoids this ever happening during play.
        key=ATTRIBUTE_WORLD.get(name)
        if key is None or 'loaded_worlds' not in self.__dict__:
            raise AttributeError(f'{type(self).__name__!r} object has no attribute {name!r}')
        owner=self.__dict__.get('asset_owner')
        if owner is not None:
            # A demonstration scene shares the game's lots.
            value=getattr(owner,name);self.__dict__[name]=value;return value
        self.load_world(key)
        return self.__dict__[name]

    def load_world(self,key):
        """Make world key's lot available now, waiting for it if needed."""
        if key in self.loaded_worlds:return
        loader=self.__dict__.get('world_loader')
        if loader is not None and loader.key not in (None,key):loader.cancel()
        if loader is not None and loader.key==key:
            loader.finish(self.world_wait_screen(key))
            key,lot=loader.take()
        elif loader is not None and getattr(self,'loading',None) is not None and not self.loading.active and not self.headless_assets:
            # Between two worlds: build in the thread behind a loading screen.
            loader.request(key);loader.finish(self.world_wait_screen(key))
            key,lot=loader.take()
        else:lot=world_assets.load(self,key,ROOT/'assets')
        self.install_world(key,lot)
        self.flush_world_uploads()
        self.close_world_wait_screen()

    def install_world(self,key,lot):
        """Put a complete lot on the game; its textures are uploaded over the next frames."""
        for name,value in lot.items():setattr(self,name,value)
        self.loaded_worlds.add(key)
        if 'text_cache' in self.__dict__ and 'settings' in self.__dict__:world_assets.prepare_texts(self,key)
        if 'native_canvas' in self.__dict__:self.pending_uploads=getattr(self,'pending_uploads',[])+world_assets.images(self,key)

    def upload_world_textures(self,budget=.004,clock=time.perf_counter):
        """Send queued lot textures to the GPU for at most budget seconds."""
        pending=getattr(self,'pending_uploads',None)
        if not pending:return
        if not self.native_canvas.gpu:pending.clear();return
        started=clock()
        while pending and clock()-started<budget:self.native_canvas.preload([pending.pop(0)])

    def flush_world_uploads(self):self.upload_world_textures(budget=float('inf'))

    def unload_world(self,key):
        """Forget world key's lot and its GPU textures."""
        if key not in self.loaded_worlds:return
        images=world_assets.images(self,key)
        self.native_canvas.evict(images)
        dropped={id(image) for image in images}
        self.pending_uploads=[image for image in getattr(self,'pending_uploads',[]) if id(image) not in dropped]
        for name in world_assets.BY_KEY[key].attributes:self.__dict__.pop(name,None)
        self.loaded_worlds.discard(key)
        world_assets.clear_load_caches(keep_types=world_assets.core_types(self))

    def release_worlds(self,keep):
        if self.headless_assets:return  # tests and captures keep what they loaded
        for key in [key for key in self.loaded_worlds if key not in keep]:self.unload_world(key)

    def enter_world(self,key):
        """Called when a level of world key starts: only that lot stays in memory."""
        if self.__dict__.get('is_attract') or 'loaded_worlds' not in self.__dict__:return
        loader=self.world_loader
        if loader.key not in (None,key):loader.cancel()
        if key not in self.loaded_worlds:self.load_world(key)
        self.flush_world_uploads()
        self.release_worlds({key})

    def world_loading_allowed(self):
        """Screens where preparing a world cannot disturb play or the demo."""
        from jumpingjack.attract import startup_menu
        if self.state in ('win','travel'):return True
        attract=self.__dict__.get('attract')
        return startup_menu(self) and attract is not None and not attract.active

    def wanted_worlds(self):
        """Worlds that should be in memory for the current screen, most urgent first."""
        from jumpingjack.attract import startup_menu
        current=world_assets.world_for_level(self.level_id)
        if self.state in ('win','travel'):
            following=world_assets.next_world(current)
            journey=self.state=='travel' and self.world_journey.active and self.world_journey.target is not None
            if journey:
                target=self.world_journey.target
                return (current,world_assets.ORDER[target]) if target<len(world_assets.ORDER) else (current,)
            # Results after the world's boss: the next world is prepared behind them.
            if following and self.level_id%4==0 and self.sobek is not None and not self.in_secret_excursion:
                return (current,following)
            return (current,)
        if startup_menu(self):
            return tuple(dict.fromkeys(('egypt',self.demo_world)))
        return (current,)

    def update_world_loading(self):
        """Once per frame: open or close the loading gate, install a finished lot."""
        if self.__dict__.get('is_attract') or 'world_loader' not in self.__dict__:return
        loader=self.world_loader
        allowed=self.world_loading_allowed()
        wanted=self.wanted_worlds()
        if loader.key is not None and loader.key not in wanted:loader.allow(False)
        else:loader.allow(allowed)
        if not allowed:
            # Never let an attribute be built while the player plays.
            if loader.running:loader.hold()
            return
        finished=loader.take()
        if finished is not None:self.install_world(*finished)
        self.upload_world_textures()
        if loader.key is None and not getattr(self,'pending_uploads',None):
            missing=[key for key in wanted if key not in self.loaded_worlds]
            if missing:loader.request(missing[0]);loader.allow(True)
            elif self.state not in ('win','travel'):self.release_worlds(set(wanted))

    def world_wait_screen(self,key):
        if getattr(self,'headless',True) or not hasattr(self,'screen'):return None
        from jumpingjack.loading import LoadingScreen
        if getattr(self,'world_loading_screen',None) is None:
            self.world_loading_screen=LoadingScreen(language=self.settings.language,cancellable=False)
        label=world_assets.BY_KEY[key].label
        def wait(progress):
            self.world_loading_screen.show(self.native_canvas,self.screen,progress,label)
            if self.world_loading_screen.quit_requested:self.quit_requested=True
        return wait

    def close_world_wait_screen(self):
        screen=getattr(self,'world_loading_screen',None)
        if screen is not None:
            screen.release(self.native_canvas);self.world_loading_screen=None

    def loading_stage(self,progress,label):
        try:self.loading.show(self.native_canvas,self.screen,progress,label)
        except LoadingCancelled:
            self.close()
            raise

    def preload_textures(self):
        if not hasattr(self,'background_layers'):return
        images=[p.image for p in self.background_layers]+self.tiles
        if hasattr(self,'cycle_art'):images += self.cycle_art.images
        images += self.hero_shadow.images
        images += self.sobek_art.images
        images += self.pit_rims.images
        images += [self.desert_sign]
        images += self.hero_death_sprites.images
        images += self.beetle_death_sprites.images
        images += self.blade_death_sprites.images
        images += self.sword_death_sprites.images
        images += self.laser_death_sprites.images
        images += [image for pair in self.hero_sprites for image in pair]
        for bank in self.character_banks.values():
            if bank:images += bank.images
        images += self.jenny_temple.images+self.jenny_castle.images
        if self.solar.effect:images += self.solar.effect.images
        if self.solar.impact:images += self.solar.impact.images
        if self.crocodile_sprites:images += self.crocodile_sprites.images
        if self.beetle_sprites:images += self.beetle_sprites.images
        images += self.scorpion_sprites.images
        images += self.gyrosphere_sprites.images
        images += self.shark_sprites.images
        images += self.fire_death_sprites.images
        images += self.water_death_sprites.images
        images += self.pit_death_sprites.images
        images += self.jenny_deaths.images
        images += self.pit_darkness.images
        images += self.platform_sprites.images
        images += self.spike_sprites.images
        images += self.vulture_sprites.images
        images += self.crystal_sprites.images
        images += self.fauna_sprites.images
        images += self.medallion_sprites.images
        images += [self.life_symbol,self.life_symbol_empty]
        images += self.resurrection_sprites.images
        images += self.solar_gauge.images
        images += self.obelisk_sprites.images
        images += self.menu.images
        images += self.world_atlas.images
        images += [self.haze,self.hud_panel,self.help_panel,self.title_shade,
                   self.overlay_shade,self.diagnostic_panel]
        for key in sorted(self.loaded_worlds,key=world_assets.ORDER.index):
            images+=world_assets.images(self,key)
        images += list(self.text_cache.values())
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
            # Level titles, boss names and secret areas belong to their world's lot.
            for key in sorted(self.loaded_worlds,key=world_assets.ORDER.index):world_assets.prepare_texts(self,key)
            for code in CHEAT_LEVELS:
                self.cache_text('CHEAT : '+code,12,GOLD,outlined=True)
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
            for label in ('Nouvelle partie','Charger une partie','Menu principal'):
                for color in (GOLD,MENU_WHITE,MENU_DISABLED):self.cache_text(label,21,color)
            self.cache_text('Aucune sauvegarde pour l’instant.',16,GOLD)
            # Control hints name only the device in use: warm the keyboard and controller versions.
            device=getattr(self,'input_device',None)
            for self.input_device in ('keyboard','pad'):
                if self.input_device=='pad':
                    from jumpingjack.menu_footer import confirm_label
                    for label in ('Nouvelle partie','Charger une partie','Menu principal'):
                        for color in (GOLD,MENU_DISABLED):self.cache_text(confirm_label(self,label),21,color,translated=True)
                for hint in ('Entrée, Start ou A pour une nouvelle partie','Entrée, Start ou A pour continuer'):self.cache_text(hint,18)
                self.cache_text('Stick / ← →  Bouger    A / Espace  Saut    Bas / S  Accroupir    RT / B / F  Tir    Maintenir A  Planer',16)
            self.input_device=device
            self.native_canvas.begin()
            self.menu.prepare(self)
            self.draw_solar_gauge(low=True)
            for digit in '0123456789':self.cache_text(digit,12,outlined=True)
            for digit in '0123456789':self.cache_text(digit,20,GOLD,outlined=True)
            for glyph in ':.':self.cache_text(glyph,20,GOLD,outlined=True)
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
        self.jenny_voices={}
        try:
            from array import array
            if not pg.mixer.get_init(): return
            rate,_,channels=pg.mixer.get_init()
            self.sounds['achievement']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/'achievement.wav'))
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
            from jumpingjack import movement_audio
            self.sounds.update(movement_audio.load(ROOT/'assets'/'audio'/'movement'))
            self.sounds.update(load_menu_sounds(rate,channels))
            feedback_audio.prepare(self.sounds,ROOT/'assets'/'audio'/'feedback')
            self.sounds.update(load_robot_sounds(ROOT/'assets'/'audio'))
            from jumpingjack.boss_voices import load as load_boss_voices
            self.sounds.update(load_boss_voices(ROOT/'assets'/'audio'))
            from jumpingjack.fauna import SPECIES
            for kind in SPECIES:
                try:self.sounds['fauna_'+kind]=pg.mixer.Sound(str(ROOT/'assets'/'fauna'/f'{kind}.wav'))
                except (pg.error,OSError):pass
            from jumpingjack.royal_barrel import SECRET_PROPS
            for kind in SECRET_PROPS:
                try:self.sounds[kind+'_break']=pg.mixer.Sound(str(ROOT/'assets'/'audio'/f'{kind}-break-v1.wav'))
                except (pg.error,OSError):pass
            for variant in range(3):
                path=ROOT/'assets'/'audio'/f'pottery-break-{variant}.wav'
                try:self.sounds[f'pottery_{variant}']=pg.mixer.Sound(str(path))
                except (pg.error,OSError):pass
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
            for key,filename in (('shark_spool','shark-spool-v1.wav'),('shark_rush','shark-rush-v1.wav')):
                try:self.sounds[key]=pg.mixer.Sound(str(ROOT/'assets'/'audio'/filename))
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
            for effect in ('crocodile','pit','fire'):
                path=ROOT/'assets'/'audio'/f'jenny-{effect}-death-v1.ogg'
                try:
                    voice=pg.mixer.Sound(str(path))
                    self.jenny_voices[effect+'_death']=voice
                    if effect in ('pit','fire'):
                        self.jenny_voices['cave_'+effect+'_death']=pg.mixer.Sound(str(path.parent/'cave'/path.name))
                except (pg.error,OSError):pass
        except (pg.error,ImportError): pass

    def sound(self,name,x=None):
        if not self.timeline.mode and self.sound_on and name in self.sounds:
            source=self.solar.sound_pan if name=='solar' else x
            reverb=self.state=='play' and (self.level_id in (3,7) or self.in_sewers or self.in_crypt)
            bank=getattr(self,'cave_sounds',{}) if reverb else {}
            if name=='solar' and name in bank:
                from jumpingjack.cave_audio import ReverbSource
                source=ReverbSource(source)
            sound=bank[name] if name in bank else feedback_audio.variation(self.sounds,name)
            if self.character=='jenny' and name in self.jenny_voices:
                sound=self.jenny_voices[name]
                if name in bank:sound=self.jenny_voices.get('cave_'+name,sound)
            return self.spatial_audio.play(sound,source,self.hero.x)

    def update_sound_positions(self):
        self.update_waterfall_audio()
        self.update_boss_voice()
        self.spatial_audio.update(self.hero.x,self.sound_on)

    def apply_sound_volume(self):
        for bank in (self.sounds,getattr(self,'cave_sounds',{}),self.jenny_voices):
            for name,sound in bank.items():
                sound.set_volume(self.settings.sound_volume/100*ROBOT_EXPLOSION_GAINS.get(name,1.))

