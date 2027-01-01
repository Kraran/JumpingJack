"""Simultaneous local campaign. One run per hero, one population per location."""
import copy
import random
import time

import pygame as pg

from jumpingjack.cheat_codes import invincible
from jumpingjack.game_input import STEP
from jumpingjack.gpu_render import DESIGN, FULL_HD, SCALE, draw
from jumpingjack.menu_confirmation import HoldConfirmation
from jumpingjack.spatial_audio import SpatialAudio
from jumpingjack.time_control import Timeline
from jumpingjack.world_assets import BY_KEY, world_for_level

WIDTH, HEIGHT = DESIGN
POPULATION = (
    'taken', 'dead_beetles', 'beetle_motions', 'beetle_deaths', 'vultures',
    'crocodiles', 'scorpions', 'laser_bolts', 'gyrospheres', 'sharks',
    'hoplites', 'vases', 'fauna',
)
KEYS = (
    {'left': (pg.K_q, pg.K_a), 'right': (pg.K_d,), 'jump': (pg.K_z, pg.K_w),
     'down': (pg.K_s,), 'fire': (pg.K_e,)},
    {'left': (pg.K_LEFT,), 'right': (pg.K_RIGHT,), 'jump': (pg.K_UP,),
     'down': (pg.K_DOWN,), 'fire': (pg.K_RCTRL, pg.K_LCTRL, pg.K_KP0)},
)


def location(p):
    area = 'main'
    if p.sobek is not None:
        area = p.sobek.save_key
    elif p.in_sewers:
        area = ('sewer', p.sewer_stage)
    elif p.in_hades:
        area = ('hades', p.secret_hades['stage'])
    elif p.in_secret_excursion:
        area = p.secret_key
    return p.cycle, p.level_id, area


def together(a, b):
    return (a.state == b.state == 'play' and location(a) == location(b)
            and abs(a.hero.x-b.hero.x) <= WIDTH * .75
            and abs(a.hero.y-b.hero.y) <= HEIGHT * .75)


def can_play(p):
    return p.state == 'play' and not (p.hero_death.active or p.resurrection.active
                                     or p.temple_exit.active or p.malibu_fade < 0)


def make_player(host, character, difficulty):
    # Same ownership model as attract scenes. Only the host loads/unloads art.
    p = copy.copy(host)
    p.asset_owner = host
    p.duo = None
    p.duo_player = True
    p.enter_world = host.load_world
    p.menu = copy.copy(host.menu)
    p.menu.selected = host.menu.selected.copy()
    p.menu.hold = HoldConfirmation()
    p.timeline = Timeline()
    p.rng = random.Random()
    p.spatial_audio = SpatialAudio()
    p.spatial_audio.gain = host.spatial_audio.gain
    p.world_journey = type(host.world_journey)()
    p.energy = type(host.energy)()
    p.solar = type(host.solar)(host.solar.effect)
    p.rest = type(host.rest)()
    p.hero_animation = type(host.hero_animation)()
    p.new_game(names=[character.upper()], characters=[character], difficulties=[difficulty])
    p.time_assisted = True
    p.state = 'play'
    return p


class Duo:
    def __init__(self, host, difficulty='normal', *, loading=False, friendly_fire=None):
        self.friendly_fire = difficulty != 'novice' if friendly_fire is None else friendly_fire
        self.page = None
        self.message = ''
        self.archive = {}
        self.host = host
        if not loading:
            host.enter_world(world_for_level(1))
        self.players = [make_player(host, name, difficulty) for name in ('jack', 'jenny')]
        a, b = self.players
        b.hero.x = b.hero.px = a.hero.x + 64
        for i, p in enumerate(self.players):
            p.spatial_audio.channels = p.spatial_audio.channels[i::2]
        self.rooms = {}
        self.clocks = {}
        self.claims = {}
        self.secret_claims = {}
        self.acc = 0.
        self.paused = self.leave = False
        self.last = [set(), set()]
        self.worlds = set()
        self.pending = [set(), set()]
        self.buffer = None
        self.autosave_pending = False
        for player in self.players:
            player.duo = self
        if not loading:
            self.bind()

    def bind(self):
        for p in self.players:
            key = location(p)
            if getattr(p, 'room_token', None) == (key, p.hero):
                continue
            p.room_token = key, p.hero
            p.medallions.claimed_levels = self.claims.setdefault(p.cycle, set())
            if p.in_secret_excursion:
                # Hadès and the sewers each number their medals across stages.
                group = 'sewer' if p.in_sewers else p.secret_key
                medals = self.secret_claims.setdefault((*key[:2], group), [])
                if p.in_sewers:
                    p.sewer_medals = medals
                else:
                    p.secret_state['collected'] = medals
            fields = ('sobek',) if p.sobek is not None else POPULATION
            if key not in self.rooms:
                if key in self.archive:
                    from jumpingjack.duo_save import apply_room
                    apply_room(p, self.archive.pop(key))
                self.rooms[key] = {field: getattr(p, field) for field in fields}
            else:
                p.__dict__.update(self.rooms[key])
        worlds = {world_for_level(p.level_id) for p in self.players}
        if worlds != self.worlds:
            for world in self.worlds - worlds:
                for p in self.players:
                    for name in BY_KEY[world].attributes:
                        p.__dict__.pop(name, None)
            self.host.release_worlds(worlds)
            self.worlds = worlds
        oldest = min(((p.cycle, p.level_id) for p in self.players if p.state != 'game_over'), default=None)
        if oldest:
            for room in list(self.archive):
                if room[:2] < oldest:
                    del self.archive[room]
                    self.clocks.pop(room, None)
            for room in list(self.rooms):
                if room[:2] < oldest:
                    del self.rooms[room]
                    self.clocks.pop(room, None)

    def arena(self, player, encounter):
        """Join the existing encounter before playing any entrance effects."""
        key = player.cycle, player.level_id, encounter.save_key
        if key in self.rooms:
            return self.rooms[key]['sobek'], False
        fresh = key not in self.archive
        boss = (encounter(player.rng.randrange(1, 0xffffffff)) if fresh else
                encounter.from_document(self.archive.pop(key)['boss']))
        self.rooms[key] = {'sobek': boss}
        return boss, fresh

    @property
    def over(self):
        return all(p.state == 'game_over' for p in self.players)

    @classmethod
    def from_save(cls, host, data):
        from jumpingjack.duo_save import restore_duo
        duo = cls(host, data['difficulty'], loading=True)
        # Ignore the controller button still held from selecting this slot.
        pads = list(getattr(host.gamepads, 'individual', {}).values())[:2]
        duo.last = [set()]*(2-len(pads)) + [set(actions) for actions in pads]
        restore_duo(duo, data)
        return duo

    def flush_autosave(self):
        if not self.autosave_pending:
            return
        self.autosave_pending = False
        if not self.over:
            self.host.autosave()

    def save_slot(self, index):
        from jumpingjack.duo_save import capture_duo
        from jumpingjack.localization import fill
        from jumpingjack.savegame import SLOT_COUNT
        if self.over or type(index) is not int or not 0 <= index < SLOT_COUNT:
            return False
        game = self.host
        try:
            game.saves.write(index, capture_duo(self))
        except (OSError, ValueError, TypeError):
            game.menu.message = 'Échec de la sauvegarde. La case précédente est conservée.'
            self.page = 'save'
            return False
        game.settings.quick_slot = index
        game.save_settings()
        game.menu.refresh_slots(game)
        self.page = None
        self.message = fill('Partie sauvegardée dans l’emplacement {slot}.', game.settings.language, slot=index+1)
        return True

    def key(self, key):
        menu = self.host.menu
        if self.page:
            if key in (pg.K_UP, pg.K_DOWN):
                menu.move(self.page, 1 if key == pg.K_DOWN else -1)
            elif key == pg.K_ESCAPE:
                self.page = 'save' if self.page == 'overwrite' else None
            elif key in (pg.K_RETURN, pg.K_SPACE, pg.K_KP_ENTER):
                index = menu.selected[self.page]
                if self.page == 'overwrite':
                    if index == 0:
                        self.save_slot(menu.slot_index)
                    else:
                        self.page = 'save'
                elif index >= len(menu.rectangles('save'))-1:
                    self.page = None
                elif menu.slots[index].status != 'empty':
                    menu.slot_index = index
                    menu.selected['overwrite'] = 1
                    self.page = 'overwrite'
                else:
                    self.save_slot(index)
            return
        if not self.over and (key == pg.K_F5 or self.paused and key in (pg.K_e, pg.K_LCTRL, pg.K_RCTRL, pg.K_KP0)):
            self.paused = True
            self.page = 'save'
            menu.selected['save'] = self.host.settings.quick_slot
            self.message = menu.message = ''
            menu.refresh_slots(self.host)
            return
        if key == pg.K_ESCAPE:
            self.paused = not self.paused
            self.message = ''
        elif key == pg.K_RETURN and (self.paused or self.over):
            self.leave = True
        elif not self.paused:
            for i, mapping in enumerate(KEYS):
                self.pending[i].update(action for action, codes in mapping.items() if key in codes)

    def resolve_friendly_fire(self):
        a, b = self.players
        if not (can_play(a) and can_play(b) and location(a) == location(b)):
            return
        hits = []
        for shooter, target in ((a, b), (b, a)):
            if not shooter.solar.emitting or target.invuln > 0 or invincible(target.cheats):
                continue
            beam = shooter.solar.bounds(shooter.hero, shooter.ray_obstacles())
            if beam.colliderect(target.hero.rect):
                hits.append((target, (shooter.hero.x, beam.centery)))
        # Both beams can land on the same simulation tick.
        for target, source in hits:
            target.kill_hero(fire=source)

    def step(self, controls):
        a, b = self.players
        self.bind()
        active = [p for p in self.players if can_play(p)]
        shared = len(active) == 2 and location(a) == location(b)
        live_rooms = {location(p) for p in active}
        for key in live_rooms:
            self.clocks[key] = self.clocks.get(key, 0.) + STEP
        for i, p in enumerate(self.players):
            if p.state != 'play':
                continue
            p.room_time = self.clocks.get(location(p), p.elapsed)
            p.partner_advancing = p not in active and location(p) in live_rooms
            p.companion = b if shared and p is a else None
            p.follow_world = shared and p is b
            p.world_rate = .5 if shared else 1.
            held, pressed = controls[i], self.pending[i]
            down = 'down' in held
            drop = 'drop' in pressed or (down and 'jump' in pressed)
            p.update(STEP, int('right' in held)-int('left' in held),
                     'jump' in held or 'glide' in held, 'jump' in pressed or drop,
                     drop, 'fire' in pressed, bool(held), down)
            pressed.clear()
        if shared and self.friendly_fire:
            self.resolve_friendly_fire()
        # Save after both heroes have advanced and share the new room state.
        self.flush_autosave()
        self.bind()

    def frame(self, dt, keys, pads):
        devices = list(pads.values())[:2]
        if len(devices) < 2:
            devices.insert(0, set())
        controls = []
        for i, mapping in enumerate(KEYS):
            actions = {action for action, codes in mapping.items() if any(keys[k] for k in codes)}
            if i < len(devices):
                actions.update(devices[i])
            edges = actions - self.last[i]
            if self.page:
                for action, key in (('cancel', pg.K_ESCAPE), ('menu_up', pg.K_UP), ('menu_down', pg.K_DOWN), ('confirm', pg.K_RETURN)):
                    if action in edges:
                        self.key(key)
                        break
            elif 'quick_save' in edges or self.paused and 'fire' in edges:
                self.key(pg.K_F5)
            elif 'pause' in edges or 'main_menu' in edges:
                self.key(pg.K_ESCAPE)
            elif 'confirm' in edges and (self.paused or self.over):
                self.leave = True
            self.pending[i].update(edges)
            self.last[i] = actions
            controls.append(actions)
        self.flush_autosave()
        if self.leave:
            self.close()
            self.host.load_world(world_for_level(self.host.level_id))
            self.host.duo = None
            self.host.enter_menu('title')
            return
        if self.paused:
            for pending in self.pending:
                pending.clear()
        else:
            for i, p in enumerate(self.players):
                p.time += dt
                if p.state == 'travel':
                    if p.world_journey.update(dt) or (p.world_journey.can_skip and 'jump' in self.pending[i]):
                        p.finish_world_journey()
                    self.pending[i].clear()
                elif p.state == 'win':
                    if p.time-p.victory_started >= 3 or 'jump' in self.pending[i]:
                        p.continue_or_restart()
                    self.pending[i].clear()
            self.acc += dt
            while self.acc >= STEP:
                self.step(controls)
                self.acc -= STEP
        if self.page:
            pg.mouse.set_visible(True)
        else:
            self.host.update_cursor(time.perf_counter())
        self.draw()

    def close(self):
        self.buffer = None
        for p in self.players:
            p.companion = None
            p.duo = None
            if pg.mixer.get_init():
                p.spatial_audio.stop()

    def merged(self, a, b, alpha):
        original = a.cam, a.prev_cam, a.cam_y, a.prev_cam_y
        a.partner = b
        try:
            for field, axis, size, limit in (('cam', 'x', WIDTH, a.world_length),
                                             ('cam_y', 'y', HEIGHT, a.world_height)):
                # Retain solo camera easing and look-ahead until either hero nears the edge.
                previous = 'prev_'+field
                value = sum((1-alpha)*getattr(p, previous)+alpha*getattr(p, field)
                            for p in self.players)/2
                if axis == 'x' or a.tower_config is not None:
                    low, high = sorted(getattr(p.hero, axis) for p in self.players)
                    margin = min(90, (size-(high-low))/2)
                    value = max(high-size+margin, min(low-margin, value))
                    value = max(0, min(limit-size, value))
                if a.sobek is not None:
                    value = 0
                setattr(a, field, value)
                setattr(a, 'prev_'+field, value)
            a.draw_scene(alpha, False)
        finally:
            a.partner = None
            a.cam, a.prev_cam, a.cam_y, a.prev_cam_y = original

    def split(self, alpha):
        # Compose on the GPU with no frame readback. Keep the original pixel scale.
        native = self.host.native_canvas
        if self.buffer is None:
            if native.gpu:
                from pygame._sdl2.video import Texture
                self.buffer = Texture(native.renderer, FULL_HD, target=True)
                self.buffer.blend_mode = pg.BLENDMODE_NONE
            else:
                self.buffer = pg.Surface(FULL_HD).convert()
        half = FULL_HD[0]//2
        for i, p in enumerate(self.players):
            p.draw_scene(alpha, False)
            dest = pg.Rect(i*half, 0, half, FULL_HD[1])
            cam = p.prev_cam+(p.cam-p.prev_cam)*alpha
            left = round((p.hero.x-cam)*SCALE)-half//2
            src = pg.Rect(max(0, min(half, left)), 0, half, FULL_HD[1])
            if p.state != 'play':
                src = pg.Rect((0, 0), FULL_HD)
                dest.height //= 2
                dest.centery = FULL_HD[1]//2
            if native.gpu:
                native.renderer.target = self.buffer
                if not i:
                    native.renderer.draw_color = (9, 20, 30, 255)
                    native.renderer.clear()
                native.framebuffer.draw(src, dest)
            else:
                if not i:
                    self.buffer.fill((9, 20, 30))
                image = native.surface.subsurface(src)
                self.buffer.blit(image if src.size == dest.size else pg.transform.scale(image, dest.size), dest)
        if native.gpu:
            native.renderer.target = native.framebuffer
            self.buffer.draw()
        else:
            native.surface.blit(self.buffer, (0, 0))
        draw.rect(self.host.canvas, (227, 181, 94), (639, 0, 2, HEIGHT))

    def panel(self, p, i):
        game = self.host
        x = i*640+16
        color = (100, 220, 244) if not i else (255, 155, 176)
        draw.rect(game.canvas, (11, 28, 38), (x, 12, 608, 48))
        draw.rect(game.canvas, color, (x, 12, 4, 48))
        def label(value, offset, tint=(248, 236, 202)):
            game.text(value, (x+offset, 24), 19, tint, translated=True)
        label(p.character.upper(), 16, color)
        label(f'N°{p.level_id:02}   {p.score:08}', 106)
        if p.state == 'game_over':
            label('GAME OVER', 430, color)
            return
        game.canvas.blit_native(game.life_symbol, (x+286, 36), 'center')
        label(f'×{p.lives}', 304)
        game.medallion_sprites.draw(game.canvas, x+360, 36, p.elapsed, hud=True)
        label(f'{p.medallions.count}/3', 380)
        energy = p.energy
        fill = (248, 124, 54) if energy.value < energy.ray_cost else (255, 195, 61)
        draw.rect(game.canvas, (51, 65, 73), (x+428, 29, 160, 14))
        if energy.display > 0:
            draw.rect(game.canvas, fill, (x+428, 29, round(1.6*energy.display), 14))
        for mark in (48, 96, 144):
            draw.rect(game.canvas, (11, 28, 38), (x+428+mark, 29, 2, 14))
        if energy.warning > 0:
            draw.rect(game.canvas, (255, 138, 64), (x+426, 27, 164, 18), 1)

    def draw(self, present=True):
        started = time.perf_counter()
        alpha = min(1., self.acc/STEP)
        a, b = self.players
        if not self.over and 'game_over' in (a.state, b.state):
            survivor = b if a.state == 'game_over' else a
            survivor.draw_scene(alpha, False)
        elif together(a, b):
            self.merged(a, b, alpha)
        else:
            self.split(alpha)
        for i, p in enumerate(self.players):
            self.panel(p, i)
        game = self.host
        if self.page:
            game.menu.draw(game, self.page)
        elif self.paused or self.over:
            draw.rect(game.canvas, (11, 28, 38), (270, 265, 740, 190))
            game.text('GAME OVER' if self.over else 'PAUSE', (640, 301), 32, center=True)
            if not self.over:
                game.text('F5 ou tir pour sauvegarder', (640, 352), 21, (255,195,61), center=True)
                if self.message:
                    game.text(self.message, (640, 427), 16, center=True, translated=True)
            game.text('Entrée pour revenir au menu' if self.over else 'Échap pour reprendre   •   Entrée pour quitter',
                      (640, 388), 20, center=True)
        if present:
            game.present_frame(started)
