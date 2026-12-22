import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.input_bindings import Bindings,GROUPS,defaults,retrobat,validated,key_token
from jumpingjack.gamepad import Gamepads,ControllerPad,PadSnapshot
from jumpingjack.main import Game,STEP
from jumpingjack.savegame import capture,SaveSlots
from jumpingjack.settings import Settings
from tests.test_gamepad import _FakeController


class Keys:
    def __init__(self,*held):self.held=set(held)
    def __getitem__(self,key):return key in self.held
    def __iter__(self):return iter([bool(self.held)])


class RetroBatBindingTests(unittest.TestCase):
    def test_preset_is_opt_in_and_original_assignments_are_kept(self):
        original=defaults();original['keyboard']['jump']=[pg.K_j]
        old=copy.deepcopy(original)
        profile=retrobat()
        self.assertEqual(validated(original),old)
        self.assertEqual(defaults()['pad']['restart'],['b:4'])
        self.assertEqual(profile['pad']['restart'],[])
        self.assertEqual(profile['keyboard']['jump'],defaults()['keyboard']['jump'])
        self.assertEqual(profile['keyboard']['fire'],[pg.K_f])
        self.assertEqual(validated(profile),profile)

    def test_all_controller_chords_and_release_latch(self):
        raw=_FakeController();pads=Gamepads(False);pads.bindings=Bindings(retrobat());pads.devices={7:ControllerPad(raw)}
        commands={0:'pause',1:'configuration',2:'quick_save',3:'quick_load',6:'quit',7:'fullscreen',8:'capture',
                  11:'slot_next',12:'slot_previous',13:'rewind',14:'fast_forward'}
        for button,action in commands.items():
            with self.subTest(action=action):
                raw.buttons.clear();pads.poll()
                raw.buttons[5]=True;raw.buttons[button]=True
                sample=pads.poll()
                self.assertIn(action,sample.actions_pressed)
                self.assertNotIn('jump',sample.actions_held);self.assertNotIn('fire',sample.actions_held)
                raw.buttons[5]=False
                released=pads.poll()
                self.assertFalse(released.start_pressed);self.assertFalse(released.jump_pressed)
                self.assertFalse(released.fire_pressed)
        raw.buttons.clear();pads.poll();raw.buttons[4]=True
        sample=pads.poll();self.assertIn('configuration',sample.actions_pressed);self.assertFalse(sample.back_pressed)

    def test_reassign_hotkey_chord_axes_and_device_isolation(self):
        raw=_FakeController();other=_FakeController();other.id=8
        b=Bindings(retrobat());b.data['pad']['hotkey']=['b:4'];b.data['pad']['quick_save']=['hk+a:4:+']
        pads=Gamepads(False);pads.bindings=b;pads.devices={7:ControllerPad(raw),8:ControllerPad(other)}
        raw.buttons[4]=True;other.axes[4]=32767
        self.assertNotIn('quick_save',pads.poll().actions_held)
        raw.axes[4]=32767
        self.assertIn('quick_save',pads.poll().actions_pressed)
        self.assertEqual(b.label('pad','quick_save'),'View + LT')

    def test_keyboard_modifier_priority_and_configurable_hotkey(self):
        b=Bindings(retrobat())
        self.assertTrue(b.key('configuration',pg.K_F12,pg.KMOD_LCTRL))
        self.assertFalse(b.key('capture',pg.K_F12,pg.KMOD_LCTRL))
        self.assertTrue(b.key('capture',pg.K_F12))
        b.data['keyboard']['rewind']=[f'hk+{pg.K_LEFT}']
        actions=b.keyboard_actions(Keys(pg.K_RCTRL,pg.K_LEFT))
        self.assertIn('rewind',actions);self.assertNotIn('left',actions)
        self.assertNotIn('rewind',b.keyboard_actions(Keys(pg.K_LEFT)))
        self.assertIn('configuration',b.keyboard_actions(Keys(pg.K_LCTRL,pg.K_F12)))
        self.assertNotIn('capture',b.keyboard_actions(Keys(pg.K_LCTRL,pg.K_F12)))

    def test_chord_validation_and_persistence(self):
        b=Bindings(retrobat());b.data['keyboard']['jump']=[key_token(pg.K_j,pg.KMOD_ALT)]
        self.assertEqual(validated(b.document()),b.document())
        for device,action,token in (('pad','hotkey','hk+b:0'),('pad','quit','hk+hk+b:6'),('keyboard','jump','k:16:42'),('keyboard','jump','hk+9999999999999')):
            data=b.document();data[device][action]=[token]
            self.assertEqual(validated(data)[device][action],defaults()[device][action])
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/'settings.json';settings=Settings(controls=b.document(),quick_slot=4)
            self.assertTrue(settings.save(path));self.assertEqual(Settings.load(path),settings)


class RetroBatGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.private=tempfile.TemporaryDirectory(prefix='jj-retrobat-');root=Path(cls.private.name)
        cls.g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
    @classmethod
    def tearDownClass(cls):cls.g.close();cls.private.cleanup()
    def setUp(self):
        g=self.g;g.new_game();g.state='play';g.pad=PadSnapshot();g.pending_world_intro=False
        g.bindings=Bindings(retrobat());g.gamepads.bindings=g.bindings;g.settings.controls=g.bindings.document()
        g.settings.quick_slot=0;g.saves=SaveSlots();g.quit_requested=False;g.attract.wake();g.attract.focused=True
        g.menu_gameplay_blocked=False

    def run_events(self,events,keys=()):
        g=self.g
        with patch.object(g,'close'),patch.object(g.pacer,'wait'),patch('jumpingjack.main.pg.event.get',return_value=events),\
             patch.object(g.gamepads,'poll',return_value=PadSnapshot()),patch('jumpingjack.main.pg.key.get_pressed',return_value=Keys(*keys)):
            g.run(frames=1)

    def test_real_event_priority_and_accelerated_jump_preserve_gameplay(self):
        g=self.g
        with patch.object(g.screenshots,'request') as screenshot:
            self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_F12,mod=pg.KMOD_CTRL)])
            screenshot.assert_not_called();self.assertEqual(g.state,'settings')
            g.resume_from_menu();g.menu_gameplay_blocked=False
            self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_F8,mod=0)])
            screenshot.assert_called_once()
        g.new_game();g.state='play';g.acc=STEP*4
        self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_SPACE,mod=0)],keys=(pg.K_SPACE,pg.K_l))
        self.assertLess(g.hero.vy,0);self.assertEqual(g.timeline.mode,1);self.assertTrue(g.time_assisted)
        g.new_game();g.state='play';g.acc=STEP*3;g.bindings.data['keyboard']['jump']=[key_token(pg.K_j,pg.KMOD_ALT)]
        self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_j,mod=pg.KMOD_ALT)],keys=(pg.K_LALT,pg.K_j))
        self.assertLess(g.hero.vy,0)

    def test_title_sequences_and_controls_screenshots_keep_working(self):
        g=self.g;g.enter_menu('title');before=g.sound_on
        for character in 'bos1':
            self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.key.key_code(character),unicode=character,mod=0)])
        self.assertEqual(g.state,'play');self.assertEqual(g.level_id,4);self.assertEqual(g.sound_on,before)
        g.enter_menu('controls');g.menu.controls.mode=None
        with patch.object(g.screenshots,'request') as screenshot:
            self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_F8,mod=0)])
        screenshot.assert_called_once()

    def test_quick_save_load_confirmations_and_shared_slot(self):
        g=self.g;g.complete_level();g.score=g.level_score=123
        g.system_key(pg.K_F7);self.assertEqual(g.settings.quick_slot,1)
        g.system_key(pg.K_F2);self.assertEqual(g.state,'win');self.assertEqual(g.saves.read(1).data['score'],123)
        g.score=g.level_score=456;g.system_key(pg.K_F2)
        self.assertEqual(g.state,'overwrite');self.assertEqual(g.menu.selected['overwrite'],1)
        g.menu_action('back');self.assertEqual(g.state,'win');self.assertEqual(g.saves.read(1).data['score'],123)
        g.system_key(pg.K_F2);g.menu.selected['overwrite']=0;g.menu_action('activate')
        self.assertEqual(g.state,'win');self.assertEqual(g.saves.read(1).data['score'],456)
        g.score=999;g.system_key(pg.K_F4);self.assertEqual(g.state,'load_confirm')
        g.menu_action('back');self.assertEqual(g.score,999);self.assertEqual(g.state,'win')
        g.system_key(pg.K_F4);g.menu.selected['load_confirm']=0;g.menu_action('activate')
        self.assertEqual(g.score,456);self.assertEqual((g.state,g.level_id),('play',2))
        self.assertIsNone(g.quick_operation);self.assertEqual(g.settings.quick_slot,1)
        g.system_key(pg.K_F2);self.assertEqual(g.state,'play');self.assertEqual(g.saves.read(1).data['level'],1)

    def test_save_failure_empty_load_and_disappearing_slot_preserve_run(self):
        g=self.g;g.score=567;g.system_key(pg.K_F4)
        self.assertEqual(g.state,'play');self.assertEqual(g.score,567)
        g.complete_level();score=g.score
        with patch.object(g.saves,'write',side_effect=OSError('read only')):g.system_key(pg.K_F2)
        self.assertEqual(g.state,'save');self.assertEqual(g.score,score);self.assertIsNone(g.quick_operation)
        g.enter_menu('win');g.system_key(pg.K_F2);g.system_key(pg.K_F4)
        self.assertEqual(g.state,'load_confirm');g.saves.memory.clear()
        g.menu.selected['load_confirm']=0;g.menu_action('activate')
        self.assertEqual(g.state,'win');self.assertEqual(g.score,score);self.assertIsNone(g.quick_operation)

    def test_main_menu_configuration_and_keyboard_navigation(self):
        g=self.g;g.system_key(pg.K_RETURN);self.assertEqual(g.state,'pause')
        g.menu_key(pg.K_x);self.assertEqual(g.state,'play')
        g.system_key(pg.K_F12,pg.KMOD_CTRL);self.assertEqual(g.state,'settings')
        g.system_key(pg.K_RETURN);self.assertEqual(g.state,'pause')
        g.enter_menu('title');g.menu_key(pg.K_x);self.assertEqual(g.state,'players')
        g.menu_key(pg.K_z);self.assertEqual(g.state,'title')
        g.menu.selected['title']=1;g.system_key(pg.K_RETURN)
        self.assertEqual(g.state,'title')

    def test_quit_needs_continuous_chord_and_release_never_pauses_or_confirms(self):
        g=self.g;g.handle_pad(PadSnapshot(actions_pressed=frozenset({'quit'}),actions_held=frozenset({'quit'})))
        self.assertEqual(g.state,'pause');self.assertFalse(g.quit_requested)
        g.update_menu_hold(.4,Keys());self.assertFalse(g.quit_requested)
        g.pad=PadSnapshot();g.update_menu_hold(.5,Keys());self.assertFalse(g.quit_requested)
        g.handle_pad(PadSnapshot(actions_pressed=frozenset({'quit'}),actions_held=frozenset({'quit'})))
        g.update_menu_hold(.8,Keys());self.assertTrue(g.quit_requested)

    def test_quit_focus_loss_and_disconnect_cancel_hold(self):
        g=self.g
        for lost in (PadSnapshot(disconnected=True),PadSnapshot()):
            g.state='play';g.pad=PadSnapshot(connected=True)
            g.handle_pad(PadSnapshot(connected=True,actions_pressed=frozenset({'quit'}),actions_held=frozenset({'quit'})))
            g.handle_pad(lost);g.update_menu_hold(1.,Keys());self.assertFalse(g.quit_requested)

    def test_keyboard_rewind_and_fast_forward_keep_score_exclusion(self):
        g=self.g
        for _ in range(24):g.advance_simulation(STEP,axis=1)
        before=g.hero.x
        actions=g.bindings.keyboard_actions(Keys(pg.K_BACKSPACE))
        g.keyboard_time_direction=int('fast_forward' in actions)-int('rewind' in actions)
        g.advance_simulation(.05);self.assertLess(g.hero.x,before);self.assertTrue(g.time_assisted)
        g.keyboard_time_direction=1;start=g.elapsed;g.advance_simulation(.05)
        self.assertAlmostEqual(g.elapsed-start,.15)
        g.complete_level();g.system_key(pg.K_F2);self.assertTrue(g.saves.read(0).data['time_assisted'])

    def test_profile_application_requires_confirmation_and_preserves_run_and_volumes(self):
        g=self.g;g.bindings=Bindings();g.bindings.data['keyboard']['jump']=[pg.K_j]
        g.score=777;g.settings.music_volume=37;before=capture(g)
        e=g.menu.controls;g.enter_menu('controls');e.mode='retrobat';e.dialog_choice=1
        e.action(g,'activate');self.assertEqual(g.bindings.data['keyboard']['jump'],[pg.K_j])
        e.mode='retrobat';e.dialog_choice=0;e.action(g,'activate')
        self.assertEqual(g.bindings.document(),retrobat());self.assertEqual(g.settings.music_volume,37)
        self.assertEqual(capture(g),before)

    def test_editor_captures_modifier_chords_without_triggering_shortcuts(self):
        g=self.g;e=g.menu.controls;g.enter_menu('controls');e.tab=3;e.cell=(3,1);e.begin(g)
        e.pad(g,PadSnapshot(mapped=True));e.pad(g,PadSnapshot(mapped=True,capture_inputs=frozenset({'b:5'})))
        self.assertEqual(e.mode,'capture')
        e.pad(g,PadSnapshot(mapped=True,capture_inputs=frozenset({'b:5','b:2'})))
        self.assertEqual(g.bindings.data['pad']['quick_save'],['hk+b:2']);self.assertEqual(g.saves.read(0).status,'empty')
        e.tab=2;e.cell=(6,0);e.begin(g)
        e.event(g,pg.event.Event(pg.KEYDOWN,key=pg.K_LCTRL,mod=pg.KMOD_LCTRL))
        self.assertEqual(e.mode,'capture')
        e.event(g,pg.event.Event(pg.KEYDOWN,key=pg.K_F12,mod=pg.KMOD_LCTRL))
        self.assertEqual(g.bindings.data['keyboard']['configuration'],[key_token(pg.K_F12,pg.KMOD_CTRL)])
        self.assertEqual(g.state,'controls')

    def test_sections_and_all_four_editor_tabs(self):
        g=self.g;g.enter_menu('controls');e=g.menu.controls;e.mode=None;e.tab=0
        for index in range(len(GROUPS)):
            self.assertEqual(e.tab,index);e.draw(g);g.system_key(pg.K_PAGEDOWN)
        self.assertEqual(e.tab,0)
        g.menu.help_origin='pause';g.enter_menu('help');g.menu.help_tab=0
        g.system_key(pg.K_PAGEDOWN);self.assertEqual(g.menu.help_tab,1)
        g.system_key(pg.K_PAGEUP);self.assertEqual(g.menu.help_tab,0)
        g.menu.origin='pause';g.enter_menu('controls')
        g.handle_pad(PadSnapshot(actions_pressed=frozenset({'pause'}),start_pressed=True))
        self.assertEqual(g.state,'pause')
        g.enter_menu('initials')
        with patch.object(g,'initials_action') as initials:
            g.handle_pad(PadSnapshot(actions_pressed=frozenset({'pause'}),start_pressed=True))
        initials.assert_called_once_with('submit')

    def test_hotseat_quick_save_preserves_both_runs_and_assistance(self):
        g=self.g;g.new_game(2);g.state='play';g.time_assisted=True;g.assisted_runs.add(g.run_id)
        g.complete_level();g.system_key(pg.K_F2);data=g.saves.read(0).data
        self.assertTrue(data['time_assisted']);self.assertFalse(data['hotseat']['runs'][1]['time_assisted'])
        g.hotseat.next_turn(g);g.resume_from_menu();g.system_key(pg.K_F4)
        g.menu.selected['load_confirm']=0;g.menu_action('activate')
        self.assertEqual(g.hotseat.active,0);self.assertTrue(g.time_assisted)
