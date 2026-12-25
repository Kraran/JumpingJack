import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch,MagicMock
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.gamepad import ControllerPad,Gamepads,PadSnapshot
from jumpingjack.settings import Settings


class SettingsTests(unittest.TestCase):
    def test_fps_legacy_and_invalid_modes(self):
        from jumpingjack.settings import FpsMode
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'settings.json'
            for value,expected in (('false',0),('true',1),('2',2),('-1',0),('3',0),('"2"',0)):
                path.write_text('{"show_fps":'+value+'}',encoding='utf8')
                self.assertIs(Settings.load(path).show_fps,FpsMode(expected))

    @patch('jumpingjack.settings.detect_system_language',return_value='fr')
    def test_round_trip_and_bad_files_use_validated_defaults(self,detect):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'settings.json'
            self.assertEqual(Settings.load(path),Settings())
            choices=Settings(False,False,False,True)
            self.assertTrue(choices.save(path));self.assertEqual(Settings.load(path),choices)
            self.assertEqual(list(path.parent.glob('*.tmp')),[])
            backup=path.with_name('settings.json.bak')
            for content in ('broken','[]','null','{"sound": 0, "rumble": "false", "unknown": true}'):
                path.write_text(content,encoding='utf-8');backup.unlink(missing_ok=True)
                # Damaged files fall back to the detected system language, not English.
                self.assertEqual(Settings.load(path),Settings(language='fr'))
                damaged=not content.startswith('{')
                self.assertEqual(backup.exists(),damaged)
                if damaged:self.assertEqual(backup.read_text(encoding='utf-8'),content)

    @patch('jumpingjack.settings.detect_system_language',return_value='de')
    def test_game_replaces_a_damaged_file_and_keeps_its_backup(self,detect):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'settings.json';path.write_text('{"sound": fal',encoding='utf-8')
            game=Game(True,settings_path=path)
            try:self.assertEqual(game.settings.language,'de')
            finally:game.close()
            self.assertEqual(Settings.load(path).language,'de')
            self.assertEqual(path.with_name('settings.json.bak').read_text(encoding='utf-8'),'{"sound": fal')

    def test_failed_save_preserves_previous_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'settings.json';Settings().save(path)
            with patch('jumpingjack.atomic_io.os.replace',side_effect=OSError('read only')):
                self.assertFalse(Settings(sound=False).save(path))
            self.assertTrue(Settings.load(path).sound)

    def test_game_loads_sound_vibration_and_fps_preferences(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'settings.json';Settings(False,False,False,True).save(path)
            game=Game(True,settings_path=path)
            try:
                self.assertFalse(game.fullscreen);self.assertFalse(game.sound_on)
                self.assertFalse(game.gamepads.rumble_enabled);self.assertTrue(game.show_fps)
                self.assertTrue(game.settings.vsync)
                game.draw(1,present=False)
            finally:game.close()

    def test_missing_vsync_key_defaults_to_on_and_round_trips(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'settings.json'
            Settings(fullscreen=False,sound=False).save(path)
            values=__import__('json').loads(path.read_text(encoding='utf-8'))
            self.assertTrue(values['vsync'])
            del values['vsync']
            path.write_text(__import__('json').dumps(values),encoding='utf-8')
            loaded=Settings.load(path)
            self.assertTrue(loaded.vsync)
            loaded.vsync=False
            self.assertTrue(loaded.save(path))
            self.assertFalse(Settings.load(path).vsync)
            self.assertFalse(__import__('json').loads(path.read_text(encoding='utf-8'))['vsync'])


class MenuTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        # Tests share one game: start without the initials of an earlier test.
        g=self.g;g.player=None;g.hotseat=None;g.new_game();g.state='title';g.quit_requested=False
        g.menu.selected={page:0 for page in g.menu.selected}
        g.menu.origin='title';g.menu.enter('title');g.menu.save_failed=False
        g.sound_on=True;g.show_fps=False;g.show_stats=False;g.gamepads.rumble_enabled=True
        g.settings_path=None;g.settings=Settings();g.time=0
        g.pad=PadSnapshot()

    def run_events(self,events=(),pad=None,frames=1):
        g=self.g
        with patch.object(g,'close') as close,patch.object(g.pacer,'wait'),\
             patch('jumpingjack.main.pg.event.get',return_value=list(events)),\
             patch.object(g.gamepads,'poll',return_value=pad or PadSnapshot()):
            g.run(frames=frames)
            close.assert_called_once()

    def test_keyboard_enters_settings_commands_and_returns_without_starting(self):
        g=self.g;before=(g.elapsed,g.hero.x,g.hero.y)
        g.menu_key(pg.K_DOWN);g.menu_key(pg.K_RETURN)
        self.assertEqual(g.state,'settings')
        for _ in range(6):g.menu_key(pg.K_DOWN)
        g.menu_key(pg.K_RETURN);self.assertEqual(g.state,'controls')
        g.menu_key(pg.K_ESCAPE);self.assertEqual(g.state,'settings')
        g.menu_key(pg.K_ESCAPE);self.assertEqual(g.state,'title')
        self.assertEqual(before,(g.elapsed,g.hero.x,g.hero.y))

    def test_dpad_up_does_not_confirm_and_a_b_are_separate_from_dpad_and_trigger(self):
        g=self.g;raw=MagicMock();raw.id=4;raw.name='Test'
        buttons={pg.CONTROLLER_BUTTON_DPAD_UP:True};axes={}
        raw.get_button.side_effect=lambda key:buttons.get(key,False)
        raw.get_axis.side_effect=lambda key:axes.get(key,0)
        pads=Gamepads(False);pads.devices={4:ControllerPad(raw)}
        g.handle_pad(pads.poll())
        self.assertEqual(g.state,'title');self.assertEqual(g.menu.selected['title'],6)
        self.assertFalse(g.quit_requested)
        g.menu.selected['title']=1
        buttons.clear();buttons[pg.CONTROLLER_BUTTON_A]=True
        g.handle_pad(pads.poll());self.assertEqual(g.state,'settings')
        buttons.clear();axes[pg.CONTROLLER_AXIS_TRIGGERRIGHT]=25000
        sample=pads.poll();self.assertTrue(sample.fire_pressed);self.assertFalse(sample.cancel_pressed)
        g.handle_pad(sample);self.assertEqual(g.state,'settings')
        buttons[pg.CONTROLLER_BUTTON_B]=True
        g.handle_pad(pads.poll());self.assertEqual(g.state,'title')

    def test_stick_navigation_repeats_slowly_and_stops_at_end(self):
        g=self.g
        for now,expected in ((0,1),(.1,1),(.33,1),(.5,2),(.73,3),(1.,4),(1.3,5),(2.,6),(3.,6)):
            g.time=now;g.handle_pad(PadSnapshot(menu_axis=1))
            self.assertEqual(g.menu.selected['title'],expected)
        g.handle_pad(PadSnapshot());g.handle_pad(PadSnapshot(menu_axis=1))
        self.assertEqual(g.menu.selected['title'],0)
        g.handle_pad(PadSnapshot());g.handle_pad(PadSnapshot(menu_axis=-1))
        self.assertEqual(g.menu.selected['title'],6)

    def test_diagonal_wobble_does_not_rearm_vertical_navigation(self):
        g=self.g
        for now,horizontal in ((0,0),(.05,1),(.10,0),(.15,-1),(.20,0),(.30,1)):
            g.time=now;g.handle_pad(PadSnapshot(menu_axis=1,axis=horizontal))
            self.assertEqual(g.menu.selected['title'],1)

    def test_held_stick_cannot_skip_first_item_of_new_page(self):
        g=self.g;g.handle_pad(PadSnapshot(menu_axis=1,confirm_pressed=True))
        self.assertEqual(g.state,'settings')
        for now in (.1,.7,1.5):
            g.time=now;g.handle_pad(PadSnapshot(menu_axis=1))
            self.assertEqual(g.menu.selected['settings'],0)
        g.handle_pad(PadSnapshot());g.handle_pad(PadSnapshot(menu_axis=1))
        self.assertEqual(g.menu.selected['settings'],1)

    def test_confirm_click_is_once_centered_and_survives_starting_game(self):
        g=self.g;g.apply_sound_volume()
        self.assertAlmostEqual(g.sounds['menu_confirm'].get_length(),.12,delta=.001)
        g.menu_key(pg.K_RETURN);self.assertEqual(g.state,'players')
        g.menu_key(pg.K_RETURN);self.assertEqual(g.state,'initials')
        g.menu_key(pg.K_RETURN);self.assertEqual(g.state,'character')
        with patch.object(g.spatial_audio,'play',wraps=g.spatial_audio.play) as play:
            g.menu_key(pg.K_RETURN)
            self.assertEqual(g.state,'travel');play.assert_called_once_with(g.sounds['menu_difficulty_normal'],None,g.hero.x)
            self.assertTrue(any(ch.get_sound() is g.sounds['menu_difficulty_normal'] for ch in g.spatial_audio.channels))
        g.enter_menu('title');g.sound_on=False
        with patch.object(g.spatial_audio,'play') as play:
            g.menu.selected['title']=1;g.menu_action('activate');play.assert_not_called()

    def test_navigation_back_and_pad_confirm_have_distinct_sounds(self):
        g=self.g
        with patch.object(g,'sound') as sound:
            g.menu_action('down');sound.assert_called_once_with('menu_move');sound.reset_mock()
            g.handle_pad(PadSnapshot(confirm_pressed=True))
            sound.assert_called_once_with('menu_confirm')
            sound.reset_mock();g.menu_action('back');sound.assert_called_once_with('menu_back')

    def test_move_feedback_is_limited_and_invalid_load_uses_denied(self):
        g=self.g
        with patch.object(g,'sound') as sound:
            g.menu_sound('move');g.time=.01;g.menu_sound('move')
            sound.assert_called_once_with('menu_move')
            g.time=.04;g.menu_sound('move');self.assertEqual(sound.call_count,2)
            g.enter_menu('load');g.menu.selected['load']=0;sound.reset_mock()
            with patch.object(g,'load_slot',return_value=False):g.menu_action('activate')
            sound.assert_called_once_with('menu_denied')

    def test_holding_horizontal_changes_volume_only_once_until_released(self):
        g=self.g;g.enter_menu('settings');g.menu.selected['settings']=3
        for now in (0,.1,.5,1.):
            g.time=now;g.handle_pad(PadSnapshot(axis=-1))
            self.assertEqual(g.settings.sound_volume,90)
        g.handle_pad(PadSnapshot());g.handle_pad(PadSnapshot(axis=-1))
        self.assertEqual(g.settings.sound_volume,80)

    def test_fps_modes_cycle_persist_and_draw_one_overlay(self):
        g=self.g;g.enter_menu('settings');g.menu.selected['settings']=5
        with tempfile.TemporaryDirectory() as directory:
            g.settings_path=Path(directory)/'settings.json'
            for action,mode,label in (('right',1,'Normal'),('activate',2,'Complet'),
                                      ('right',0,'Masqué'),('left',2,'Complet')):
                g.menu_action(action)
                self.assertEqual(g.menu.values(g)[5],label)
                self.assertEqual(Settings.load(g.settings_path).show_fps,mode)
                with patch.object(g,'draw_fps') as normal,patch.object(g,'draw_diagnostics') as full:
                    g.draw_performance()
                    self.assertEqual((normal.called,full.called),(mode==1,mode==2))
            g.shortcut('fps')
            self.assertEqual(g.show_fps,0)
            g.shortcut('stats')
            with patch.object(g,'draw_diagnostics') as full:
                g.draw_performance();full.assert_called_once()
            self.assertEqual(Settings.load(g.settings_path).show_fps,0)

    def test_full_fps_frame_percentiles_and_empty_history(self):
        g=self.g
        with patch.object(g,'frame_intervals',[]):
            g.update_diagnostics()
            self.assertEqual(g.diagnostic_lines[0],'— FPS')
            g.frame_intervals.extend([.010]*95+[.020]*4+[.030])
            g.update_diagnostics()
            self.assertIn('P95  10.00 ms',g.diagnostic_lines[2])
            self.assertIn('P99  20.00 ms',g.diagnostic_lines[2])
            self.assertIn('Max  30.00 ms',g.diagnostic_lines[2])

    def test_options_apply_and_save_sound_vibration_fps_and_display(self):
        g=self.g;g.enter_menu('settings')
        with tempfile.TemporaryDirectory() as directory:
            g.settings_path=Path(directory)/'settings.json'
            for index in (3,4,5):
                g.menu.selected['settings']=index;g.menu_action('activate' if index==3 else 'right')
            loaded=Settings.load(g.settings_path)
            self.assertFalse(g.sound_on);self.assertFalse(g.gamepads.rumble_enabled)
            self.assertTrue(g.show_fps);self.assertEqual((loaded.sound,loaded.rumble,loaded.show_fps),(False,False,True))
            raw=MagicMock();devices=g.gamepads.devices;g.gamepads.devices={1:raw}
            try:
                self.assertFalse(g.gamepads.rumble('death'));raw.rumble.assert_not_called()
            finally:g.gamepads.devices=devices
            g.menu.selected['settings']=0
            with patch.object(g,'toggle_fullscreen') as toggle:g.menu_action('left')
            toggle.assert_called_once()
            with patch.object(g.settings,'save',return_value=False):g.save_settings()
            self.assertTrue(g.menu.save_failed)
        g.settings_path=None

    def test_audio_volumes_apply_immediately_clamp_and_persist_independently(self):
        g=self.g;g.enter_menu('settings')
        with tempfile.TemporaryDirectory() as directory:
            g.settings_path=Path(directory)/'settings.json'
            g.menu.selected['settings']=3;g.menu_action('left')
            self.assertEqual(g.settings.sound_volume,90)
            self.assertAlmostEqual(g.sounds['jump'].get_volume(),.9,delta=.01)
            g.menu.selected['settings']=8;g.menu_action('left')
            self.assertEqual(g.settings.music_volume,90)
            for _ in range(12):g.menu_action('left')
            self.assertEqual(g.settings.music_volume,0);self.assertFalse(g.settings.music)
            self.assertEqual(g.settings.sound_volume,90);self.assertTrue(g.sound_on)
            g.menu_action('right')
            self.assertEqual(g.settings.music_volume,10);self.assertTrue(g.settings.music)
            loaded=Settings.load(g.settings_path)
            self.assertEqual((loaded.sound_volume,loaded.music_volume),(90,10))
            g.adjust_volume('music',-1);g.toggle_music()
            self.assertEqual(g.settings.music_volume,100);self.assertTrue(g.settings.music)
            g.menu.selected['settings']=3
            for _ in range(10):g.menu_action('left')
            self.assertFalse(g.sound_on)
            g.toggle_sound()
            self.assertTrue(g.sound_on);self.assertEqual(g.settings.sound_volume,100)
        g.settings_path=None

    def test_pause_configuration_preserves_run_then_resumes_without_jump(self):
        g=self.g;g.state='play';g.lives=2;g.medallions.collect()
        g.handle_pad(PadSnapshot(start_pressed=True))
        g.handle_pad(PadSnapshot(menu_axis=1));g.handle_pad(PadSnapshot(confirm_pressed=True))
        self.assertEqual(g.state,'settings');self.assertEqual(g.menu.origin,'pause')
        before=(g.elapsed,g.hero.x,g.hero.y,g.energy.value,g.lives)
        self.run_events(frames=2)
        self.assertEqual(before,(g.elapsed,g.hero.x,g.hero.y,g.energy.value,g.lives))
        g.handle_pad(PadSnapshot(cancel_pressed=True));self.assertEqual(g.state,'pause')
        g.handle_pad(PadSnapshot(start_pressed=True));self.assertEqual(g.state,'play')
        self.assertEqual(g.medallions.count,1);self.assertFalse(g.pending_jump)
        self.assertTrue(g.menu_gameplay_blocked)

    def test_pause_restart_begins_fresh_game_with_keyboard_controller_and_mouse(self):
        g=self.g
        for device in ('keyboard','controller','mouse'):
            with self.subTest(device=device):
                g.new_game();g.start_level(7);g.state='play';g.score=2345;g.lives=1
                g.elapsed=88.;g.deaths=4;g.energy.value=0;g.medallions.collect(5)
                g.run_totals=dict(shards=12,elapsed=140.,deaths=5)
                g.settings.sound_volume=35;g.enter_menu('pause');g.menu.selected['pause']=3
                if device=='keyboard':g.menu_key(pg.K_RETURN)
                elif device=='controller':g.handle_pad(PadSnapshot(confirm_pressed=True,jump_pressed=True,jump_held=True))
                else:
                    self.assertTrue(g.menu.pointer('pause',g.menu.rectangles('pause')[3].center))
                    g.menu_action('activate',source=('mouse',0))
                self.assertEqual(g.state,'pause')
                for _ in range(20):g.update_menu_hold(.04,{pg.K_RETURN:True},mouse_down=True)
                self.assertEqual(g.state,'travel');self.assertTrue(g.world_journey.introducing)
                g.finish_world_journey()
                self.assertEqual((g.state,g.level_id,g.score,g.lives,g.elapsed,g.deaths),('play',1,0,3,0.,0))
                self.assertEqual(g.run_totals,dict(shards=0,elapsed=0.,deaths=0))
                self.assertEqual((g.medallions.count,g.check_index,len(g.taken)),(0,0,0))
                self.assertEqual(g.energy.value,60)
                self.assertEqual(g.settings.sound_volume,35)
                self.assertTrue(g.menu_gameplay_blocked);self.assertFalse(g.pending_jump)
        self.assertLess(g.menu.rectangles('pause')[-1].bottom,650)

    def test_confirm_is_consumed_until_controller_is_released(self):
        g=self.g;g.handle_pad(PadSnapshot(confirm_pressed=True,jump_pressed=True,jump_held=True))
        self.assertEqual(g.state,'players')
        g.handle_pad(PadSnapshot());g.handle_pad(PadSnapshot(confirm_pressed=True,jump_pressed=True,jump_held=True))
        self.assertEqual(g.state,'initials')
        # A types characters, Start confirms the name.
        for _letter in range(3):
            g.handle_pad(PadSnapshot());g.handle_pad(PadSnapshot(confirm_pressed=True,jump_pressed=True,jump_held=True))
        self.assertEqual(g.state,'initials')
        g.handle_pad(PadSnapshot(start_pressed=True))
        self.assertEqual(g.state,'character')
        g.handle_pad(PadSnapshot());g.handle_pad(PadSnapshot(confirm_pressed=True))
        self.assertEqual(g.state,'travel');g.finish_world_journey()
        self.assertEqual(g.state,'play');self.assertFalse(g.pending_jump)
        self.run_events(pad=PadSnapshot(jump_held=True,activity=True),frames=2)
        self.assertTrue(g.menu_gameplay_blocked);self.assertFalse(g.pending_jump)
        self.assertTrue(g.hero.grounded)
        self.run_events();self.assertFalse(g.menu_gameplay_blocked)
        g.handle_pad(PadSnapshot(jump_pressed=True,jump_held=True));self.assertTrue(g.pending_jump)

    def test_escape_resume_blocks_held_keyboard_or_stick_until_release(self):
        class Keys:
            def __init__(self,*held):self.held=set(held)
            def __getitem__(self,key):return key in self.held
            def __iter__(self):return iter((bool(self.held),))
        g=self.g
        for key,pad,air in ((pg.K_SPACE,PadSnapshot(),False),(pg.K_RIGHT,PadSnapshot(),False),
                            (None,PadSnapshot(axis=1,activity=True),False),(pg.K_SPACE,PadSnapshot(),True)):
            with self.subTest(key=key,stick=pad.axis,air=air):
                g.new_game();g.state='play'
                if air:
                    g.hero.y=g.hero.py=300;g.hero.grounded=False;g.hero.vy=105;g.hero.floating=True
                g.enter_menu('pause')
                g.pending_jump=g.pending_drop=g.pending_fire=True
                keys=Keys() if key is None else Keys(key)
                with patch('jumpingjack.main.pg.key.get_pressed',return_value=keys),\
                     patch.object(g,'resume_from_menu',wraps=g.resume_from_menu) as resume,\
                     patch.object(g,'update',wraps=g.update) as update:
                    self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE)],pad=pad)
                    resume.assert_called_once_with()
                    self.assertEqual(g.state,'play');self.assertTrue(g.menu_gameplay_blocked)
                    self.assertFalse(g.pending_jump or g.pending_drop or g.pending_fire)
                    if not air:self.assertEqual((g.hero.x,g.hero.y),(160,620))
                    # Force a physics step while the controls remain held.
                    g.acc=2/120;self.run_events(pad=pad)
                    self.assertTrue(update.called)
                    self.assertFalse(g.hero.floating)
                    for call in update.call_args_list:
                        self.assertEqual(call.args[1:6],(0,False,False,False,False))
                with patch('jumpingjack.main.pg.key.get_pressed',return_value=Keys()):
                    self.run_events()
                self.assertFalse(g.menu_gameplay_blocked)
                with patch('jumpingjack.main.pg.key.get_pressed',return_value=Keys(pg.K_RIGHT)):
                    g.acc=2/120;self.run_events()
                self.assertGreater(g.hero.x,160)

    def test_mouse_selects_configuration_and_quit_closes_the_loop(self):
        g=self.g
        for index,expected in ((1,'settings'),(6,'title')):
            if index==6:g.menu_action('back')
            rect=g.menu.rectangles('title')[index]
            position=(round(rect.centerx*1.5),round(rect.centery*1.5))
            self.run_events([pg.event.Event(pg.MOUSEBUTTONDOWN,pos=position,button=1)])
            self.assertEqual(g.state,expected)
        self.assertFalse(g.quit_requested)
        g.menu_action('activate',source=('mouse',0))
        g.update_menu_hold(.8,{},mouse_down=True)
        self.assertTrue(g.quit_requested)

    def test_pause_main_menu_requires_the_same_hold_as_quit_and_restart(self):
        g=self.g
        self.assertTrue(g.menu.needs_hold('pause',3))
        self.assertTrue(g.menu.needs_hold('pause',4))
        self.assertTrue(g.menu.needs_hold('pause',6))
        self.assertFalse(g.menu.needs_hold('pause',0))
        self.assertFalse(g.menu.needs_hold('pause',2))
        self.assertFalse(g.menu.needs_hold('title',0))
        self.assertTrue(g.menu.needs_hold('title',6))
        self.assertFalse(g.menu.needs_hold('matchover',0))
        g.new_game();g.start_level(1);g.score=1250;g.lives=2;g.elapsed=12.
        g.run_score_handled=True  # The high score offer on leaving a run has its own test.
        g.enter_menu('pause');g.menu.selected['pause']=4
        g.menu_key(pg.K_RETURN)
        self.assertEqual(g.state,'pause');self.assertIsNotNone(g.menu.hold.target)
        g.update_menu_hold(.4,{pg.K_RETURN:True})
        self.assertEqual(g.state,'pause');self.assertAlmostEqual(g.menu.hold.progress,.5)
        g.update_menu_hold(.4,{pg.K_RETURN:False})
        self.assertEqual(g.state,'pause');self.assertIsNone(g.menu.hold.target)
        g.menu_key(pg.K_RETURN);g.update_menu_hold(.79,{pg.K_RETURN:True})
        self.assertEqual(g.state,'pause')
        g.update_menu_hold(.01,{pg.K_RETURN:True})
        self.assertEqual(g.state,'title');self.assertEqual(g.menu.selected['title'],0)
        self.assertIsNone(g.menu.hold.target)

    def test_pause_main_menu_hold_works_with_mouse_and_controller(self):
        g=self.g
        for device in ('mouse','controller'):
            with self.subTest(device=device):
                g.new_game();g.start_level(2);g.state='play';g.score=10;g.run_score_handled=True
                g.enter_menu('pause');g.menu.selected['pause']=4
                if device=='mouse':
                    self.assertTrue(g.menu.pointer('pause',g.menu.rectangles('pause')[4].center))
                    g.menu_action('activate',source=('mouse',0))
                    g.update_menu_hold(.4,{},mouse_down=True)
                    self.assertEqual(g.state,'pause')
                    g.update_menu_hold(.4,{},mouse_down=True)
                else:
                    g.handle_pad(PadSnapshot(confirm_pressed=True,confirm_held=True,jump_held=True))
                    g.update_menu_hold(.4,{})
                    self.assertEqual(g.state,'pause')
                    g.update_menu_hold(.4,{})
                self.assertEqual(g.state,'title');self.assertEqual(g.menu.selected['title'],0)

    def test_quit_requires_continuous_hold_and_escape_only_selects_quit(self):
        g=self.g
        g.menu_key(pg.K_ESCAPE);self.assertEqual(g.menu.selected['title'],6)
        # Escape starts the Quit hold; releasing it early only leaves Quit selected.
        self.assertEqual(g.menu.hold.target,('title',6))
        g.update_menu_hold(.1,{pg.K_ESCAPE:False})
        self.assertFalse(g.quit_requested);self.assertIsNone(g.menu.hold.target)
        g.menu_key(pg.K_RETURN);g.update_menu_hold(.4,{pg.K_RETURN:True})
        self.assertFalse(g.quit_requested);self.assertAlmostEqual(g.menu.hold.progress,.5)
        g.update_menu_hold(.4,{pg.K_RETURN:False});self.assertFalse(g.quit_requested)
        g.menu_key(pg.K_RETURN);g.update_menu_hold(.79,{pg.K_RETURN:True})
        self.assertFalse(g.quit_requested)
        g.update_menu_hold(.01,{pg.K_RETURN:True});self.assertTrue(g.quit_requested)

    def test_mouse_departure_focus_loss_and_pad_disconnect_cancel_confirmation(self):
        g=self.g;g.menu.selected['title']=6
        g.menu_action('activate',source=('mouse',0));g.update_menu_hold(.4,{},True)
        g.menu.pointer('title',(0,0));g.update_menu_hold(.5,{},True)
        self.assertFalse(g.quit_requested);self.assertIsNone(g.menu.hold.target)
        g.menu_key(pg.K_RETURN);g.update_menu_hold(.4,{pg.K_RETURN:True})
        self.run_events([pg.event.Event(pg.WINDOWFOCUSLOST)])
        self.assertIsNone(g.menu.hold.target);self.assertFalse(g.quit_requested)
        g.handle_pad(PadSnapshot(confirm_pressed=True,confirm_held=True))
        g.update_menu_hold(.4,{})
        g.handle_pad(PadSnapshot(disconnected=True));self.assertIsNone(g.menu.hold.target)
        self.assertFalse(g.quit_requested)

    def test_releasing_a_is_not_replaced_by_dpad_up_and_pause_quit_is_protected(self):
        g=self.g;g.enter_menu('pause');g.menu.selected['pause']=6
        g.handle_pad(PadSnapshot(confirm_pressed=True,confirm_held=True,jump_held=True))
        g.update_menu_hold(.4,{})
        g.handle_pad(PadSnapshot(confirm_held=False,jump_held=True,menu_axis=0))
        g.update_menu_hold(.5,{})
        self.assertFalse(g.quit_requested);self.assertIsNone(g.menu.hold.target)
        g.handle_pad(PadSnapshot(confirm_pressed=True,confirm_held=True))
        g.update_menu_hold(.8,{});self.assertTrue(g.quit_requested)

    def test_settings_panel_shows_the_live_mode_and_vsync_toggles_and_persists(self):
        g=self.g;g.fullscreen=False;g.enter_menu('settings')
        self.assertEqual(g.menu.values(g)[0],'Fenêtre')
        self.assertEqual(g.menu.values(g)[2],'Activée')
        self.assertTrue(g.settings.vsync)
        rendered=[]
        with patch.object(g,'text',wraps=g.text) as text:
            g.draw(1,present=False)
            rendered=[call.args[0] for call in text.call_args_list]
        self.assertIn('Fenêtre',rendered)
        self.assertNotIn('FULL HD',rendered)
        self.assertTrue(any(source=='1920 × 1080' or ' × ' in str(source) for source in rendered))
        with tempfile.TemporaryDirectory() as directory:
            g.settings_path=Path(directory)/'settings.json'
            g.menu.selected['settings']=2;g.menu_action('activate')
            self.assertFalse(g.settings.vsync)
            self.assertEqual(g.menu.values(g)[2],'Coupée')
            self.assertFalse(Settings.load(g.settings_path).vsync)
            g.menu_action('right')
            self.assertTrue(g.settings.vsync)
            self.assertTrue(Settings.load(g.settings_path).vsync)
            g.menu_action('left')
            self.assertFalse(g.settings.vsync)
            g.menu.selected['settings']=0
            with patch.object(g,'toggle_fullscreen',wraps=g.toggle_fullscreen) as toggle:
                # The side panel must follow a display change without leaving the page.
                g.fullscreen=True;g.draw(1,present=False)
                self.assertEqual(g.menu.values(g)[0],'Plein écran')
                g.fullscreen=False
                toggle.assert_not_called()
        g.settings_path=None
        g.enter_menu('settings')
        self.assertEqual(g.menu.rectangles('settings')[-1],g.menu.rectangles('settings')[10])
        self.assertLessEqual(g.menu.rectangles('settings')[-1].bottom,648)

    def test_resolution_row_steps_window_sizes_persists_and_is_fixed_in_fullscreen(self):
        g=self.g;g.fullscreen=False;g.enter_menu('settings')
        with tempfile.TemporaryDirectory() as directory:
            g.settings_path=Path(directory)/'settings.json'
            g.menu.selected['settings']=1
            self.assertEqual(g.menu.values(g)[1],'1920 × 1080')
            try:
                for action,shown in (('left','1600 × 900'),('left','1280 × 720'),('left','960 × 540'),
                                     ('left','1920 × 1080'),('activate','960 × 540'),('right','1280 × 720')):
                    g.menu_action(action)
                    self.assertEqual(g.menu.values(g)[1],shown)
                    self.assertEqual(Settings.load(g.settings_path).resolution,shown.replace(' × ','x'))
                self.assertEqual(g.screen.get_size(),(1280,720))
                g.draw(1);self.assertEqual(g.capture().get_size(),(1920,1080))
                # The whole menu stays reachable with the mouse in the smaller window.
                x,y=g.menu.rectangles('settings')[5].center
                self.assertEqual(g.menu_pointer((x,y)),(x,y))
                g.fullscreen=True
                self.assertIs(g.step_resolution(1),False)
                self.assertEqual(g.settings.resolution,'1280x720')
            finally:
                g.fullscreen=False;g.settings.resolution='1920x1080';g.screen=g.create_display(False)
        g.settings_path=None

    def test_window_size_never_exceeds_the_desktop(self):
        g=self.g
        with patch('jumpingjack.main.pg.display.get_driver',return_value='windows'),patch.object(g,'desktop_size',(1366,768)):
            self.assertEqual(g.window_resolutions(),((960,540),(1280,720)))
            self.assertEqual(g.window_resolution(),(1280,720))
            g.desktop_size=(800,600);self.assertEqual(g.window_resolution(),(960,540))

    def test_unknown_resolution_in_settings_falls_back_to_full_hd(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'settings.json'
            for value in ('1280x720','640x480',None,[],720):
                path.write_text(__import__('json').dumps({'language':'fr','resolution':value}),encoding='utf-8')
                self.assertEqual(Settings.load(path).resolution,value if value=='1280x720' else '1920x1080')

    def test_clicking_each_volume_gauge_sets_exact_position_and_saves(self):

        g=self.g;g.enter_menu('settings')
        with tempfile.TemporaryDirectory() as directory:
            g.settings_path=Path(directory)/'settings.json'
            for index,kind in ((3,'sound'),(8,'music')):
                gauge=g.menu.volume_gauge(index)
                other='music' if kind=='sound' else 'sound'
                previous=getattr(g.settings,other+'_volume')
                for percent in (25,0,100,50,75):
                    with self.subTest(kind=kind,percent=percent):
                        position=(round((gauge.x+gauge.width*percent/100)*1.5),round(gauge.centery*1.5))
                        self.run_events([pg.event.Event(pg.MOUSEBUTTONDOWN,pos=position,button=1)])
                        self.assertEqual(getattr(g.settings,kind+'_volume'),percent)
                        self.assertEqual(getattr(Settings.load(g.settings_path),kind+'_volume'),percent)
                        self.assertEqual(getattr(g.settings,other+'_volume'),previous)
                        self.assertEqual(g.sound_on if kind=='sound' else g.settings.music,percent>0)
                        if kind=='sound':self.assertAlmostEqual(g.sounds['jump'].get_volume(),percent/100,delta=.01)
                        self.assertEqual(g.state,'settings')
        g.settings_path=None

    def test_gauge_hover_and_right_click_do_not_change_volume(self):
        g=self.g;g.enter_menu('settings');g.set_volume('sound',40)
        gauge=g.menu.volume_gauge(3)
        position=(round(gauge.centerx*1.5),round(gauge.centery*1.5))
        for event in (pg.event.Event(pg.MOUSEMOTION,pos=position,rel=(1,0)),
                      pg.event.Event(pg.MOUSEBUTTONDOWN,pos=position,button=3)):
            self.run_events([event]);self.assertEqual(g.settings.sound_volume,40)

    def test_volume_drag_tracks_original_gauge_clamps_and_saves_on_release(self):
        g=self.g
        with tempfile.TemporaryDirectory() as directory:
            g.settings_path=Path(directory)/'settings.json'
            for index,kind in ((3,'sound'),(8,'music')):
                g.enter_menu('settings');gauge=g.menu.volume_gauge(index)
                def position(x,y=gauge.centery):return (round(x*1.5),round(y*1.5))
                self.run_events([pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=position(gauge.x+24))])
                self.assertEqual(g.menu.volume_drag,index)
                self.run_events([pg.event.Event(pg.MOUSEMOTION,pos=position(gauge.right+50,280),rel=(10,0),buttons=(1,0,0))])
                self.assertEqual(getattr(g.settings,kind+'_volume'),100)
                self.assertEqual(g.menu.selected['settings'],index)
                self.run_events([pg.event.Event(pg.MOUSEMOTION,pos=position(gauge.left-50),rel=(-10,0),buttons=(1,0,0))])
                self.assertEqual(getattr(g.settings,kind+'_volume'),0)
                self.assertEqual(getattr(Settings.load(g.settings_path),kind+'_volume'),25)
                self.run_events([pg.event.Event(pg.MOUSEBUTTONUP,button=1,pos=position(gauge.centerx))])
                self.assertIsNone(g.menu.volume_drag)
                self.assertEqual(getattr(Settings.load(g.settings_path),kind+'_volume'),50)
                self.run_events([pg.event.Event(pg.MOUSEMOTION,pos=position(gauge.right),rel=(10,0),buttons=(0,0,0))])
                self.assertEqual(getattr(g.settings,kind+'_volume'),50)
        g.settings_path=None

    def test_focus_loss_stops_volume_drag(self):
        g=self.g;g.enter_menu('settings');gauge=g.menu.volume_gauge(3)
        g.menu.click_volume(g,gauge.center)
        self.assertIsNotNone(g.menu.volume_drag)
        self.run_events([pg.event.Event(pg.WINDOWFOCUSLOST)])
        self.assertIsNone(g.menu.volume_drag)

    def test_pause_music_is_thirty_percent_quieter_without_changing_preference(self):
        g=self.g;g.settings.music_volume=80
        for origin in ('title','pause'):
            g.menu.origin=origin
            for page in ('title','pause','save','overwrite','settings','controls','languages','load','load_confirm'):
                with self.subTest(origin=origin,page=page):
                    g.state=page
                    paused=page in ('pause','save','overwrite') or origin=='pause' and page in ('settings','controls','languages','load','load_confirm')
                    with patch.object(g.menu_music,'update') as update:g.sync_menu_music()
                    self.assertAlmostEqual(update.call_args.kwargs['volume'],.8*(.7 if paused else 1.))
                    self.assertEqual(g.settings.music_volume,80)

    def test_cursor_requires_motion_and_hides_after_three_real_seconds_in_all_menus(self):
        g=self.g
        for page in g.menu.selected:
            g.state=page;g.mouse_last_motion=None;g.update_cursor(100)
            self.assertFalse(pg.mouse.get_visible())
            g.update_cursor(101,moved=True);self.assertTrue(pg.mouse.get_visible())
            g.update_cursor(103.999);self.assertTrue(pg.mouse.get_visible())
            g.update_cursor(104);self.assertFalse(pg.mouse.get_visible())
            g.update_cursor(105,moved=True);g.update_cursor(107,moved=True)
            g.update_cursor(109.999);self.assertTrue(pg.mouse.get_visible())
            g.update_cursor(110);self.assertFalse(pg.mouse.get_visible())

    def test_cursor_cannot_appear_during_play_and_needs_new_motion_after_pause(self):
        g=self.g;g.state='title';g.update_cursor(10,moved=True)
        self.assertTrue(pg.mouse.get_visible())
        g.resume_from_menu();self.assertFalse(pg.mouse.get_visible())
        g.state='play';g.update_cursor(20,moved=True)
        self.assertFalse(pg.mouse.get_visible());self.assertIsNone(g.mouse_last_motion)
        # Game Over has buttons to click: the pointer shows there.
        g.state='game_over';g.update_cursor(20.5,moved=True);self.assertTrue(pg.mouse.get_visible())
        g.state='play';g.update_cursor(20.6,moved=True);self.assertFalse(pg.mouse.get_visible())
        g.enter_menu('pause');g.update_cursor(21);self.assertFalse(pg.mouse.get_visible())
        g.update_cursor(22,moved=True);self.assertTrue(pg.mouse.get_visible())

    def test_only_actual_mouse_movement_reveals_cursor_not_clicks_or_keyboard(self):
        g=self.g;g.mouse_last_motion=None;pg.mouse.set_visible(False)
        self.run_events([pg.event.Event(pg.MOUSEMOTION,pos=(0,0),rel=(0,0))])
        self.assertFalse(pg.mouse.get_visible())
        self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_DOWN)])
        self.assertFalse(pg.mouse.get_visible())
        self.run_events([pg.event.Event(pg.MOUSEBUTTONDOWN,pos=(0,0),button=1)])
        self.assertFalse(pg.mouse.get_visible())
        self.run_events([pg.event.Event(pg.MOUSEMOTION,pos=(100,100),rel=(2,1))])
        self.assertTrue(pg.mouse.get_visible())

    def test_wind_moves_hair_and_cape_but_not_face_or_hand(self):
        g=self.g
        for name,hero in g.menu.heroes.items():
            origin=hero.still.get_rect(midbottom=g.canvas.point((970,670)))
            def sample(ms,hero=hero,origin=origin):
                g.native_canvas.begin()
                hero.draw(g.canvas,ms)
                return [pg.image.tobytes(g.native_canvas.surface.subsurface(pg.Rect(r).move(origin.topleft)),'RGB')
                        for r in [(182,28,44,40),(20,280,95,100),(240,24,60,55),(176,300,30,30)]]
            with self.subTest(name=name):
                self.assertGreater(hero.still.get_at((204,218)).a,240)
                start=sample(0);later=sample(1000)
                self.assertEqual(start,sample(4000))
                self.assertNotEqual(start[0],later[0])
                self.assertNotEqual(start[1],later[1])
                self.assertEqual(start[2:],later[2:])

    def test_jenny_calf_stays_fixed_through_the_whole_wind_loop(self):
        self.assert_calf_stays_fixed('jenny',((175,405,36,20),(158,425,53,15),(148,440,63,22)))

    def test_jack_calf_stays_fixed_through_the_whole_wind_loop(self):
        self.assert_calf_stays_fixed('jack',((168,405,48,20),(153,425,60,15),(142,440,68,22)))

    def assert_calf_stays_fixed(self,name,rectangles):
        from jumpingjack.menu_wind import FRAMES,PERIOD_MS
        g=self.g;hero=g.menu.heroes[name]
        for small,image in ((False,hero.still),(True,hero.small)):
            origin=image.get_rect(midbottom=g.canvas.point((970,670)))
            scale=image.get_height()/hero.still.get_height()
            # Follow the angled leg across the bottom edge of the animated patch.
            regions=[pg.Rect(*(round(v*scale) for v in rect)).move(origin.topleft)
                     for rect in rectangles]
            for frame in range(FRAMES):
                g.native_canvas.begin()
                hero.draw(g.canvas,(frame*PERIOD_MS+FRAMES-1)//FRAMES,small=small)
                pixels=[pg.image.tobytes(g.native_canvas.surface.subsurface(r),'RGB') for r in regions]
                if frame==0:reference=pixels
                else:self.assertEqual(pixels,reference,(small,frame))

    def test_character_selector_animates_both_portraits_regardless_of_focus(self):
        g=self.g;g.enter_menu('character')
        def capture(ms):
            with patch.object(pg.time,'get_ticks',return_value=ms):
                g.menu.draw(g)
            return [pg.image.tobytes(g.native_canvas.surface.subsurface(
                pg.Rect(0,0,320,450).move(g.canvas.point((r.centerx,504))).move(-160,-450)),'RGB')
                for r in g.menu.rectangles('character')]
        for focus in (0,1):
            g.menu.selected['character']=focus
            start=capture(0);later=capture(1000)
            for a,b in zip(start,later):self.assertNotEqual(a,b)
            self.assertEqual(start,capture(4000))
            self.assertEqual(g.menu.selected['character'],focus)

    def test_connected_label_is_below_the_hero_on_the_title_screen(self):
        g=self.g;g.pad=PadSnapshot(connected=True)
        with patch.object(g,'text',wraps=g.text) as text:
            g.draw(1,present=False)
        labels=[call for call in text.call_args_list if call.args[0]=='MANETTE CONNECTÉE']
        self.assertEqual(len(labels),1);self.assertEqual(labels[0].args[1],(970,688))

    def test_connection_loss_pauses_before_physics_and_reconnection_does_not_resume(self):
        g=self.g;g.state='play';g.pad=PadSnapshot(connected=True)
        before=(g.elapsed,g.hero.x,g.hero.y,g.energy.value,g.lives)
        self.run_events(pad=PadSnapshot(),frames=2)
        self.assertEqual(g.state,'pause');self.assertTrue(g.controller_lost)
        self.assertEqual(before,(g.elapsed,g.hero.x,g.hero.y,g.energy.value,g.lives))
        self.assertFalse(g.pending_jump);self.assertFalse(g.pending_fire)
        g.handle_pad(PadSnapshot(connected=True));self.assertEqual(g.state,'pause')
        self.assertFalse(g.controller_lost)
        g.handle_pad(PadSnapshot(connected=True,confirm_pressed=True,jump_pressed=True))
        self.assertEqual(g.state,'play');self.assertFalse(g.pending_jump)

    def test_reconnection_clears_warning_consumes_held_start_and_stays_resumed_afterwards(self):
        g=self.g;g.state='play';g.handle_pad(PadSnapshot(connected=True))
        g.handle_pad(PadSnapshot(disconnected=True));self.assertTrue(g.controller_lost)
        g.handle_pad(PadSnapshot(connected=True,start_pressed=True,confirm_pressed=True))
        self.assertEqual(g.state,'pause');self.assertFalse(g.controller_lost)
        with patch.object(g,'text',wraps=g.text) as text:g.draw(1,present=False)
        self.assertFalse(any('Manette déconnectée' in call.args[0] for call in text.call_args_list))
        g.handle_pad(PadSnapshot(connected=True))
        g.handle_pad(PadSnapshot(connected=True,start_pressed=True))
        self.assertEqual(g.state,'play')
        for _ in range(10):g.handle_pad(PadSnapshot(connected=True))
        self.assertEqual(g.state,'play');self.assertFalse(g.controller_lost)

    def test_loss_with_another_pad_connected_ignores_same_frame_confirm(self):
        g=self.g;g.state='play';g.pad=PadSnapshot(connected=True)
        g.pending_jump=g.pending_fire=True
        g.handle_pad(PadSnapshot(connected=True,disconnected=True,confirm_pressed=True,start_pressed=True))
        self.assertEqual(g.state,'pause');self.assertFalse(g.pending_jump);self.assertFalse(g.pending_fire)
        g.draw(1,present=False)

    def test_keyboard_only_play_and_existing_menus_are_unaffected_by_missing_controller(self):
        g=self.g;g.state='play';g.handle_pad(PadSnapshot());self.assertEqual(g.state,'play')
        for page in ('title','settings','save','load','overwrite','pause','win','game_over'):
            g.state=page;g.handle_pad(PadSnapshot(disconnected=True))
            self.assertEqual(g.state,page)

    def test_menu_render_does_not_create_texts_or_advance_gameplay(self):
        g=self.g;g.prepare_rendering();texts=set(g.text_cache)
        before=(g.elapsed,g.lives,g.hero.x,g.hero.y)
        with patch('jumpingjack.main.pg.font.SysFont',side_effect=AssertionError('lazy font')):
            for page in g.menu.selected:
                if page=='win':continue  # Results include dynamic counters, unlike static menu pages.
                g.state=page
                for index in range(len(g.menu.rectangles(page))):
                    g.menu.selected[page]=index;g.draw(1,present=False)
            g.sound_on=False;g.show_fps=True;g.gamepads.rumble_enabled=False
            g.state='settings';g.draw(1,present=False)
        self.assertEqual(texts,set(g.text_cache));self.assertEqual(before,(g.elapsed,g.lives,g.hero.x,g.hero.y))


    def test_arrows_on_a_muted_volume_start_from_the_shown_zero(self):
        g=self.g;g.state='settings';g.settings.sound_volume=70;g.settings.music_volume=50
        for index,kind in ((3,'sound'),(8,'music')):
            g.menu.selected['settings']=index;g.menu_action('activate')
            self.assertEqual(g.menu.values(g)[index],'0 %')
            g.menu_action('left');self.assertEqual(g.menu.values(g)[index],'0 %')
            self.assertEqual(getattr(g.settings,kind+'_volume'),70 if kind=='sound' else 50)
            g.menu_action('right');self.assertEqual(g.menu.values(g)[index],'10 %')

    def test_pause_new_game_is_named_apart_from_the_restart_level_key(self):
        from jumpingjack.menu import LABELS
        self.assertIn('Nouvelle partie',LABELS['pause']);self.assertNotIn('Recommencer',LABELS['pause'])
        g=self.g;g.start_level(3);g.state='play';g.enter_menu('pause')
        g.menu.selected['pause']=LABELS['pause'].index('Nouvelle partie')
        self.assertTrue(g.menu.needs_hold('pause'))
        g.menu_action('activate',confirmed=True);self.assertEqual(g.level_id,1)

    def test_pause_does_not_repeat_the_world_name_under_the_hud(self):
        g=self.g;g.start_level(1);g.state='play';g.enter_menu('pause')
        drawn=[]
        with patch.object(g,'text',side_effect=lambda text,*a,**k:drawn.append(text)):g.menu.draw(g,'pause')
        self.assertNotIn('LES SABLES D’HORUS',drawn)
        drawn.clear()
        with patch.object(g,'text',side_effect=lambda text,*a,**k:drawn.append(text)):g.menu.draw(g,'title')
        self.assertIn('LES SABLES D’HORUS',drawn)

    def test_back_on_the_handoff_screen_is_silent_and_stays(self):
        g=self.g;g.state='handoff'
        with patch.object(g,'menu_sound') as sound:g.menu_action('back')
        self.assertEqual(g.state,'handoff');sound.assert_not_called()

    def test_a_click_on_game_over_acts_on_its_buttons_and_anywhere_in_a_match(self):
        g=self.g;g.state='game_over';g.run_score_handled=True;g.menu.selected['game_over']=1
        button=g.menu.rectangles('game_over')[0]
        with patch.object(g,'continue_or_restart') as proceed,patch.object(g,'menu_pointer',side_effect=lambda p:p):
            self.run_events([pg.event.Event(pg.MOUSEBUTTONDOWN,pos=(640,650),button=1)])
            proceed.assert_not_called()
            self.run_events([pg.event.Event(pg.MOUSEBUTTONDOWN,pos=button.center,button=1)])
            proceed.assert_called_once();self.assertEqual(g.menu.selected['game_over'],0)
            g.hotseat=MagicMock()
            try:self.run_events([pg.event.Event(pg.MOUSEBUTTONDOWN,pos=(640,650),button=1)])
            finally:g.hotseat=None
            self.assertEqual(proceed.call_count,2)


    def test_holding_back_on_the_title_quits_and_a_tap_only_selects_quit(self):
        g=self.g;g.menu_key(pg.K_ESCAPE)
        self.assertEqual(g.menu.selected['title'],len(g.menu.rectangles('title'))-1)
        class Keys:
            def __init__(self,down):self.down=down
            def __getitem__(self,key):return self.down and key==pg.K_ESCAPE
        g.update_menu_hold(.3,Keys(False));self.assertFalse(g.quit_requested)
        g.menu_key(pg.K_ESCAPE)
        for _ in range(10):g.update_menu_hold(.1,Keys(True))
        self.assertTrue(g.quit_requested)

    def test_short_footer_names_only_the_device_in_use(self):
        g=self.g;g.input_device='keyboard'
        keyboard=g.bindings.hint('↑ ↓ / Stick  Choisir     Entrée / A  Valider     Échap / B  Quitter','fr',g.hint_device())
        self.assertTrue(keyboard.startswith('↑ ↓  Choisir'));self.assertNotIn('Stick',keyboard);self.assertIn('(maintenir)',keyboard)
        g.input_device='pad'
        pad=g.bindings.hint('↑ ↓ / Stick  Choisir     Entrée / A  Valider     Échap / B  Retour','fr',g.hint_device())
        self.assertNotIn('Entrée',pad);self.assertTrue(pad.startswith('↑ ↓  Choisir'))

    def test_held_arrow_stops_at_the_end_of_the_list(self):
        g=self.g;g.menu.selected['title']=len(g.menu.rectangles('title'))-1
        g.menu_key(pg.K_DOWN,repeat=True);self.assertEqual(g.menu.selected['title'],len(g.menu.rectangles('title'))-1)
        g.menu_key(pg.K_DOWN);self.assertEqual(g.menu.selected['title'],0)

    def test_load_is_unavailable_without_a_save_and_the_title_names_the_last_save(self):
        g=self.g
        with patch.object(g.menu,'has_saves',return_value=False):
            g.menu.selected['title']=2;g.menu_action('activate')
        self.assertEqual(g.state,'title');self.assertEqual(g.menu.message,'Aucune sauvegarde pour l’instant.')
        from types import SimpleNamespace
        g.menu.slots=[SimpleNamespace(status='empty',timestamp='')]*5
        g.menu.slots[3]=SimpleNamespace(status='ready',timestamp='2026-12-17T10:00:00+00:00')
        g.menu.slot_rows=[('Emplacement 1','',''),('Emplacement 2','',''),('Emplacement 3','',''),('Emplacement 4 · Niveau 07 · 3 vies','',''),('Emplacement 5','','')]
        self.assertEqual(g.menu.last_save_line(),'Dernière sauvegarde : Emplacement 4 · Niveau 07 · 3 vies')

    def test_leaving_a_run_offers_its_high_score_first(self):
        from jumpingjack.high_scores import HighScores
        from jumpingjack.menu import LABELS
        g=self.g;g.high_scores=HighScores();g.score=800;g.state='play';g.enter_menu('pause')
        g.menu.selected['pause']=LABELS['pause'].index('Quitter');g.menu_action('activate',confirmed=True)
        self.assertEqual(g.state,'initials');self.assertFalse(g.quit_requested)
        g.menu_action('back');g.menu.selected['skip_score']=0;g.menu_action('activate')
        self.assertTrue(g.quit_requested)

    def test_every_menu_row_has_an_action_and_every_page_a_handler(self):
        from jumpingjack.menu import ITEMS,LABELS,ACTIONS,PAGES
        from jumpingjack.menu_flow import MenuFlow
        for page in ITEMS:
            self.assertEqual(len(ACTIONS[page]),len(LABELS[page]),page)
            self.assertTrue(all(isinstance(action,str) and action for action in ACTIONS[page]),page)
        # Initials and Commandes read their own keys before the generic dispatch.
        for page in PAGES:
            if page in ITEMS and page not in ('initials','controls'):self.assertTrue(hasattr(MenuFlow,'_menu_'+page) or page in MenuFlow.MENU_BACK,page)
        # An inserted row must not move the actions of the rows below it.
        g=self.g;g.enter_menu('title');g.menu.selected['title']=ACTIONS['title'].index('help')
        g.menu_action('activate');self.assertEqual(g.state,'help')
        g.menu_action('back');self.assertEqual(g.state,'title')

    def test_settings_panel_explains_the_selected_row_in_every_language(self):
        from jumpingjack.menu import SETTINGS_HELP,ACTIONS
        from jumpingjack.localization import translate,CODES
        self.assertEqual(set(SETTINGS_HELP),set(ACTIONS['settings']))
        for text in SETTINGS_HELP.values():
            for language in CODES[1:]:self.assertNotEqual(translate(text,language),text,(text,language))


if __name__=='__main__':unittest.main()
