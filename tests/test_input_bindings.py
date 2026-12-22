import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch,Mock
import pygame as pg
from jumpingjack.input_bindings import Bindings,defaults,validated
from jumpingjack.settings import Settings
from jumpingjack.gamepad import Gamepads,ControllerPad,JoystickPad,PadSnapshot
from tests.test_gamepad import _FakeController
from jumpingjack.main import Game,STEP


class BindingTests(unittest.TestCase):
    def test_controller_type_defaults_to_auto_and_rejects_bad_values(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'settings.json'
            for content in ('{}','{"controller_type":"unknown"}','{"controller_type":[]}'):
                path.write_text(content,encoding='utf8')
                self.assertEqual(Settings.load(path).controller_type,'auto')

    def test_controller_legends_follow_bindings_without_rewriting_them(self):
        from jumpingjack.pad_prompts import pad_style
        b=Bindings()
        b.data['pad'].update(confirm=['b:2'],cancel=['b:3'],quick_save=['hk+b:9'])
        saved=b.document()
        for model,confirm,cancel,fire,chord in (
                ('Xbox','X','Y','B / RT','Guide + LB'),
                ('DualSense','□','△','○ / R2','PS + L1'),
                ('Nintendo Switch Pro Controller','X','Y','B / ZR','Home + L')):
            b.style=pad_style(model)
            self.assertEqual(b.label('pad','fire'),fire)
            self.assertEqual(b.label('pad','quick_save'),chord)
            hint=b.hint('↑ ↓ / Stick  Choisir     Entrée / A  Valider     Échap / B  Retour','fr','pad')
            self.assertIn(confirm+'  Valider',hint)
            self.assertIn(cancel+'  Retour',hint)
            self.assertEqual(b.document(),saved)

    def test_bad_preferences_do_not_remove_commands_or_accept_unsafe_tokens(self):
        value={'keyboard':{'jump':['bad',True,{},-1,2**40],'fire':[pg.K_j],'down':[]},'pad':{'fire':['a:90:+'],'jump':['b:2']}}
        result=validated(value)
        self.assertEqual(result['keyboard']['jump'],defaults()['keyboard']['jump'])
        self.assertEqual(result['keyboard']['fire'],[pg.K_j]);self.assertEqual(result['keyboard']['down'],[])
        self.assertEqual(result['pad']['fire'],defaults()['pad']['fire']);self.assertEqual(result['pad']['jump'],['b:2'])
        a=Bindings();b=Bindings();a.data['keyboard']['jump'].clear();self.assertTrue(b.data['keyboard']['jump'])

    def test_settings_round_trip_and_failed_write_keep_previous_controls(self):
        with tempfile.TemporaryDirectory() as temporary:
            path=Path(temporary)/'settings.json';settings=Settings();settings.controls['keyboard']['jump']=[pg.K_j]
            self.assertTrue(settings.save(path));self.assertEqual(Settings.load(path),settings)
            settings.controls['pad']['fire']=['a:4:+']
            with patch('jumpingjack.atomic_io.os.replace',side_effect=OSError('read only')):self.assertFalse(settings.save(path))
            self.assertEqual(Settings.load(path).controls['pad']['fire'],defaults()['pad']['fire'])

    def test_configured_controller_buttons_axes_edges_and_menu_hysteresis(self):
        bindings=Bindings();bindings.data['pad']['fire']=['b:2'];bindings.data['pad']['jump']=['a:4:+']
        bindings.data['pad']['menu_down']=['a:3:+']
        raw=_FakeController();pads=Gamepads(False);pads.bindings=bindings;pads.devices={7:ControllerPad(raw)}
        raw.buttons[pg.CONTROLLER_BUTTON_B]=True
        self.assertFalse(pads.poll().fire_pressed)
        raw.buttons[pg.CONTROLLER_BUTTON_X]=True
        self.assertTrue(pads.poll().fire_pressed);self.assertFalse(pads.poll().fire_pressed)
        raw.axes[pg.CONTROLLER_AXIS_TRIGGERLEFT]=26000
        sample=pads.poll();self.assertTrue(sample.jump_pressed);self.assertIn('a:4:+',sample.capture_inputs)
        raw.axes[pg.CONTROLLER_AXIS_RIGHTY]=17000
        self.assertEqual(pads.poll().menu_axis,0)
        raw.axes[pg.CONTROLLER_AXIS_RIGHTY]=25000;self.assertEqual(pads.poll().menu_axis,1)
        raw.axes[pg.CONTROLLER_AXIS_RIGHTY]=13000;self.assertEqual(pads.poll().menu_axis,1)
        raw.axes[pg.CONTROLLER_AXIS_RIGHTY]=0;self.assertEqual(pads.poll().menu_axis,0)

    def test_conflicts_separate_gameplay_and_menus_but_include_global_shortcuts(self):
        b=Bindings()
        self.assertIn('jump',b.conflicts('keyboard','fire',pg.K_SPACE))
        self.assertNotIn('confirm',b.conflicts('keyboard','jump',pg.K_SPACE))
        self.assertNotIn('glide',b.conflicts('keyboard','jump',pg.K_SPACE))
        self.assertIn('capture',b.conflicts('keyboard','fire',pg.K_F12))

    def test_joystick_fallback_uses_the_same_configured_hat_and_trigger_bindings(self):
        joy=Mock();joy.get_instance_id.return_value=11;joy.get_name.return_value='Fallback';joy.get_init.return_value=True
        joy.get_numbuttons.return_value=8;joy.get_button.return_value=False;joy.get_numaxes.return_value=6;joy.get_numhats.return_value=1
        axes={};hat=[0,0];joy.get_axis.side_effect=lambda i:axes.get(i,0.);joy.get_hat.side_effect=lambda i:tuple(hat)
        b=Bindings();b.data['pad']['fire']=['b:14'];b.data['pad']['jump']=['a:4:+']
        pads=Gamepads(False);pads.bindings=b;pads.devices={11:JoystickPad(joy)}
        hat[0]=1;self.assertTrue(pads.poll().fire_pressed)
        axes[2]=.9;self.assertTrue(pads.poll().jump_pressed)


class RebindingGameTests(unittest.TestCase):
    def test_manual_controller_type_survives_reconnect_and_preserves_bindings(self):
        from jumpingjack.controls_menu import TYPE_BOX
        g=self.g;e=g.menu.controls
        g.pad=PadSnapshot(name='DualSense',connected=True)
        g.bindings.data['pad']['jump']=['b:2']
        saved=g.bindings.document()
        e.key(g,pg.K_UP)
        self.assertEqual(e.rectangles()[e.selected],TYPE_BOX)
        e.key(g,pg.K_RIGHT)
        self.assertEqual(g.bindings.label('pad','jump'),'X')
        g.handle_pad(PadSnapshot(name='Xbox',connected=True,menu_horizontal=1))
        self.assertEqual(Settings.load(g.settings_path).controller_type,'playstation')
        g.handle_pad(PadSnapshot())
        self.assertEqual(g.bindings.label('pad','jump'),'□')
        g.handle_pad(PadSnapshot(name='Xbox',connected=True,confirm_pressed=True))
        self.assertEqual(g.bindings.label('pad','pause'),'+')
        self.assertEqual(g.bindings.document(),saved)
        for x,mode in ((TYPE_BOX.left+20,'playstation'),(TYPE_BOX.right-20,'nintendo'),(TYPE_BOX.right-20,'auto')):
            e.event(g,pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=g.canvas.point((x,TYPE_BOX.centery))))
            self.assertEqual(Settings.load(g.settings_path).controller_type,mode)
        self.assertEqual(g.bindings.label('pad','pause'),'Start')
        g.handle_pad(PadSnapshot(name='DualSense',connected=True))
        self.assertEqual(g.bindings.label('pad','pause'),'Options')

    def test_switching_pads_refreshes_cached_help_and_controls(self):
        g=self.g
        for model,start in (('DualSense','Options'),('Nintendo Switch Pro Controller','+'),('Xbox','Start')):
            g.handle_pad(PadSnapshot(name=model,connected=True,activity=True))
            self.assertEqual(g.bindings.label('pad','pause'),start)
            for view,args in ((g.menu.controls,()),(g.menu.help,(1,1))):
                old=view.panels[0]
                view.draw(g,*args)
                self.assertIsNot(old,view.panels[0])
                current=view.panels[0]
                view.draw(g,*args)
                self.assertIs(current,view.panels[0])

    @classmethod
    def setUpClass(cls):
        cls.private=tempfile.TemporaryDirectory(prefix='jj-bindings-test-');p=Path(cls.private.name)
        cls.g=Game(True,settings_path=p/'settings',saves_path=p/'saves',highscores_path=p/'scores')
    @classmethod
    def tearDownClass(cls):cls.g.close();cls.private.cleanup()
    def setUp(self):
        g=self.g;g.bindings=Bindings();g.gamepads.bindings=g.bindings;g.settings.controls=g.bindings.document()
        g.new_game();g.pad=PadSnapshot();g.pending_world_intro=False;g.attract.wake();g.enter_menu('controls')
        e=g.menu.controls;e.tab=0;e.cell=(0,0);e.selected=3;e.mode=None;e.previous_pad=frozenset();e.wait_key=None;e.prepare(g)
    def run_events(self,events,keys=None):
        g=self.g
        class Keys:
            def __getitem__(self,key):return key in (keys or ())
            def __iter__(self):return iter([bool(keys)])
        with patch.object(g,'close'),patch.object(g.pacer,'wait'),patch('jumpingjack.main.pg.event.get',return_value=events),patch.object(g.gamepads,'poll',return_value=PadSnapshot()),patch('jumpingjack.main.pg.key.get_pressed',return_value=Keys()):g.run(frames=1)

    def test_capture_function_key_is_consumed_and_conflict_can_swap(self):
        g=self.g;e=g.menu.controls;e.cell=(6,0);e.selected=15;e.begin(g)
        with patch.object(g.screenshots,'request') as screenshot:self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_F12,unicode='',repeat=False)])
        screenshot.assert_not_called();self.assertEqual(e.mode,'conflict')
        e.dialog_choice=0;e.action(g,'activate')
        self.assertEqual(g.bindings.data['keyboard']['fire'],[pg.K_F12])
        self.assertEqual(g.bindings.data['keyboard']['capture'],[pg.K_f])
        self.assertEqual(Settings.load(g.settings_path).controls,g.bindings.document())

    def test_assign_keyboard_and_pad_capture_waits_for_release(self):
        g=self.g;e=g.menu.controls;e.cell=(6,0);e.begin(g);e.key(g,pg.K_j)
        self.assertEqual(g.bindings.data['keyboard']['fire'],[pg.K_j])
        e.cell=(6,1);e.begin(g)
        held=PadSnapshot(mapped=True,capture_inputs=frozenset({'b:0'}))
        e.pad(g,held);self.assertEqual(e.mode,'capture')
        e.pad(g,PadSnapshot(mapped=True));e.pad(g,PadSnapshot(mapped=True,capture_inputs=frozenset({'a:4:+'})))
        self.assertIsNone(e.mode);self.assertEqual(g.bindings.data['pad']['fire'],['a:4:+'])
        e.begin(g);e.pad(g,PadSnapshot(disconnected=True));self.assertIsNone(e.mode)

    def test_reset_restores_both_devices_without_touching_other_settings_or_run(self):
        g=self.g;e=g.menu.controls;g.bindings.data['keyboard']['fire']=[pg.K_j];g.bindings.data['pad']['fire']=['b:2']
        g.score=4567;g.cycle=3;g.settings.music_volume=37;before=(g.score,g.cycle,g.lives,g.hero.x)
        e.mode='reset';e.dialog_choice=0;e.action(g,'activate')
        self.assertEqual(g.bindings.document(),defaults());self.assertEqual(g.settings.music_volume,37)
        self.assertEqual(before,(g.score,g.cycle,g.lives,g.hero.x))

    def test_new_keyboard_keys_move_jump_shoot_and_pause_in_real_loop(self):
        g=self.g;g.bindings.data['keyboard']['right']=[pg.K_l];g.bindings.data['keyboard']['jump']=[pg.K_j]
        g.bindings.data['keyboard']['fire']=[pg.K_k];g.bindings.data['keyboard']['pause']=[pg.K_p]
        g.resume_from_menu();g.menu_gameplay_blocked=False
        # Feed enough accumulated time for real physics without relying on wall time.
        g.acc=STEP*3;self.run_events([],keys={pg.K_l});self.assertGreater(g.hero.vx,0)
        self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_p,unicode='p')]);self.assertEqual(g.state,'pause')
        g.menu_key(pg.K_p);self.assertEqual(g.state,'play');g.menu_gameplay_blocked=False
        with patch.object(g,'update',wraps=g.update) as update:
            g.acc=STEP*2;self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_j,unicode='j'),pg.event.Event(pg.KEYDOWN,key=pg.K_k,unicode='k')])
            self.assertTrue(any(c.args[3] and c.args[5] for c in update.call_args_list))

    def test_all_editor_tabs_and_dialogs_draw_without_resource_creation(self):
        g=self.g;e=g.menu.controls
        with patch('jumpingjack.controls_menu.pg.transform.smoothscale',side_effect=AssertionError('runtime transform')):
            for tab in range(3):e.tab=tab;e.draw(g)
        e.tab=0;e.cell=(0,0);e.begin(g)
        with patch('jumpingjack.controls_menu.pg.transform.smoothscale',side_effect=AssertionError('runtime transform')):e.draw(g)
        g.attract.update(30);self.assertFalse(g.attract.active)

    def test_separate_glide_and_single_key_drop_reach_real_physics(self):
        g=self.g;g.bindings.data['keyboard']['glide']=[pg.K_g];g.bindings.data['keyboard']['drop']=[pg.K_n]
        g.resume_from_menu();g.menu_gameplay_blocked=False
        g.hero.y=g.hero.py=300;g.hero.vy=100;g.hero.grounded=False
        g.acc=STEP*2;self.run_events([],keys={pg.K_g});self.assertTrue(g.hero.floating)
        g.acc=STEP*2;self.run_events([],keys={pg.K_SPACE});self.assertFalse(g.hero.floating)
        with patch.object(g,'update',wraps=g.update) as update:
            g.acc=STEP*2;self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_n,unicode='n')])
            self.assertTrue(any(c.args[3] and c.args[4] for c in update.call_args_list))

    def test_remapped_confirm_repeat_does_not_activate_a_second_menu(self):
        g=self.g;g.bindings.data['keyboard']['confirm']=[pg.K_v]
        g.enter_menu('title');g.menu.selected['title']=0
        self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_v,unicode='v',repeat=True)])
        self.assertEqual(g.state,'title')
        self.run_events([pg.event.Event(pg.KEYDOWN,key=pg.K_v,unicode='v',repeat=False)])
        self.assertEqual(g.state,'players')
