"""Jumping Jack: Les sables d'Horus. Python 3.10+, pygame 2.6+."""
from __future__ import annotations
from jumpingjack.image_loading import load_image
import argparse
import gc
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
from jumpingjack.hero_animation import load_bank, load_jenny, HeroAnimator
from jumpingjack.jenny_death import JennyDeaths
from jumpingjack.crocodile import Crocodile,CrocodileSprites, create_crocodiles
from jumpingjack.hoplite import Hoplite
from jumpingjack.gamepad import Gamepads, PadSnapshot
from jumpingjack.time_control import Timeline
from jumpingjack.system_controls import SystemControls
from jumpingjack.image_loading import startup_images,start_image_prefetch,close_image_prefetch
from jumpingjack.input_bindings import Bindings
from jumpingjack.solar import SolarRay
from jumpingjack.sobek_game import SobekGame
from jumpingjack.boss_voices import BossVoice
from jumpingjack.sobek_art import SobekArt
from jumpingjack.rest import RestPose
from jumpingjack.energy import SolarEnergy
from jumpingjack.solar_gauge import SolarGauge
from jumpingjack.obelisk import Obelisk,ObeliskSprites,CHECKPOINT_X,GROUND_Y
from jumpingjack.plasma_fx import PlasmaEffect
from jumpingjack.platform_sprites import SacredPlatforms
from jumpingjack.spikes import SpikeSprites
from jumpingjack.vulture import Vulture,VultureSprites,SPAWNS as VULTURE_SPAWNS
from jumpingjack.crystal import SolarCrystals
from jumpingjack.fauna import FaunaSprites,residents
from jumpingjack import temple_level
from jumpingjack import tower_level
from jumpingjack.campaign import CONFIGS,LAST_LEVEL,PLAYABLE_LEVELS
from jumpingjack.royal_barrel import create_obstacles
from jumpingjack.temple_exit import TempleExit,TempleExitSprites
from jumpingjack.hades_exit import TartarusExit
from jumpingjack.castle_exit import CastleExit,CastleExitSprites
from jumpingjack.city_exit import CityExit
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
from jumpingjack.gyrosphere import create_gyrospheres,GyrosphereSprites
from jumpingjack.shark import Shark,SharkSprites,spawns as shark_spawns_for
from jumpingjack.terrain import sand_height
from jumpingjack.settings import Settings
from jumpingjack.menu import StartMenu,PAGES as MENU_PAGES # noqa: F401  (re-exported for tools/verify_menu_music.py)
from jumpingjack.menu_music import MenuMusic
from jumpingjack.bezel import BezelArt
from jumpingjack.bezel_catalog import MODES as BEZEL_MODES,theme_for
from jumpingjack.screenshots import Screenshots
from jumpingjack.spatial_audio import SpatialAudio
from jumpingjack.high_scores import HighScores,Initials
from jumpingjack.best_times import BestTimes
from jumpingjack.hotseat import HotSeat
from jumpingjack.balance import configure as configure_encounters
from jumpingjack.world_journey import WorldJourney
from jumpingjack.world_atlas import WorldAtlas
from jumpingjack.attract import AttractMode
from jumpingjack.loading import LoadingScreen,LoadingCancelled
from jumpingjack.startup_intro import StartupIntro
from jumpingjack.contact_shadow import ContactShadow
from jumpingjack.achievements import Achievements
from jumpingjack.localization import translate,CODES
from jumpingjack.savegame import SaveSlots,capture as capture_save,restore as restore_save
from jumpingjack.lives import STARTING_LIVES,load_life_symbol
from jumpingjack.resurrection import Resurrection,ResurrectionSprites
from jumpingjack.level_results import LevelResults,empty_stats
from jumpingjack import hud_layout as hud_layout
from jumpingjack.medallion import MedallionInventory,MedallionSprites,POSITION as FIRST_MEDALLION
from jumpingjack.beetle import BeetleSprites, BeetleMotion, SPAWNS
from jumpingjack.portable_data import GAME_DIR,DATA_DIR,migrate_legacy_data,open_frozen_log,write_crash_report
from jumpingjack.rendering import DisplayStatus, FramePacer, RESOLUTIONS, configure_display, pixel, resolution_name

ROOT = GAME_DIR  # Dossier du jeu : assets/ et data/ y sont rangés.
W, H = 1920, 1080
VIEW_W, VIEW_H = DESIGN
STEP = 1 / 120
GOLD = (237, 194, 105)
INK = (23, 39, 46)


from jumpingjack.level_geometry import Platform,level,WORLD,EXIT_MARGIN,PLATFORM_WIDTHS # noqa: F401  (re-exported for tests and savegame)
from jumpingjack.hero_physics import Hero
from jumpingjack.hud import Hud
from jumpingjack.game_input import GameInput
from jumpingjack.pad_prompts import render_prompt
from jumpingjack.game_update import GameUpdate
from jumpingjack.death_flow import HeroDeathFlow
from jumpingjack.scene_drawing import SceneDrawing
from jumpingjack.menu_flow import MenuFlow
from jumpingjack.asset_loading import AssetLoading
from jumpingjack.world_assets import BY_KEY,world_for_level
from jumpingjack.world_loader import WorldLoader


from jumpingjack.secret_cave import SecretCaveGame
from jumpingjack.secret_hades import SecretHadesGame
from jumpingjack.secret_sewer import SecretSewerGame
from jumpingjack.secret_zeus import SecretZeusGame


class Game(SecretHadesGame,SecretZeusGame,SecretCaveGame,SecretSewerGame,SobekGame,BossVoice,SystemControls,LevelResults,Hud,GameInput,GameUpdate,HeroDeathFlow,SceneDrawing,MenuFlow,AssetLoading):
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
        scores=self.high_scores.path
        self.best_times=BestTimes(scores.with_name('best-times.json') if scores else None)
        self.run_id=uuid4().hex;self.run_score_handled=False;self.cheats=[]
        self.timeline=Timeline();self.time_assisted=False;self.assisted_runs=set()
        self.quick_operation=None;self.quick_return=None;self.keyboard_time_direction=0
        self.pending_world_intro=False
        self.score_origin='title';self.score_highlight=None;self.pending_high_score=None;self.initials=Initials()
        # Initials of the player of this run (None for old saves and command-line runs).
        self.player=None;self.initials_mode='score';self.new_players=1;self.new_names=[]
        self.character=self.settings.last_character;self.new_characters=[];self.new_difficulties=['normal','normal']
        self.achievements=Achievements()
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
            self.present_times=deque(maxlen=240)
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
            self.loading_stage(.08,'Assemblage du monde…')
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
            self.diagnostic_panel=pg.Surface((510,238),pg.SRCALPHA)
            self.diagnostic_panel.fill((12,28,36,215))
            self.hero_sprites = self.load_hero()
            self.hero_shadow=ContactShadow()
            self.loading_stage(.12,'Préparation des animations du héros…')
            self.character_banks={'jack':load_bank(ROOT/'assets'),'jenny':load_jenny(ROOT/'assets')}
            self.hero_animation=HeroAnimator()
            self.energy=SolarEnergy()
            self.solar_gauge=SolarGauge.load(ROOT/'assets')
            self.solar=SolarRay(PlasmaEffect.load(ROOT/'assets'))
            self.rest=RestPose()
            self.loading_stage(.20,'Préparation des crocodiles…')
            self.crocodile_sprites=CrocodileSprites.load(ROOT/'assets')
            # Shared core: Hades reuses Sobek's fireballs and effects.
            self.sobek_art=SobekArt.load(ROOT/'assets')
            # Shared core: the level exit is played in every world (castle exit: Bavaria and New York).
            self.temple_exit_sprites=TempleExitSprites.load(ROOT/'assets')
            self.castle_exit_sprites=CastleExitSprites.load(ROOT/'assets')
            self.jenny_temple=TempleExitSprites(ROOT/'assets',self.character_banks['jenny'])
            self.jenny_castle=CastleExitSprites(ROOT/'assets',self.character_banks['jenny'])
            self.hero_death_sprites=CrocodileDeathSprites.load(ROOT/'assets')
            self.beetle_death_sprites=BeetleDeathSprites.load(ROOT/'assets')
            self.blade_death_sprites=BladeDeathSprites.load(ROOT/'assets')
            self.sword_death_sprites=SwordDeathSprites.load(ROOT/'assets')
            self.laser_death_sprites=LaserDeathSprites.load(ROOT/'assets')
            self.fire_death_sprites=FireDeathSprites.load(ROOT/'assets')
            self.water_death_sprites=WaterDeathSprites.load(ROOT/'assets')
            self.pit_death_sprites=PitDeathSprites.load(ROOT/'assets')
            self.jenny_deaths=JennyDeaths.load(ROOT/'assets')
            self.pit_darkness=PitDarkness.load()
            self.pit_rims=PitRims.load(ROOT/'assets',level)
            self.loading_stage(.26,'Préparation des scarabées…')
            self.beetle_sprites=BeetleSprites.load(ROOT/'assets')
            self.scorpion_sprites=ScorpionSprites.load(ROOT/'assets')
            self.gyrosphere_sprites=GyrosphereSprites.load(ROOT/'assets')
            # Shared core: sharks fly over Malibu and, from cycle 2, Greece.
            self.shark_sprites=SharkSprites.load(ROOT/'assets')
            self.loading_stage(.29,'Préparation des plateformes et des pièges…')
            self.obelisk_sprites=ObeliskSprites(ROOT/'assets'/'solar-obelisk-v1.png')
            self.platform_sprites=SacredPlatforms(ROOT/'assets'/'sacred-platforms-v1.png',PLATFORM_WIDTHS)
            self.spike_sprites=SpikeSprites(ROOT/'assets'/'platform-spike-v1.png',PLATFORM_WIDTHS)
            self.loading_stage(.31,'Préparation des gardiens solaires…')
            self.vulture_sprites=VultureSprites.load(ROOT/'assets')
            self.loading_stage(.33,'Préparation des cristaux et des médaillons…')
            self.crystal_sprites=SolarCrystals(ROOT/'assets'/'solar-crystal-v1.png')
            self.fauna_sprites=FaunaSprites(ROOT/'assets')
            self.medallion_sprites=MedallionSprites(ROOT/'assets'/'ra-medallion-v1.png')
            # Startup loads the shared core and Egypt only. Other worlds are
            # prepared behind level results, the map journey or the menus.
            self.loaded_worlds=set();self.headless_assets=headless;self.demo_world='egypt'
            self.pending_uploads=[];self.world_loading_screen=None
            self.world_loader=WorldLoader(self,ROOT/'assets')
            self.loading_stage(.40,BY_KEY['egypt'].label)
            self.load_world('egypt')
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
            self.input_device=None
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

    def capture(self):return self.native_canvas.capture()

    def close(self):
        close_image_prefetch()
        if getattr(self,'_closed',False):return
        self._closed=True
        canvas=getattr(self,'native_canvas',None)
        if getattr(self,'startup_intro',None) is not None:self.startup_intro.close(canvas)
        if getattr(self,'attract',None) is not None:self.attract.wake()
        # Another game instance may already have closed the shared SDL mixer.
        if hasattr(self,'spatial_audio') and pg.mixer.get_init():self.spatial_audio.stop()
        if hasattr(self,'screenshots'):self.screenshots.close()
        if hasattr(self,'menu'):self.menu.end_volume_drag(self)
        if hasattr(self,'menu_music'):self.menu_music.close()
        if not getattr(self,'headless',True):self.wait_for_key_release()
        loader=self.__dict__.get('world_loader')
        if loader is not None:loader.cancel()
        if getattr(self,'duo',None) is not None:self.duo.close()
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
            size=self.window_resolution() if not fullscreen else (W,H) if scaled else self.desktop_size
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
            self.fit_window()
            if restore_canvas:
                self.install_canvas()
                self.preload_textures()
                self.prepare_rendering()
            return screen
        raise pg.error('Impossible de créer la fenêtre du jeu')

    def window_resolutions(self):
        """Offered window sizes that fit on the desktop, smallest first."""
        # The offline driver reports an arbitrary desktop: keep the full picture.
        if pg.display.get_driver()=='dummy':return RESOLUTIONS
        fitting=tuple(size for size in RESOLUTIONS if size[0]<=self.desktop_size[0] and size[1]<=self.desktop_size[1])
        return fitting or RESOLUTIONS[:1]

    def window_resolution(self):
        """The chosen window size, or the largest that fits when the desktop is smaller."""
        available=self.window_resolutions()
        return next((size for size in available if resolution_name(size)==self.settings.resolution),available[-1])

    def fit_window(self):
        """Give the window the chosen size: SCALED may open it at a multiple."""
        size=self.window_resolution()
        if self.fullscreen or pg.display.get_driver()=='dummy' or tuple(self.sdl_window.size)==size:return
        from pygame._sdl2.video import WINDOWPOS_CENTERED
        self.sdl_window.restore()
        self.sdl_window.size=size
        self.sdl_window.position=WINDOWPOS_CENTERED

    def step_resolution(self,offset):
        """Next or previous window size. Fullscreen always uses the whole screen."""
        available=self.window_resolutions()
        if self.fullscreen or len(available)<2:return False
        size=available[(available.index(self.window_resolution())+offset)%len(available)]
        self.settings.resolution=resolution_name(size)
        # The GPU canvas follows its window; a software one needs a new surface.
        if self.native_canvas.gpu:self.fit_window()
        else:self.screen=self.create_display(False)
        self.acc=0.
        self.save_settings()
        return True

    def toggle_fullscreen(self):
        target=not self.fullscreen
        # A reduced software surface would stay small in fullscreen: rebuild it.
        reduced=not self.native_canvas.gpu and self.window_resolution()!=(W,H)
        try:
            # Keep the current accelerated renderer and its vsync settings.
            switched=not reduced and pg.display.toggle_fullscreen()
        except pg.error:
            switched=False
        if switched:
            self.screen=pg.display.get_surface()
            self.fullscreen=target
            self.refresh_display_status()
            self.fit_window()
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
        if hasattr(self,'frame_intervals'):
            self.frame_intervals.clear();self.submission_times.clear();self.present_times.clear()
            self.fps_updated=-1.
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

    @property
    def animation_bank(self):
        return self.character_banks[self.character]

    @property
    def difficulty(self):return self.energy.difficulty

    def new_game(self,players=1,names=None,characters=None,difficulties=None):
        if difficulties is None:
            difficulties=self.hotseat.difficulties.copy() if players==2 and self.hotseat else [self.difficulty,'normal']
        self.energy.difficulty=difficulties[0]
        # Without names (restart from pause or Game Over), the same players play again.
        if characters is None:
            characters=['jack','jack']
            if names is None:
                characters=self.hotseat.characters.copy() if self.hotseat else [self.character,'jack']
        self.character=characters[0]
        self.achievements=Achievements()
        names=list(names) if names is not None else self.player_names()
        names=(names+[None,None])[:players]
        self.quick_operation=None;self.quick_return=None;self.keyboard_time_direction=0
        self.timeline.set_mode(self,0)
        self.timeline=Timeline();self.time_assisted=False
        self.world_journey.cancel()
        self.pending_world_intro=False
        self.hotseat=None;self.player=names[0]
        self.run_id=uuid4().hex;self.run_score_handled=False;self.pending_high_score=None
        self.cheats=[]
        self.secret_cave=None;self.secret_olympus=None;self.secret_zeus=None;self.secret_hades=None;self.secret_crypt=None
        self.secret_malibu=None
        self.sewer_stage=0;self.sewer_medals=[]
        self.cycle=2 if self.difficulty=='veteran' else 1
        self.score=0
        self.run_totals=dict(shards=0,elapsed=0.,deaths=0)
        from jumpingjack.level_results import empty_world_stats
        self.world_totals=empty_world_stats()
        from jumpingjack.level_results import empty_cycle_stats
        self.cycle_totals=empty_cycle_stats()
        self.lives={'novice':5,'normal':STARTING_LIVES,'veteran':1}[self.difficulty]
        self.medallions=MedallionInventory()
        self.level_id=1
        # The caller usually starts another level right away (codes, saves):
        # entering Egypt here could free the world that level needs.
        self.reset(enter=False)
        if players==2:
            first=capture_save(self,session=False)
            self.new_game(names=names[1:],characters=characters[1:],difficulties=difficulties[1:])
            second=capture_save(self,session=False)
            self.hotseat=HotSeat();self.hotseat.runs=[first,second];self.hotseat.names=names
            self.hotseat.characters=list(characters)
            self.hotseat.difficulties=list(difficulties)
            restore_save(self,first,restore_session=False)

    def start_players(self,players,names=None,characters=None,difficulties=None):
        self.new_game(players,names,characters,difficulties);self.enter_world(world_for_level(self.level_id))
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
        if self.state=='win' and self.secret_victory=='zeus':
            self.secret_victory=None;self.menu.results_boss=False
            self.victory_started=None;self.new_record=False
            self.resume_from_menu();self.sound('menu_confirm');return
        if self.state=='win' and self.in_hades:
            self.continue_hades();return
        if self.state=='win' and self.boss_pending():
            self.enter_sobek()
            # A late arrival has already seen their level recap. If the partner
            # cleared this arena, continue directly to the journey or finale.
            if not (getattr(self,'duo_player',False) and self.sobek.state=='done' and self.sobek.rewarded):
                self.resume_from_menu();self.sound('menu_confirm')
                return
        if self.state=='win' and self.level_id==LAST_LEVEL:
            if not self.cycle_finale:
                self.show_cycle_finale();return
            self.bank_run_stats()
            self.cycle+=1
            self.achievements.levels=self.achievements.deaths=0
            from jumpingjack.level_results import empty_cycle_stats
            self.cycle_totals=empty_cycle_stats()
            self.medallions.claimed_levels=set()
            self.start_level(1,preserve_energy=True)
            self.pending_world_intro=True
            self.resume_from_menu()
            self.sound('menu_confirm')
            return
        if self.state=='game_over':
            if not self.cheats and not self.time_assisted and not self.run_score_handled and self.high_scores.qualifies(self.score,self.run_id,self.difficulty):
                self.claim_high_score(self.state);return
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
            self.cycle_totals[key]+=value
            if key=='elapsed':
                # The world time trial excludes side trips and sewer stages.
                value=0. if self.in_secret_excursion else max(0.,self.elapsed-self.timer_offset)
            self.world_totals[key]+=value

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

    def reset(self,preserve_energy=False,enter=True):
        self.achievements.enter(self)
        # A level only ever starts with its world's lot ready (and the others freed).
        if enter:self.enter_world(world_for_level(self.level_id))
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
        self.gyrospheres=create_gyrospheres(config)
        shark_spawns=shark_spawns_for(config,self.cycle)
        self.sharks=[Shark(i,shark_spawns) for i in range(len(shark_spawns))]
        self.beetle_deaths=[]
        self.temple_exit=CastleExit() if self.level_id==10 else CityExit() if self.level_id==14 else TempleExit()
        if self.in_hades and self.tower_config is not None:self.temple_exit=TartarusExit()
        self.hero_death=HeroDeath()
        self.resurrection=Resurrection()
        self.vases=create_obstacles(self.level_id,config)
        self.secret_prop_kind=getattr(config,'PROP_KIND',None)
        self.platforms,self.gems=config.build(Platform) if self.in_secret_excursion else level(self.level_id)
        self.fauna=residents(self.level_id,self.in_secret_excursion,self.in_malibu,self.platforms,
                             sewer_stage=self.sewer_stage)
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
        self.timer_offset=0.
        self.new_record=False
        self.secret_victory=None
        self.secret_duration=0.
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

    def cache_text(self,txt,size=20,color=(246,236,210),serif=False,outlined=False,translated=False):
        # translated=True: txt is already in the player's language (e.g. a wrapped line).
        if not translated:
            if hasattr(self,'bindings'):txt=self.bindings.hint(txt,self.settings.language,self.hint_device(),icons=True)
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
            else:self.text_cache[key]=render_prompt(self.font(size,serif),txt,color).convert_alpha()
        return self.text_cache[key]

    def hint_device(self):
        """The device whose controls the footers name: the last one used, else a connected pad."""
        device=getattr(self,'input_device',None)
        if device=='pad' or device is None and getattr(getattr(self,'pad',None),'connected',False):return 'pad'
        return 'keyboard'

    def text(self,txt,pos,size=20,color=(246,236,210),serif=False,center=False,max_width=None,outlined=False,translated=False):
        s=self.cache_text(txt,size,color,serif,outlined=outlined,translated=translated)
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
    if getattr(sys,'frozen',False) and not args.headless:
        from jumpingjack.portable_data import FreezeMonitor
        game.freeze_monitor=FreezeMonitor()
    try:game.run(args.frames,args.screenshot)
    finally:
        if getattr(game,'freeze_monitor',None):game.freeze_monitor.close()
        game.close()


if __name__=='__main__':run_cli()
