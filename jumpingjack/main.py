"""Jumping Jack: Les sables d'Horus. Python 3.10+, pygame 2.6+."""
from __future__ import annotations
from jumpingjack.image_loading import load_image
import argparse
import gc
import math
import os
import random
import sys
import time
from uuid import uuid4
from collections import deque
from pathlib import Path
import pygame as pg
from jumpingjack.portability import desktop_size,sys_font
from jumpingjack.gpu_render import NativeCanvas, DesignCanvas, DESIGN, SCALE, draw,TEXT_CACHE_LIMIT
from jumpingjack.hero_animation import load_bank, HeroAnimator
from jumpingjack.crocodile import Crocodile,CrocodileSprites, create_crocodiles
from jumpingjack.hoplite import Hoplite,HopliteSprites
from jumpingjack.gamepad import Gamepads, PadSnapshot
from jumpingjack.time_control import Timeline
from jumpingjack.system_controls import SystemControls
from jumpingjack.image_loading import startup_images,start_image_prefetch,close_image_prefetch
from jumpingjack.input_bindings import Bindings
from jumpingjack.solar import SolarRay
from jumpingjack.sobek_game import SobekGame
from jumpingjack.sobek_art import SobekArt
from jumpingjack.ares_art import AresArt
from jumpingjack.lohengrin_art import LohengrinArt
from jumpingjack.m16_art import M16Art
from jumpingjack.pyroclaste_art import PyroclasteArt
from jumpingjack.rest import RestPose
from jumpingjack.energy import SolarEnergy
from jumpingjack.solar_gauge import SolarGauge
from jumpingjack.obelisk import Obelisk,ObeliskSprites,CHECKPOINT_X,GROUND_Y
from jumpingjack.plasma_fx import PlasmaEffect
from jumpingjack.platform_sprites import SacredPlatforms
from jumpingjack.spikes import SpikeSprites
from jumpingjack.vulture import Vulture,VultureSprites,SPAWNS as VULTURE_SPAWNS
from jumpingjack.crystal import SolarCrystals
from jumpingjack import temple_level
from jumpingjack import tower_level
from jumpingjack import greece_levels
from jumpingjack.greece_art import GreekWorldArt
from jumpingjack.bavaria_art import BavariaArt
from jumpingjack import bavaria_levels
from jumpingjack import new_york_levels
from jumpingjack.new_york_art import NewYorkArt
from jumpingjack import hollywood_levels
from jumpingjack.hollywood_art import HollywoodArt
from jumpingjack.campaign import CONFIGS,LAST_LEVEL,PLAYABLE_LEVELS
from jumpingjack.tower_art import TowerArt
from jumpingjack.desert_art import DesertArt
from jumpingjack.vase import VaseSprites
from jumpingjack.royal_barrel import RoyalBarrelSprites,create_obstacles
from jumpingjack.city_press import CityPressSprites
from jumpingjack.hollywood_bin import HollywoodBinSprites
from jumpingjack.temple_art import TempleArt
from jumpingjack.temple_exit import TempleExit,TempleExitSprites
from jumpingjack.hades_exit import TartarusExit
from jumpingjack.castle_exit import CastleExit,CastleExitSprites
from jumpingjack.city_exit import CityExit
from jumpingjack.cheat_codes import LEVELS as CHEAT_LEVELS
from jumpingjack.hero_death import HeroDeath,CrocodileDeathSprites
from jumpingjack.beetle_death import BeetleDeathSprites
from jumpingjack.blade_death import BladeDeathSprites
from jumpingjack.sword_death import SwordDeathSprites
from jumpingjack.laser_death import LaserDeathSprites
from jumpingjack.fire_death import FireDeathSprites
from jumpingjack.water_death import WaterDeathSprites
from jumpingjack.pit_death import PitDeathSprites
from jumpingjack.pit_darkness import PitDarkness,pit_regions
from jumpingjack.pit_rims import PitRims
from jumpingjack.scorpion import Scorpion,ScorpionSprites
from jumpingjack.gyrosphere import Gyrosphere,GyrosphereSprites
from jumpingjack.terrain import sand_height
from jumpingjack.settings import Settings
from jumpingjack.menu import StartMenu,PAGES as MENU_PAGES,LABELS
from jumpingjack.menu_music import MenuMusic
from jumpingjack.bezel import BezelArt
from jumpingjack.bezel_catalog import MODES as BEZEL_MODES,theme_for
from jumpingjack.screenshots import Screenshots
from jumpingjack.robot_explosions import load_sounds as load_robot_sounds,GAINS as ROBOT_EXPLOSION_GAINS
from jumpingjack.spatial_audio import SpatialAudio
from jumpingjack.menu_audio import load_sounds as load_menu_sounds
from jumpingjack.high_scores import HighScores,Initials
from jumpingjack.hotseat import HotSeat
from jumpingjack import about
from jumpingjack.balance import configure as configure_encounters
from jumpingjack.world_journey import WorldJourney
from jumpingjack.world_atlas import WorldAtlas
from jumpingjack.attract import AttractMode,NOTICE as ATTRACT_NOTICE
from jumpingjack.loading import LoadingScreen,LoadingCancelled
from jumpingjack.startup_intro import StartupIntro
from jumpingjack.contact_shadow import ContactShadow
from jumpingjack.localization import translate,CODES
from jumpingjack.savegame import SaveSlots,capture as capture_save,restore as restore_save
from jumpingjack.lives import STARTING_LIVES,load_life_symbol,game_over_tune,life_tune
from jumpingjack.resurrection import Resurrection,ResurrectionSprites
from jumpingjack.level_results import LevelResults,empty_stats
from jumpingjack import hud_layout as hud_layout
from jumpingjack.medallion import MedallionInventory,MedallionSprites,POSITION as FIRST_MEDALLION,tune as medallion_tune
from jumpingjack.beetle import BeetleSprites, BeetleMotion, SPAWNS
from jumpingjack.portable_data import GAME_DIR,DATA_DIR,migrate_legacy_data,open_frozen_log,write_crash_report
from jumpingjack.rendering import DisplayStatus, FramePacer, ParallaxLayer, configure_display, pixel

ROOT = GAME_DIR  # Dossier du jeu : assets/ et data/ y sont rangés.
W, H = 1920, 1080
VIEW_W, VIEW_H = DESIGN
STEP = 1 / 120
GOLD = (237, 194, 105)
COUNTER_GLYPHS='0123456789/'
INK = (23, 39, 46)


from jumpingjack.level_geometry import Platform,level,WORLD,EXIT_MARGIN,PLATFORM_WIDTHS # noqa: F401  (re-exported for tests and savegame)
from jumpingjack.hero_physics import Hero
from jumpingjack.hud import Hud
from jumpingjack.game_input import GameInput
from jumpingjack.game_update import GameUpdate
from jumpingjack.death_flow import HeroDeathFlow
from jumpingjack.scene_drawing import SceneDrawing


from jumpingjack.secret_cave import SecretCaveGame
from jumpingjack import secret_crypt
from jumpingjack.secret_hades import SecretHadesGame
from jumpingjack.secret_sewer import SecretSewerGame
from jumpingjack import sewer_levels
from jumpingjack.secret_zeus import SecretZeusGame


class Game(SecretHadesGame,SecretZeusGame,SecretCaveGame,SecretSewerGame,SobekGame,SystemControls,LevelResults,Hud,GameInput,GameUpdate,HeroDeathFlow,SceneDrawing):
    @startup_images
    def __init__(self, headless=False, fullscreen=None,settings_path=None,saves_path=None,highscores_path=None):
        self._closed=False
        if not headless and settings_path is None:migrate_legacy_data()
        self.settings_path=Path(settings_path) if settings_path is not None else (None if headless else DATA_DIR/'settings.json')
        self.settings=Settings.load(self.settings_path)
        self.bindings=Bindings(self.settings.controls)
        initial_settings_saved=True
        if self.settings_path is not None and getattr(self.settings,'_language_detected',False):
            initial_settings_saved=self.settings.save(self.settings_path)
        self.saves=SaveSlots(saves_path if saves_path is not None else (None if headless else DATA_DIR/'saves'))
        self.high_scores=HighScores(highscores_path if highscores_path is not None else (None if headless else DATA_DIR/'highscores.json'))
        self.run_id=uuid4().hex;self.run_score_handled=False;self.cheats=[]
        self.timeline=Timeline();self.time_assisted=False;self.assisted_runs=set()
        self.quick_operation=None;self.quick_return=None;self.keyboard_time_direction=0
        self.pending_world_intro=False
        self.score_origin='title';self.score_highlight=None;self.pending_high_score=None;self.initials=Initials()
        self.quit_requested=False
        self.screenshots=Screenshots(DATA_DIR/'captures')
        if headless:
            os.environ['SDL_VIDEODRIVER']='dummy'
            os.environ['SDL_AUDIODRIVER']='dummy'
        os.environ['SDL_RENDER_SCALE_QUALITY']='0'
        os.environ['SDL_RENDER_BATCHING']='1'
        pg.mixer.pre_init(44100,-16,2)
        try:
            pg.init()
            pg.display.set_caption("Jumping Jack — Les sables d'Horus")
            self.fullscreen = False
            self.display_flags=pg.RESIZABLE | (0 if headless else pg.SCALED)
            self.preferred_renderer='direct3d11' if os.name=='nt' and not headless and not os.environ.get('SDL_RENDER_DRIVER') else None
            self.desktop_size=desktop_size()
            self.presentation=DisplayStatus(desktop_bounds=(0,0,*self.desktop_size))
            initial_fullscreen=self.settings.fullscreen and not headless if fullscreen is None else fullscreen
            self.screen = self.create_display(initial_fullscreen)
            self.install_canvas()
            pg.mouse.set_visible(False)
            self.loading=LoadingScreen(enabled=not headless,language=self.settings.language)
            self.loading.minimum_interval=.05
            self.headless=headless
            self.loading_stage(0.,'Ouverture des cinq mondes…')
            start_image_prefetch()
            self.music_ready=False
            self.menu_music=MenuMusic(ROOT/'assets'/'audio'/'menu-the-lone-flyer.ogg',enabled=not headless)
            if self.settings.music:self.menu_music.start_loading(self.settings.music_volume/100)
            self.pacer=FramePacer()
            self.vsync_pending=False
            self.frame_intervals=deque(maxlen=240)
            self.submission_times=deque(maxlen=240)
            self.last_present=None
            self.diagnostic_time=-1.
            self.diagnostic_lines=()
            self.fonts = {}
            self.text_cache = {}
            self.rng = random.Random(17)
            self.time = 0.
            self.bg = None
            path = ROOT/'assets'/'egypt-panorama.png'
            if path.exists() and not (ROOT/'assets'/'parallax-far.png').exists():
                im = load_image(str(path)).convert()
                self.bg = pg.transform.smoothscale(im,(2160,720))
            self.sky = pg.Surface((VIEW_W,VIEW_H)).convert()
            for y in range(VIEW_H):
                t=y/VIEW_H
                draw.line(self.sky,(int(74+159*t),int(136+73*t),int(159+6*t)),(0,y),(VIEW_W,y))
            self.loading_stage(.05,'Préparation des décors…')
            self.bezel_art.load()
            self.native_canvas.preload(self.bezel_art.images.values())
            self.background_layers=self.load_background_layers()
            from jumpingjack.egypt_scenery import EgyptScenery
            self.egypt_scenery=EgyptScenery(ROOT/'assets',self.background_layers)
            self.loading_stage(.12,'Préparation : Gizeh…')
            self.desert_art=DesertArt.load(ROOT/'assets')
            self.loading_stage(.17,'Préparation de l’intérieur du temple…')
            self.temple_art=TempleArt.load(ROOT/'assets')
            from jumpingjack.secret_cave_art import SecretCaveArt
            self.secret_cave_art=SecretCaveArt.load(ROOT/'assets',self.temple_art.gate)
            self.crypt_art=secret_crypt.CryptArt(ROOT/'assets')
            from jumpingjack.secret_olympus_art import SecretOlympusArt
            self.secret_olympus_art=SecretOlympusArt.load(ROOT/'assets')
            from jumpingjack.hades_art import HadesArt
            self.hades_art=HadesArt.load(ROOT/'assets')
            from jumpingjack.secret_entry_art import SecretEntryArt
            self.secret_entry_art=SecretEntryArt(self.secret_cave_art.ground)
            self.tower_art=TowerArt.load(ROOT/'assets')
            self.loading_stage(.21,'Préparation : Athènes…')
            self.greece_art=GreekWorldArt(ROOT/'assets')
            self.loading_stage(.25,'Préparation : Neuschwanstein…')
            self.bavaria_art=BavariaArt.load(ROOT/'assets')
            self.loading_stage(.29,'Préparation : New York…')
            self.new_york_art=NewYorkArt.load(ROOT/'assets')
            self.loading_stage(.33,'Préparation : Hollywood…')
            self.hollywood_art=HollywoodArt.load(ROOT/'assets')
            from jumpingjack.malibu_art import MalibuArt
            self.malibu_art=MalibuArt(ROOT/'assets',self.hollywood_art)
            self.vase_sprites=VaseSprites.load(ROOT/'assets')
            self.barrel_sprites=RoyalBarrelSprites.load(ROOT/'assets')
            self.press_sprites=CityPressSprites.load(ROOT/'assets')
            self.bin_sprites=HollywoodBinSprites.load(ROOT/'assets')
            self.loading_stage(.35,'Assemblage du monde…')
            self.tiles = [self.make_tile(128,128,i) for i in range(4)]
            self.desert_sign=pg.transform.smoothscale(
                load_image(str(ROOT/'assets'/'desert-direction-sign-v1.png')).convert_alpha(),
                (pixel(111*SCALE),pixel(74*SCALE)))
            stone = ROOT/'assets'/'sandstone.png'
            if stone.exists():
                texture = pg.transform.smoothscale(load_image(str(stone)).convert(), (512,512))
                self.tiles = [texture.subsurface((i*128,0,128,128)).copy() for i in range(4)]
            self.haze=pg.Surface((VIEW_W,120),pg.SRCALPHA)
            for y in range(120):
                draw.line(self.haze,(234,198,139,int(28*y/120)),(0,y),(VIEW_W,y))
            self.hud_panel=pg.Surface((W,pixel(hud_layout.HEIGHT*SCALE)),pg.SRCALPHA).convert_alpha()
            self.help_panel=pg.Surface((1040,36),pg.SRCALPHA)
            self.help_panel.fill((12,28,36,190))
            self.title_shade=pg.Surface((VIEW_W,VIEW_H),pg.SRCALPHA)
            self.title_shade.fill((7,22,30,110))
            self.overlay_shade=pg.Surface((VIEW_W,VIEW_H),pg.SRCALPHA)
            self.overlay_shade.fill((8,23,32,205))
            self.diagnostic_panel=pg.Surface((900,112),pg.SRCALPHA)
            self.diagnostic_panel.fill((12,28,36,215))
            self.hero_sprites = self.load_hero()
            self.hero_shadow=ContactShadow()
            self.loading_stage(.40,'Préparation des animations du héros…')
            self.animation_bank=load_bank(ROOT/'assets')
            self.hero_animation=HeroAnimator()
            self.temple_exit_sprites=TempleExitSprites.load(ROOT/'assets')
            self.castle_exit_sprites=CastleExitSprites.load(ROOT/'assets')
            self.energy=SolarEnergy()
            self.solar_gauge=SolarGauge.load(ROOT/'assets')
            self.solar=SolarRay(PlasmaEffect.load(ROOT/'assets'))
            self.rest=RestPose()
            self.loading_stage(.52,'Préparation des crocodiles…')
            self.crocodile_sprites=CrocodileSprites.load(ROOT/'assets')
            self.sobek_art=SobekArt.load(ROOT/'assets')
            self.ares_art=AresArt.load(ROOT/'assets')
            from jumpingjack.zeus_art import ZeusArt
            self.zeus_art=ZeusArt.load(ROOT/'assets')
            from jumpingjack.hades_boss_art import HadesBossArt
            self.hades_boss_art=HadesBossArt(ROOT/'assets',self.hades_art,self.sobek_art,self.zeus_art)
            self.lohengrin_art=LohengrinArt.load(ROOT/'assets')
            self.m16_art=M16Art.load(ROOT/'assets')
            self.pyroclaste_art=PyroclasteArt.load(ROOT/'assets')
            self.hoplite_sprites=HopliteSprites.load(ROOT/'assets')
            self.knight_sprites=HopliteSprites.load(ROOT/'assets','bavaria-knight')
            self.city_guard_sprites=HopliteSprites.load(ROOT/'assets','new-york-guard')
            self.film_guard_sprites=HopliteSprites.load(ROOT/'assets','hollywood-guard')
            self.hero_death_sprites=CrocodileDeathSprites.load(ROOT/'assets')
            self.beetle_death_sprites=BeetleDeathSprites.load(ROOT/'assets')
            self.blade_death_sprites=BladeDeathSprites.load(ROOT/'assets')
            self.sword_death_sprites=SwordDeathSprites.load(ROOT/'assets')
            self.laser_death_sprites=LaserDeathSprites.load(ROOT/'assets')
            self.fire_death_sprites=FireDeathSprites.load(ROOT/'assets')
            self.water_death_sprites=WaterDeathSprites.load(ROOT/'assets')
            self.pit_death_sprites=PitDeathSprites.load(ROOT/'assets')
            self.pit_darkness=PitDarkness.load()
            self.pit_rims=PitRims.load(ROOT/'assets',level)
            from jumpingjack.sewer_art import SewerArt
            self.sewer_art=SewerArt(ROOT/'assets',self.new_york_art,Platform,self.pit_rims)
            self.loading_stage(.60,'Préparation des scarabées…')
            self.beetle_sprites=BeetleSprites.load(ROOT/'assets')
            self.scorpion_sprites=ScorpionSprites.load(ROOT/'assets')
            self.gyrosphere_sprites=GyrosphereSprites.load(ROOT/'assets')
            self.loading_stage(.65,'Préparation des plateformes et des pièges…')
            self.obelisk_sprites=ObeliskSprites(ROOT/'assets'/'solar-obelisk-v1.png')
            self.platform_sprites=SacredPlatforms(ROOT/'assets'/'sacred-platforms-v1.png',PLATFORM_WIDTHS)
            self.spike_sprites=SpikeSprites(ROOT/'assets'/'platform-spike-v1.png',PLATFORM_WIDTHS)
            self.loading_stage(.71,'Préparation des gardiens solaires…')
            self.vulture_sprites=VultureSprites.load(ROOT/'assets')
            self.loading_stage(.76,'Préparation des cristaux et des médaillons…')
            self.crystal_sprites=SolarCrystals(ROOT/'assets'/'solar-crystal-v1.png')
            self.medallion_sprites=MedallionSprites(ROOT/'assets'/'ra-medallion-v1.png')
            self.medallions=MedallionInventory()
            self.lives=STARTING_LIVES
            self.hotseat=None
            self.level_id=1
            self.cycle=1
            # Sewer progress must exist before any first frame, even with --play.
            self.sewer_stage=0;self.sewer_medals=[]
            self.life_symbol=load_life_symbol(ROOT/'assets'/'hero-atlas-v2.png')
            self.life_symbol_empty=self.life_symbol.copy()
            self.life_symbol_empty.fill((85,102,120,130),special_flags=pg.BLEND_RGBA_MULT)
            self.resurrection_sprites=ResurrectionSprites(self.life_symbol,ROOT/'assets'/'life-symbol-hd-v1.png')
            self.loading_stage(.81,'Préparation des menus et des sons…')
            self.menu=StartMenu(ROOT/'assets')
            from jumpingjack.origin_story import StoryScreens
            self.story_art=StoryScreens(ROOT/'assets')
            self.world_atlas=WorldAtlas(ROOT/'assets')
            self.world_atlas.prepare(self.settings.language)
            self.world_journey=WorldJourney()
            self.menu.save_failed=not initial_settings_saved
            self.sound_on = self.settings.sound
            self.sounds = {}
            self.make_sounds()
            self.spatial_audio=SpatialAudio(VIEW_W/2)
            self.apply_sound_volume()
            self.gamepads = Gamepads()
            self.gamepads.bindings=self.bindings
            self.gamepads.rumble_enabled=self.settings.rumble
            self.pad = PadSnapshot()
            self.state = 'title'
            self.attract=AttractMode(self)
            self.controller_lost=False
            self.mouse_last_motion=None
            pg.mouse.set_visible(False)
            self.show_stats=False
            self.show_fps=self.settings.show_fps
            self.fps_count=0;self.fps_updated=-1.
            self.score=0
            self.run_totals=dict(shards=0,elapsed=0.,deaths=0)
            from jumpingjack.level_results import empty_world_stats
            self.world_totals=empty_world_stats()
            from jumpingjack.level_results import empty_cycle_stats
            self.cycle_totals=empty_cycle_stats()
            self.reset()
            self.loading_stage(.86,'Transfert des textures vers le rendu…')
            self.preload_textures()
            self.loading_stage(.96,'Préchauffage du rendu et des animations…')
            self.prepare_rendering()
            gc.collect()  # Finish allocations from asset preparation before play.
            self.loading_stage(.99,'Préparation de l’introduction…')
            self.startup_intro=StartupIntro(ROOT/'assets'/'intro',self.native_canvas,
                                            self.settings.language,enabled=not headless)
            self.loading_stage(1.,'Prêt pour l’aventure')
            self.loading.release(self.native_canvas)
            self.music_ready=True
            self.sync_menu_music()
        except LoadingCancelled:raise
        except BaseException:
            self.close()
            raise

    def loading_stage(self,progress,label):
        try:self.loading.show(self.native_canvas,self.screen,progress,label)
        except LoadingCancelled:
            self.close()
            raise

    def install_canvas(self):
        if not hasattr(self,'bezel_art'):
            theme=theme_for(self.settings.bezel,getattr(self,'level_id',1),getattr(self,'state','title'))
            self.bezel_art=BezelArt(ROOT/'assets'/'bezels',themes=(theme,))
        try:
            self.native_canvas=NativeCanvas(self.sdl_window if self.presentation.accelerated else None)
        except pg.error:
            self.native_canvas=NativeCanvas()
        self.canvas=DesignCanvas(self.native_canvas)
        self.native_canvas.bezel_art=self.bezel_art
        self.native_canvas.preload(self.bezel_art.images.values())
        self.sync_bezel()

    def sync_bezel(self):
        self.native_canvas.bezel_theme=theme_for(self.settings.bezel,getattr(self,'level_id',1),getattr(self,'state','title'))

    def set_bezel(self,mode):
        if mode not in BEZEL_MODES:return
        self.settings.bezel=mode
        self.sync_bezel();self.save_settings()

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
            self.cache_text('Entrée, Start ou A pour une nouvelle partie',18)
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

    def capture(self):return self.native_canvas.capture()

    def close(self):
        close_image_prefetch()
        if getattr(self,'_closed',False):return
        self._closed=True
        canvas=getattr(self,'native_canvas',None)
        if getattr(self,'startup_intro',None) is not None:self.startup_intro.close(canvas)
        if getattr(self,'attract',None) is not None:self.attract.wake()
        if hasattr(self,'spatial_audio'):self.spatial_audio.stop()
        if hasattr(self,'screenshots'):self.screenshots.close()
        if hasattr(self,'menu'):self.menu.end_volume_drag(self)
        if hasattr(self,'menu_music'):self.menu_music.close()
        if not getattr(self,'headless',True):self.wait_for_key_release()
        if canvas is not None:canvas.release()
        if hasattr(self,'gamepads'):self.gamepads.close()
        if pg.display.get_init():pg.mouse.set_visible(True)
        if pg.get_init():pg.quit()

    def wait_for_key_release(self,timeout=3.,clock=time.perf_counter,sleep=time.sleep):
        """Keep the window until held keys are released. Closing it while
        Enter (Quitter, maintenir) is still down hands the keyboard focus, and the
        key's auto-repeat, to the console that started the game."""
        if not pg.display.get_init():return
        deadline=clock()+timeout
        try:
            while clock()<deadline:
                pg.event.pump()
                if not any(pg.key.get_pressed()):break
                sleep(.01)
            pg.event.clear()
        except pg.error:pass

    def create_display(self, fullscreen):
        """Rebuild the SDL window without retaining a previous SCALED renderer."""
        restore_canvas=hasattr(self,'native_canvas')
        if restore_canvas:self.native_canvas.release()
        modes=[]
        if self.display_flags & pg.SCALED:
            if self.preferred_renderer:modes.append((True,self.preferred_renderer))
            modes.append((True,None))
        modes.append((False,None))
        for scaled,driver in modes:
            # set_mode alone can retain the old SDL renderer on Windows.
            pg.display.quit()
            pg.display.init()
            pg.display.set_caption("Jumping Jack — Les sables d'Horus")
            previous_driver=os.environ.get('SDL_RENDER_DRIVER')
            flags=pg.FULLSCREEN if fullscreen else pg.RESIZABLE
            size=self.desktop_size if fullscreen and not scaled else (W,H)
            if scaled:flags |= pg.SCALED
            if driver:os.environ['SDL_RENDER_DRIVER']=driver
            try:
                screen=pg.display.set_mode(size,flags,vsync=1 if scaled and getattr(self.settings,'vsync',True) else 0)
                from pygame._sdl2.video import Window
                # SDL events borrow this Python object: keep it alive for the window.
                self.sdl_window=Window.from_display_module()
            except pg.error:
                continue
            finally:
                if driver:
                    if previous_driver is None:os.environ.pop('SDL_RENDER_DRIVER',None)
                    else:os.environ['SDL_RENDER_DRIVER']=previous_driver
            self.display_flags=pg.RESIZABLE | (pg.SCALED if scaled else 0)
            self.fullscreen=fullscreen
            self.refresh_display_status()
            if restore_canvas:
                self.install_canvas()
                self.preload_textures()
                self.prepare_rendering()
            return screen
        raise pg.error('Impossible de créer la fenêtre du jeu')

    def toggle_fullscreen(self):
        target=not self.fullscreen
        try:
            # Keep the current accelerated renderer and its vsync settings.
            switched=pg.display.toggle_fullscreen()
        except pg.error:
            switched=False
        if switched:
            self.screen=pg.display.get_surface()
            self.fullscreen=target
            self.refresh_display_status()
        else:
            try:
                self.screen=self.create_display(target)
            except pg.error:
                # An unsupported fullscreen mode must leave a playable window.
                self.screen=self.create_display(False)
        self.acc=0.
        self.pending_jump=False
        self.pending_drop=False
        if hasattr(self,'menu'):self.save_settings()

    def refresh_display_status(self):
        self.presentation=configure_display((W,H),self.sdl_window.id,vsync=getattr(self.settings,'vsync',True))
        if self.presentation.vsync==bool(getattr(self.settings,'vsync',True)):self.vsync_pending=False
        if hasattr(self,'pacer'):self.pacer.reset()
        if hasattr(self,'frame_intervals'):self.frame_intervals.clear()
        self.last_present=None
        self.diagnostic_time=-1.

    def output_size(self):
        """Visible window or desktop size, then the SDL surface as a last resort."""
        if self.fullscreen:
            bounds=getattr(self.presentation,'desktop_bounds',None)
            if bounds and bounds[2]>0 and bounds[3]>0:return int(bounds[2]),int(bounds[3])
            if self.desktop_size[0]>0 and self.desktop_size[1]>0:return tuple(self.desktop_size)
        window=getattr(self,'sdl_window',None)
        if window is not None:
            try:
                size=tuple(window.size)
                if size[0]>0 and size[1]>0:return int(size[0]),int(size[1])
            except (AttributeError,TypeError,pg.error,ValueError):pass
        try:
            size=tuple(pg.display.get_window_size())
            if size[0]>0 and size[1]>0:return int(size[0]),int(size[1])
        except (AttributeError,TypeError,pg.error,ValueError):pass
        surface=getattr(self,'screen',None) or pg.display.get_surface()
        if surface is not None:return surface.get_size()
        return (W,H)

    def toggle_vsync(self):
        self.settings.vsync=not self.settings.vsync
        self.vsync_pending=False
        self.refresh_display_status()
        if self.presentation.vsync==self.settings.vsync:
            self.save_settings();return
        try:
            self.screen=self.create_display(self.fullscreen)
        except pg.error:
            self.vsync_pending=True
        else:
            if self.settings.vsync and not self.presentation.vsync:self.vsync_pending=False
        self.acc=0.
        self.save_settings()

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

    def new_game(self,players=1):
        self.quick_operation=None;self.quick_return=None;self.keyboard_time_direction=0
        self.timeline.set_mode(self,0)
        self.timeline=Timeline();self.time_assisted=False
        self.world_journey.cancel()
        self.pending_world_intro=False
        self.hotseat=None
        self.run_id=uuid4().hex;self.run_score_handled=False;self.pending_high_score=None
        self.cheats=[]
        self.secret_cave=None;self.secret_olympus=None;self.secret_zeus=None;self.secret_hades=None;self.secret_crypt=None
        self.secret_malibu=None
        self.sewer_stage=0;self.sewer_medals=[]
        self.cycle=1
        self.score=0
        self.run_totals=dict(shards=0,elapsed=0.,deaths=0)
        from jumpingjack.level_results import empty_world_stats
        self.world_totals=empty_world_stats()
        from jumpingjack.level_results import empty_cycle_stats
        self.cycle_totals=empty_cycle_stats()
        self.lives=STARTING_LIVES
        self.medallions=MedallionInventory()
        self.level_id=1
        self.reset()
        if players==2:
            first=capture_save(self,session=False)
            self.new_game()
            second=capture_save(self,session=False)
            self.hotseat=HotSeat();self.hotseat.runs=[first,second]
            restore_save(self,first,restore_session=False)

    def start_players(self,players):
        self.new_game(players)
        self.pending_world_intro=True
        if players==2:self.enter_menu('handoff')
        else:self.resume_from_menu()

    def start_level(self,level_id,preserve_energy=False):
        if level_id not in PLAYABLE_LEVELS:raise ValueError(f'Niveau inconnu : {level_id}')
        if (level_id-1)//4!=(self.level_id-1)//4:
            from jumpingjack.level_results import empty_world_stats
            self.world_totals=empty_world_stats()
        self.level_id=level_id
        self.secret_cave=None;self.secret_olympus=None;self.secret_zeus=None;self.secret_hades=None;self.secret_crypt=None
        self.secret_malibu=None
        self.sewer_stage=0;self.sewer_medals=[]
        self.reset(preserve_energy=preserve_energy)

    def continue_or_restart(self):
        if self.state=='travel':return
        if self.state=='win' and self.in_sewers:
            self.continue_sewer();return
        if self.state=='win' and self.in_hades:
            self.continue_hades();return
        if self.state=='win' and self.boss_pending():
            self.enter_sobek()
            self.resume_from_menu();self.sound('menu_confirm')
            return
        if self.state=='win' and self.level_id==LAST_LEVEL:
            if not self.cycle_finale:
                self.show_cycle_finale();return
            self.bank_run_stats()
            self.cycle+=1
            from jumpingjack.level_results import empty_cycle_stats
            self.cycle_totals=empty_cycle_stats()
            self.medallions.claimed_levels.clear()
            self.start_level(1,preserve_energy=True)
            self.pending_world_intro=True
            self.resume_from_menu()
            self.sound('menu_confirm')
            return
        if self.state=='game_over':
            if not self.cheats and not self.time_assisted and not self.run_score_handled and self.high_scores.qualifies(self.score,self.run_id):
                self.score_origin=self.state
                self.pending_high_score=dict(score=self.score,level=self.level_id,outcome=self.state,run_id=self.run_id)
                self.initials=Initials();self.menu.selected['initials']=0
                self.enter_menu('initials');self.menu_sound('confirm');return
            self.run_score_handled=True
            if self.hotseat is not None:
                self.hotseat.next_turn(self,finished=True)
                return
        if self.state=='win' and self.level_id<LAST_LEVEL:
            if self.level_id%4==0:
                source=(self.level_id-1)//4
                self.world_journey.begin(source,source+1)
                self.state='travel';self.acc=0.
                self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
                self.gamepads.stop_rumble();self.spatial_audio.stop()
                self.sync_menu_music();self.menu_sound('confirm')
                return
            self.bank_run_stats()
            self.start_level(self.level_id+1,preserve_energy=True)
            self.resume_from_menu()
        else:self.resume_from_menu(new_game=True)
        self.sound('menu_confirm')

    def finish_world_journey(self):
        if not self.world_journey.active or self.state!='travel':return
        level=self.world_journey.target*4+1
        if level not in PLAYABLE_LEVELS:return
        lost=self.controller_lost and not self.pad.connected
        introducing=self.world_journey.introducing
        self.world_journey.cancel()
        if not introducing:
            self.bank_run_stats()
            self.start_level(level,preserve_energy=True)
        self.resume_from_menu()
        if lost:
            self.menu.selected['pause']=0;self.enter_menu('pause');self.controller_lost=True

    def bank_run_stats(self, *, include_malibu=True):
        summary=self.level_summary(include_malibu=include_malibu)
        self.run_totals['shards']+=summary['shards'] if self.secret_state else len(self.taken)
        self.run_totals['elapsed']+=summary['elapsed']
        self.run_totals['deaths']+=summary['deaths']
        for key,value in summary.items():
            self.world_totals[key]+=value;self.cycle_totals[key]+=value

    def restart_level(self):
        if self.in_sewers:
            self.bank_run_stats()
            self.reset()
            return
        if self.in_secret_zeus or (self.in_hades and self.sobek is not None):
            self.reset_sobek_attempt();self.sobek.hp=self.sobek.max_hp;self.sobek.phase=1
            self.sobek.change('intro');return
        if self.in_secret_excursion:
            self.bank_secret_attempt();self.reset();return
        # A boulevard restart leaves the parked visit pending for the level results.
        self.bank_run_stats(include_malibu=False)
        self.reset()

    def reset(self,preserve_energy=False):
        self.timeline.clear(self)
        self.malibu_fade=0.
        self.sobek=None
        self.sobek_platforms=[]
        self.spatial_audio.stop()
        self.menu.hold.cancel()
        self.last_menu_move=-1000.
        self.victory_started=None
        self.victory_lives=0
        self.victory_lives_sounded=0
        self.level_score=0
        self.level_bonus_awarded=False
        self.level_stats=empty_stats()
        self.menu.results_boss=False
        self.cycle_finale=False;self.menu.results_cycle=False
        self.gamepads.stop_rumble()
        if not preserve_energy:self.energy.reset()
        self.solar.reset()
        self.rest.reset()
        self.wake_blocked=False
        self.dead_beetles=set()
        from jumpingjack import secret_cave_level
        config=self.secret_config if self.in_secret_excursion else CONFIGS.get(self.level_id)
        self.world_length=config.LENGTH if config else WORLD
        self.world_height=self.tower_config.HEIGHT if self.tower_config is not None else VIEW_H
        self.beetle_spawns=config.BEETLES if config else SPAWNS
        self.vulture_spawns=config.VULTURES if config else VULTURE_SPAWNS
        self.medallion_anchor=config.MEDALLION if config else FIRST_MEDALLION
        self.beetle_motions=[BeetleMotion(i,spawns=self.beetle_spawns) for i in range(len(self.beetle_spawns))]
        self.vultures=[Vulture(i,self.vulture_spawns) for i in range(len(self.vulture_spawns))]
        self.scorpions=([Scorpion(i,config.SCORPIONS) for i in range(len(config.SCORPIONS))] if self.in_secret_cave else
                        [Scorpion(i,tower_level.SCORPIONS) for i in range(3)] if self.level_id==4 else
                        [Scorpion(i) for i in range(len(temple_level.SCORPIONS))] if self.level_id==3 else
                        [Scorpion(i,config.SCORPIONS) for i in range(len(config.SCORPIONS))] if self.level_id>=5 else [])
        self.laser_bolts=[]
        gyro_spawns=getattr(config,'GYROSPHERES',())
        self.gyrospheres=[Gyrosphere(i,gyro_spawns) for i in range(len(gyro_spawns))]
        self.beetle_deaths=[]
        self.temple_exit=CastleExit() if self.level_id==10 else CityExit() if self.level_id==14 else TempleExit()
        if self.in_hades and self.tower_config is not None:self.temple_exit=TartarusExit()
        self.hero_death=HeroDeath()
        self.resurrection=Resurrection()
        self.vases=create_obstacles(self.level_id,config)
        self.platforms,self.gems=config.build(Platform) if self.in_secret_excursion else level(self.level_id)
        if self.secret_entry_sealed:self.platforms.append(secret_cave_level.entry_cover(Platform))
        if self.level_id==8 and self.secret_olympus is not None and not self.in_secret_olympus and not self.in_hades:self.seal_olympus_entry()
        self.pit_regions=pit_regions(self.platforms,self.level_id)
        self.taken=set()
        self.hero=(Hero(*tower_level.START) if self.level_id==4 else
                   Hero(*config.START) if self.level_id>=5 or self.in_secret_cave else
                   Hero(160,sand_height(160)) if self.level_id==2 else Hero())
        self.hero.grounded=True
        self.hero_animation.reset()
        self.crocodiles=[Crocodile(*spawn) for spawn in config.CROCODILES] if config else create_crocodiles()
        self.hoplites=[Hoplite(*spawn) for spawn in getattr(config,'HOPLITES',())]
        if self.in_crypt:self.restore_crypt_items()
        self.cam=self.prev_cam=0.
        if self.in_malibu:
            self.hero.face=-1
            self.cam=self.prev_cam=self.world_length-VIEW_W
        self.cam_y=self.prev_cam_y=self.world_height-VIEW_H if self.tower_config is not None else 0.
        if self.in_sewers and self.tower_config is not None:
            self.cam_y=self.prev_cam_y=self.tower_config.camera_target(self.hero.y)
        # Every level entrance is the initial checkpoint, before any obelisk.
        self.checkpoint=(self.hero.x,self.hero.y)
        self.check_index=0
        points=config.CHECKPOINTS if config else (CHECKPOINT_X,)
        self.obelisks=([Obelisk(x,y) for x,y in points] if self.level_id>=4 else
                       [Obelisk(x,sand_height(x) if self.level_id==2 else GROUND_Y) for x in points])
        self.obelisk=self.obelisks[0] if self.obelisks else None
        self.deaths=0
        self.elapsed=0.
        self.previous_elapsed=0.
        self.invuln=0.
        self.particles=[]
        self.notice=0.
        self.extra_life_notice=0.
        self.acc=0.
        self.pending_jump=False
        self.pending_drop=False
        self.pending_fire=False
        self.pending_activity=False
        self.crouch_fire=False
        self.menu_gameplay_blocked=False
        configure_encounters(self)

    def font(self,size,serif=False):
        key=(size,serif)
        if key not in self.fonts:
            self.fonts[key]=sys_font(pixel(size*SCALE),serif)
        return self.fonts[key]

    def cache_text(self,txt,size=20,color=(246,236,210),serif=False,outlined=False):
        if hasattr(self,'bindings'):txt=self.bindings.hint(txt,self.settings.language)
        txt=translate(txt,self.settings.language)
        key=(txt,size,color,serif)+(('outlined',) if outlined else ())
        cached=self.text_cache.pop(key,None)
        if cached is not None:
            # Least recently used eviction: a HUD text drawn every frame stays resident.
            self.text_cache[key]=cached;return cached
        if key not in self.text_cache:
            if len(self.text_cache)>=TEXT_CACHE_LIMIT:self.text_cache.pop(next(iter(self.text_cache)))
            if outlined:
                base=self.cache_text(txt,size,color,serif)
                image=pg.Surface((base.get_width()+6,base.get_height()+6),pg.SRCALPHA).convert_alpha()
                shade=base.copy();shade.fill((6,12,18,200),special_flags=pg.BLEND_RGBA_MULT)
                image.blit(shade,(5,6))
                for dx,dy in ((-1,-1),(0,-1),(1,-1),(-1,0),(1,0),(-1,1),(0,1),(1,1)):
                    image.blit(shade,(3+dx,3+dy))
                image.blit(base,(3,3));self.text_cache[key]=image
            else:self.text_cache[key]=self.font(size,serif).render(txt,True,color).convert_alpha()
        return self.text_cache[key]

    def text(self,txt,pos,size=20,color=(246,236,210),serif=False,center=False,max_width=None,outlined=False):
        s=self.cache_text(txt,size,color,serif,outlined=outlined)
        if outlined:
            w,h=s.get_width()-6,s.get_height()-6
            factor=min(1.,max_width*SCALE/w) if max_width is not None and w else 1.
            width,height=max(1,pixel(w*factor)),max(1,pixel(h*factor));pad=pixel(3*factor)
            x,y=self.canvas.point(pos)
            if center:x-=width//2;y-=height//2
            self.native_canvas.blit(s,(x-pad,y-pad,width+pad*2,height+pad*2))
            return
        if max_width is not None and s.get_width()>max_width*SCALE:
            width=pixel(max_width*SCALE);height=max(1,round(s.get_height()*width/s.get_width()))
            x,y=self.canvas.point(pos)
            if center:x-=width//2;y-=height//2
            self.native_canvas.blit(s,(x,y,width,height))
            return
        self.canvas.blit_native(s,pos,'center' if center else 'topleft')

    def set_language(self,language):
        if language not in CODES:return
        if self.settings.language==language:return
        for image in self.text_cache.values():self.native_canvas.textures.pop(id(image),None)
        self.text_cache.clear();self.settings.language=language
        self.prepare_rendering();self.save_settings()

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
        paused_menu=(attract_music or self.state in ('pause','save','overwrite','win','game_over','initials','handoff','matchover','travel') or
                     self.state=='help' and self.menu.help_origin=='pause' or
                     self.state=='highscores' and self.score_origin in ('win','game_over') or
                     self.state in ('settings','controls','languages','bezels','load','load_confirm') and self.menu.origin=='pause')
        if self.music_ready:self.menu_music.update(self.settings.music and (attract_music or self.state in MENU_PAGES or self.state in ('win','game_over','travel')),
                                                  volume=self.settings.music_volume/100*(.7 if paused_menu else 1.))

    def adjust_volume(self,kind,direction):
        self.set_volume(kind,getattr(self.settings,kind+'_volume')+direction*10)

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
        if page in ('pause','title'):self.menu.origin=page
        self.menu.end_volume_drag(self)
        self.gamepads.stop_rumble()
        self.state=page;self.acc=0.
        self.sync_menu_music()
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
        self.menu.enter(page,wait_for_release=bool(self.pad.menu_axis or (self.pad.axis if self.pad.menu_horizontal is None else self.pad.menu_horizontal)))
        self.controller_lost=False
        if page in ('save','load'):self.menu.refresh_slots(self)
        if page in ('highscores','initials'):self.menu.prepare_scores(self)

    def update_cursor(self,now,moved=False):
        if self.state not in (*MENU_PAGES,'win'):self.mouse_last_motion=None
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
        if kind=='move':
            if self.time-getattr(self,'last_menu_move',-1000.)<.035:return
            self.last_menu_move=self.time
        self.sound('menu_'+kind)

    def leave_score_page(self):
        if self.state=='initials':self.run_score_handled=True;self.pending_high_score=None
        if self.score_origin in ('win','game_over'):
            self.state=self.score_origin;self.sync_menu_music()
        else:self.enter_menu('title')

    def submit_high_score(self):
        if self.cheats or self.time_assisted:
            self.pending_high_score=None;self.run_score_handled=True;self.leave_score_page();return
        if self.pending_high_score is None:return
        try:
            stored=self.high_scores.submit(self.initials.text,**self.pending_high_score)
        except (OSError,ValueError):
            self.menu.message='Impossible d’enregistrer le score. Réessayez.'
            self.cache_text(self.menu.message,16,GOLD);self.menu_sound('denied');return
        self.score_highlight=self.run_id if stored else None
        self.run_score_handled=True;self.pending_high_score=None
        self.enter_menu('highscores');self.menu_sound('confirm')

    def initials_action(self,action):
        if action=='submit':self.submit_high_score();return
        if action=='next':
            if self.initials.index==2:self.submit_high_score();return
            self.initials.index+=1
        elif action=='back':
            if self.initials.index==0:self.leave_score_page();self.menu_sound('back');return
            self.initials.index-=1
        else:self.initials.step(horizontal={'left':-1,'right':1}.get(action,0),vertical={'up':-1,'down':1}.get(action,0))
        self.menu_sound('move')

    def menu_action(self,action,source=None,confirmed=False):
        if self.state=='win':return self.results_action(action)
        if self.state not in MENU_PAGES:return
        page=self.state
        if page=='initials':
            if action=='activate':
                if self.menu.selected[page]==0:self.initials_action('submit')
                else:self.leave_score_page();self.menu_sound('back')
            elif action=='back':self.leave_score_page();self.menu_sound('back')
            else:self.initials_action(action)
            return
        if action=='back' and page=='title':
            self.menu.hold.cancel();self.menu.selected['title']=len(self.menu.rectangles('title'))-1;self.menu_sound('move');return
        if action=='activate' and self.menu.needs_hold(page) and not confirmed:
            self.menu.hold.begin(page,self.menu.selected[page],source or ('keyboard',pg.K_RETURN));return
        if action!='activate':self.menu.hold.cancel()
        before=(self.menu.selected[page],vars(self.settings).copy(),self.fullscreen,self.show_fps,self.sound_on,self.gamepads.rumble_enabled)
        result=self._menu_action(action)
        if result is False:self.menu_sound('denied')
        elif action=='back':self.menu_sound('back')
        elif action=='activate':self.menu_sound('confirm')
        elif before!=(self.menu.selected[page],vars(self.settings).copy(),self.fullscreen,self.show_fps,self.sound_on,self.gamepads.rumble_enabled):
            self.menu_sound('move')

    def _menu_action(self,action):
        page=self.state
        if page not in MENU_PAGES:return
        if self.quick_operation and page in ('overwrite','load_confirm'):
            if action=='back':return self.finish_quick_action(cancel=True)
            if action=='activate':return self.finish_quick_action(cancel=self.menu.selected[page]!=0)
        if page=='controls':self.menu.controls.action(self,action);return
        if action in ('up','down'):
            self.menu.move(page,-1 if action=='up' else 1);return
        if action=='back':
            if page=='help':self.enter_menu(self.menu.help_origin)
            elif page in ('players','matchover','about'):self.enter_menu('title')
            elif page=='handoff':return
            elif page=='highscores':self.leave_score_page()
            elif page=='controls':self.enter_menu('settings')
            elif page=='settings':self.enter_menu(self.menu.origin)
            elif page=='save':self.enter_menu('win')
            elif page=='load':self.enter_menu(self.menu.origin)
            elif page=='overwrite':self.enter_menu('save')
            elif page=='languages':self.enter_menu('settings')
            elif page=='bezels':self.enter_menu('settings')
            elif page=='pause':self.resume_from_menu()
            else:self.quit_requested=True
            return
        index=self.menu.selected[page]
        if page=='pause' and action=='activate':
            label=LABELS[page][index]
            if label=='Reprendre':self.resume_from_menu()
            elif label=='Configuration':self.menu.origin=page;self.enter_menu('settings')
            elif label=='Charger une partie':self.enter_menu('load')
            elif label=='Recommencer':self.resume_from_menu(new_game=True)
            elif label=='Menu principal':self.menu.selected['title']=0;self.enter_menu('title')
            elif label=='Aide':self.menu.help_origin=page;self.enter_menu('help')
            else:self.quit_requested=True
            return
        if page=='help':
            if action in ('left','right'):
                self.menu.help_tab=(self.menu.help_tab+(-1 if action=='left' else 1))%len(self.menu.help_tabs)
                self.menu.selected['help']=self.menu.help_tab
            elif action=='activate':
                if index==len(self.menu.help_tabs):self.enter_menu(self.menu.help_origin)
                else:self.menu.help_tab=index
            return
        if page=='about':
            if action=='activate':
                if index==2:self.enter_menu('title')
                else:
                    try:opened=about.open_link(index)
                    except OSError:opened=False
                    if not opened:
                        self.menu.message='Impossible d’ouvrir le navigateur.'
                        return False
                    self.menu.message=''
            return
        if page in ('players','handoff','matchover'):
            if action!='activate':return
            if page=='players':
                if index==2:self.enter_menu('title')
                else:self.start_players(index+1)
            elif page=='handoff':self.resume_from_menu()
            else:self.enter_menu('title')
            return
        if page=='bezels':
            if action=='activate':
                if index==len(BEZEL_MODES):self.enter_menu('settings')
                else:self.set_bezel(BEZEL_MODES[index])
            elif action in ('left','right'):
                offset=-1 if action=='left' else 1
                self.set_bezel(BEZEL_MODES[(BEZEL_MODES.index(self.settings.bezel)+offset)%len(BEZEL_MODES)])
                self.menu.selected['bezels']=BEZEL_MODES.index(self.settings.bezel)
            return
        if page=='languages':
            if action in ('left','right') and index<len(CODES):self.menu.selected[page]=index^1
            elif action=='activate':
                if index==len(CODES):self.enter_menu('settings')
                else:self.set_language(CODES[index])
            return
        if page in ('save','load','overwrite'):
            if action!='activate':return
            if page=='overwrite':
                if index==0:return self.save_slot(self.menu.slot_index)
                else:self.enter_menu('save')
            elif index==5:self.enter_menu('win' if page=='save' else self.menu.origin)
            elif page=='save':
                self.menu.slot_index=index
                if self.menu.slots[index].status!='empty':
                    self.menu.selected['overwrite']=1;self.enter_menu('overwrite')
                else:return self.save_slot(index)
            elif self.menu.origin=='pause' and self.menu.slots[index].status=='ready':
                self.quick_operation='quick_load';self.quick_return='load'
                self.menu.slot_index=index;self.menu.selected['load_confirm']=1
                self.enter_menu('load_confirm')
            else:return self.load_slot(index)
            return
        if page=='settings':
            if index==0:self.toggle_fullscreen()
            elif index==1:self.toggle_vsync()
            elif index==2:
                if action=='activate':self.toggle_sound()
                else:self.adjust_volume('sound',-1 if action=='left' else 1)
            elif index==3:
                self.gamepads.rumble_enabled=not self.gamepads.rumble_enabled
                if not self.gamepads.rumble_enabled:self.gamepads.stop_rumble()
                self.save_settings()
            elif index==4:
                self.show_fps=not self.show_fps;self.save_settings()
            elif action=='activate' and index==5:self.enter_menu('controls')
            elif action=='activate' and index==6:
                self.menu.selected['languages']=CODES.index(self.settings.language);self.enter_menu('languages')
            elif action in ('left','right') and index==6:
                offset=-1 if action=='left' else 1
                self.set_language(CODES[(CODES.index(self.settings.language)+offset)%len(CODES)])
            elif index==7:
                if action=='activate':self.toggle_music()
                else:self.adjust_volume('music',-1 if action=='left' else 1)
            elif action=='activate' and index==8:
                self.menu.selected['bezels']=BEZEL_MODES.index(self.settings.bezel);self.enter_menu('bezels')
            elif action in ('left','right') and index==8:
                offset=-1 if action=='left' else 1
                self.set_bezel(BEZEL_MODES[(BEZEL_MODES.index(self.settings.bezel)+offset)%len(BEZEL_MODES)])
            elif action=='activate' and index==9:self.enter_menu(self.menu.origin)
        elif action=='activate':
            if page=='title' and index==4:
                self.menu.help_origin=page;self.menu.selected['help']=self.menu.help_tab;self.enter_menu('help')
            elif page=='highscores':self.leave_score_page()
            elif page=='controls':self.enter_menu('settings')
            elif index==0:
                if page=='title':self.enter_menu('players')
                else:self.resume_from_menu()
            elif index==1:
                self.menu.origin=page;self.enter_menu('settings')
            elif index==2:self.enter_menu('load')
            elif page=='title' and index==3:
                self.score_origin='title';self.score_highlight=None;self.enter_menu('highscores')
            elif page=='title' and index==5:
                self.menu.selected['about']=2;self.enter_menu('about')
            else:self.quit_requested=True

    def save_slot(self,index):
        if not self.can_save():return False
        try:self.saves.write(index,capture_save(self))
        except (OSError,ValueError,TypeError):
            self.enter_menu('save');self.menu.message='Échec de la sauvegarde. La case précédente est conservée.'
            return False
        else:
            self.settings.quick_slot=index;self.save_settings()
            self.menu.refresh_slots(self)
            self.menu.selected['win']=0;self.finish_results_reveal()
            self.enter_menu('win');self.menu.message=f'Partie sauvegardée dans l’emplacement {index+1}.'
            return True

    def load_slot(self,index):
        slot=self.saves.read(index)
        if slot.status!='ready':
            self.menu.refresh_slots(self)
            self.menu.message='Cette case est vide ou ne peut pas être chargée.'
            return False
        try:restore_save(self,slot.data)
        except (ValueError,TypeError,KeyError):
            self.menu.message='Impossible de charger cette sauvegarde.'
            return False
        self.pending_world_intro=False
        self.settings.quick_slot=index
        self.save_settings()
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
        return f'{shards} éclats solaires   ·   {elapsed//60:02}:{elapsed%60:02}   ·   {deaths} morts'

    def draw_game_over(self):
        self.canvas.blit(self.overlay_shade,(0,0))
        self.text('GAME OVER',(VIEW_W/2+3,243),88,(25,13,12),True,True,max_width=VIEW_W-100)
        self.text('GAME OVER',(VIEW_W/2,240),88,(247,154,70),True,True,max_width=VIEW_W-100)
        self.text('Vous avez perdu toutes vos vies.',(VIEW_W/2,330),24,center=True)
        self.text(f'{translate("Niveau",self.settings.language)} {self.level_id:02}',(VIEW_W/2,379),18,GOLD,center=True)
        self.text(self.game_over_results(),
                  (VIEW_W/2,420),22,center=True,max_width=VIEW_W-100)
        self.text(f'SCORE  {self.score:,}'.replace(',',' '),(VIEW_W/2,461),24,GOLD,center=True,max_width=VIEW_W-100)
        self.text('Entrée, Start ou A pour continuer' if self.hotseat is not None else 'Entrée, Start ou A pour une nouvelle partie',(VIEW_W/2,505),18,center=True,max_width=VIEW_W-100)

    def overlay(self,title,sub,helptext,subtitle_y=365):
        self.canvas.blit(self.overlay_shade,(0,0))
        self.text(title,(VIEW_W/2,280),44,GOLD,True,True,max_width=VIEW_W-100)
        self.text(sub,(VIEW_W/2,subtitle_y),24,center=True,max_width=VIEW_W-100)
        self.text(helptext,(VIEW_W/2,605),18,center=True,max_width=VIEW_W-100)



def create_game(*args,**kwargs):
    try:return Game(*args,**kwargs)
    except LoadingCancelled:raise
    except BaseException:
        if pg.get_init():pg.quit()
        raise


def run_cli(argv=None):
    open_frozen_log()
    try:_run_cli(argv)
    except (SystemExit,KeyboardInterrupt):raise
    except BaseException as error:
        write_crash_report(error)
        raise


def _run_cli(argv=None):
    ap=argparse.ArgumentParser(prog='jumpingjack');ap.add_argument('--headless',action='store_true');ap.add_argument('--frames',type=int,default=0);ap.add_argument('--screenshot');ap.add_argument('--play',action='store_true');ap.add_argument('--windowed',action='store_true')
    ap.add_argument('--level',type=int,choices=PLAYABLE_LEVELS,default=1)
    args=ap.parse_args(argv)
    try:game=create_game(args.headless,fullscreen=False if args.windowed or args.headless else None)
    except LoadingCancelled:sys.exit(0)
    if args.level!=1:game.start_level(args.level)
    if args.play:game.state='play'
    try:game.run(args.frames,args.screenshot)
    finally:game.close()


if __name__=='__main__':run_cli()
