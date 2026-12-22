import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch,Mock
import pygame as pg
from jumpingjack.gamepad import (
    ControllerPad, Gamepads, JoystickPad, PadButtons, PadSnapshot,
    merge_axis, stick_axis, trigger_held,MenuStick,
)
from jumpingjack.main import Game, Hero, STEP


class RumbleDurationTests(unittest.TestCase):
    def test_custom_duration_keeps_intensity_and_respects_disabled_setting(self):
        pads=Gamepads(False);device=Mock();device.attached.return_value=True
        device.rumble.return_value=True;pads.devices={1:device}
        self.assertTrue(pads.rumble('death',duration=1750))
        device.rumble.assert_called_once_with(1.,1.,1750)
        device.rumble.reset_mock();pads.rumble_enabled=False
        self.assertFalse(pads.rumble('death',duration=1350));device.rumble.assert_not_called()
        pads.rumble_enabled=True;pads.rumble('death')
        device.rumble.assert_called_once_with(1.,1.,400)


class AxisTests(unittest.TestCase):
    def test_menu_stick_has_hysteresis_and_dominant_axis_lock(self):
        stick=MenuStick()
        for value in (.2,.3,.5,.59):self.assertEqual(stick.sample(0.,value),(0,0))
        self.assertEqual(stick.sample(.2,.7),(0,1))
        for x,y in ((.7,.55),(.1,.4),(-.8,.36)):
            self.assertEqual(stick.sample(x,y),(0,1))
        self.assertEqual(stick.sample(0.,.3),(0,0))
        self.assertEqual(stick.sample(-.8,.2),(-1,0))
        self.assertEqual(stick.sample(-.2,0.),(0,0))

    def test_menu_thresholds_do_not_change_gameplay_axis(self):
        raw=_FakeController();pad=ControllerPad(raw)
        raw.axes[pg.CONTROLLER_AXIS_LEFTX]=16000
        sample=pad.sample();self.assertEqual(sample.axis,1);self.assertEqual(sample.menu_horizontal,0)
        raw.axes[pg.CONTROLLER_AXIS_LEFTY]=25000
        sample=pad.sample();self.assertEqual(sample.menu_axis,1);self.assertEqual(sample.menu_horizontal,0)
        raw.buttons[pg.CONTROLLER_BUTTON_DPAD_LEFT]=True
        sample=pad.sample();self.assertEqual(sample.menu_horizontal,-1);self.assertEqual(sample.menu_axis,0)
    def test_deadzone_and_full_tilt(self):
        self.assertEqual(stick_axis(0),0)
        self.assertEqual(stick_axis(8000),0)
        self.assertEqual(stick_axis(-8000),0)
        self.assertEqual(stick_axis(12000),1)
        self.assertEqual(stick_axis(-12000),-1)
        self.assertEqual(stick_axis(32767),1)
        self.assertEqual(stick_axis(-32768),-1)

    def test_normalized_floats(self):
        self.assertEqual(stick_axis(0.2),0)
        self.assertEqual(stick_axis(0.5),1)
        self.assertEqual(stick_axis(-0.9),-1)

    def test_trigger_rest_is_not_a_press(self):
        self.assertFalse(trigger_held(0))
        self.assertFalse(trigger_held(-32768))
        self.assertTrue(trigger_held(20000))
        self.assertTrue(trigger_held(0.8))

    def test_opposite_directions_cancel(self):
        self.assertEqual(merge_axis(1,-1),0)
        self.assertEqual(merge_axis(-1,0),-1)
        self.assertEqual(merge_axis(1,1),1)


class _FakeController:
    def __init__(self):
        self.buttons={}
        self.axes={pg.CONTROLLER_AXIS_LEFTX:0,pg.CONTROLLER_AXIS_TRIGGERRIGHT:0}
        self.id=7
        self.name='Manette test'
        self.alive=True

    def attached(self):return self.alive
    def get_axis(self,axis):return self.axes.get(axis,0)
    def get_button(self,button):return self.buttons.get(button,0)
    def quit(self):self.alive=False


class MappingTests(unittest.TestCase):
    def test_prompts_follow_the_last_used_controller(self):
        pads=Gamepads(False)
        first=_FakeController();first.name='Xbox Controller'
        second=_FakeController();second.name='DualSense Wireless Controller';second.id=8
        pads.devices={7:ControllerPad(first),8:ControllerPad(second)}
        self.assertEqual(pads.poll().name,first.name)
        first.axes[0]=30000
        self.assertEqual(pads.poll().name,first.name)
        second.buttons[pg.CONTROLLER_BUTTON_X]=1
        self.assertEqual(pads.poll().name,second.name)
        second.buttons.clear()
        self.assertEqual(pads.poll().name,second.name)
        second.alive=False
        self.assertEqual(pads.poll().name,first.name)

    def test_standard_controller_buttons(self):
        raw=_FakeController()
        raw.axes[pg.CONTROLLER_AXIS_LEFTX]=-20000
        raw.buttons[pg.CONTROLLER_BUTTON_A]=1
        sample=ControllerPad(raw).sample()
        self.assertEqual(sample.axis,-1)
        self.assertTrue(sample.jump)
        self.assertFalse(sample.start)
        raw.buttons[pg.CONTROLLER_BUTTON_A]=0
        raw.buttons[pg.CONTROLLER_BUTTON_DPAD_RIGHT]=1
        raw.buttons[pg.CONTROLLER_BUTTON_START]=1
        raw.buttons[pg.CONTROLLER_BUTTON_RIGHTSHOULDER]=1
        raw.axes[pg.CONTROLLER_AXIS_LEFTX]=0
        sample=ControllerPad(raw).sample()
        self.assertEqual(sample.axis,1)
        self.assertTrue(sample.start)
        self.assertTrue(sample.sound)
        self.assertFalse(sample.jump)

    def test_generic_joystick_uses_xbox_indexes(self):
        class Joy:
            def get_instance_id(self):return 3
            def get_name(self):return 'Générique'
            def get_init(self):return True
            def get_numaxes(self):return 6
            def get_numbuttons(self):return 10
            def get_numhats(self):return 1
            def get_axis(self,index):return 0
            def get_button(self,index):return index in (6,9)
            def get_hat(self,index):return (-1,1)
            def quit(self):pass
        sample=JoystickPad(Joy()).sample()
        self.assertEqual(sample.axis,-1)
        self.assertTrue(sample.jump)
        self.assertTrue(sample.back)
        self.assertTrue(sample.start)

    def test_press_is_an_edge_and_hold_stays_down(self):
        class Fake:
            name='Test'
            def __init__(self):self.jump=False;self.axis=0
            def attached(self):return True
            def sample(self):return PadButtons(self.axis,self.jump,False,False,False)
            def close(self):pass
        fake=Fake()
        pads=Gamepads(autodetect=False)
        pads.devices[1]=fake
        fake.axis=1
        fake.jump=True
        first=pads.poll()
        second=pads.poll()
        self.assertTrue(first.jump_pressed)
        self.assertTrue(first.jump_held)
        self.assertEqual(first.axis,1)
        self.assertFalse(second.jump_pressed)
        self.assertTrue(second.jump_held)
        fake.jump=False
        pads.poll()
        fake.jump=True
        self.assertTrue(pads.poll().jump_pressed)


class DisconnectionTests(unittest.TestCase):
    def test_unannounced_detachment_is_reported_once_and_clears_held_buttons(self):
        raw=_FakeController();pads=Gamepads(False);pads.devices={7:ControllerPad(raw)}
        raw.buttons[pg.CONTROLLER_BUTTON_A]=True
        self.assertTrue(pads.poll().jump_held)
        raw.alive=False;lost=pads.poll()
        self.assertFalse(lost.connected);self.assertTrue(lost.disconnected);self.assertFalse(lost.jump_held)
        self.assertEqual(pads.devices,{})
        self.assertFalse(pads.poll().disconnected)

    def test_sampling_failure_is_a_lost_connection(self):
        raw=_FakeController();pads=Gamepads(False);pads.devices={7:ControllerPad(raw)}
        self.assertTrue(pads.poll().connected)
        with patch.object(raw,'get_axis',side_effect=pg.error('controller lost')):
            sample=pads.poll()
        self.assertTrue(sample.disconnected);self.assertFalse(sample.connected)

    def test_removal_event_survives_refresh_even_when_another_pad_is_connected(self):
        raw=_FakeController();pads=Gamepads(False);pads.devices={7:ControllerPad(raw)}
        self.assertTrue(pads.poll().connected)
        with patch.object(pads,'_ensure',return_value=True),patch('jumpingjack.gamepad.pg.joystick.get_count',return_value=0):
            pads.refresh()
        replacement=_FakeController();replacement.id=8;pads.devices={8:ControllerPad(replacement)}
        sample=pads.poll()
        self.assertTrue(sample.connected);self.assertTrue(sample.disconnected)
        self.assertFalse(pads.poll().disconnected)

    def test_reopening_the_same_controller_during_refresh_is_not_a_disconnection(self):
        raw=_FakeController();pads=Gamepads(False);pads.devices={7:ControllerPad(raw)}
        self.assertTrue(pads.poll().connected);raw.alive=False
        replacement=_FakeController()
        probe=type('Probe',(),{'get_instance_id':lambda self:7})()
        with patch.object(pads,'_ensure',return_value=True),\
             patch('jumpingjack.gamepad.pg.joystick.get_count',return_value=1),\
             patch('jumpingjack.gamepad.pg.joystick.Joystick',return_value=probe),\
             patch.object(pads,'_open',return_value=ControllerPad(replacement)):
            pads.refresh();pads.refresh()
        sample=pads.poll()
        self.assertTrue(sample.connected);self.assertFalse(sample.disconnected)
        self.assertFalse(pads.poll().disconnected)

    def test_unready_new_controller_cannot_generate_a_false_loss_on_reconnect(self):
        raw=_FakeController();pads=Gamepads(False);pads.devices={7:ControllerPad(raw)}
        with patch.object(raw,'get_axis',side_effect=pg.error('not ready yet')):
            sample=pads.poll()
        self.assertFalse(sample.connected);self.assertFalse(sample.disconnected)
        replacement=_FakeController();pads.devices={7:ControllerPad(replacement)}
        self.assertTrue(pads.poll().connected);self.assertFalse(pads.poll().disconnected)


class GamepadGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):pg.quit()
    def setUp(self):self.g.reset();self.g.state='play';self.g.hero.grounded=True;self.g.pad=PadSnapshot()

    def test_jump_button_arms_one_jump(self):
        self.g.handle_pad(PadSnapshot(jump_pressed=True,jump_held=True))
        self.assertTrue(self.g.pending_jump)
        self.g.update(STEP,0,True,self.g.pending_jump)
        self.assertLess(self.g.hero.vy,0)

    def test_start_pauses_and_a_resumes_without_jumping(self):
        self.g.handle_pad(PadSnapshot(start_pressed=True,jump_pressed=True,jump_held=True))
        self.assertEqual(self.g.state,'pause')
        self.assertFalse(self.g.pending_jump)
        self.g.handle_pad(PadSnapshot(jump_pressed=True,jump_held=True))
        self.assertEqual(self.g.state,'play')
        self.assertFalse(self.g.pending_jump)

    def test_back_restarts_and_title_accepts_a(self):
        self.g.hero=Hero(4000,620)
        self.g.handle_pad(PadSnapshot(back_pressed=True))
        self.assertEqual(self.g.state,'play')
        self.assertEqual(self.g.hero.x,160)
        self.g.state='title'
        self.g.handle_pad(PadSnapshot(jump_pressed=True))
        self.assertEqual(self.g.state,'players')
        self.g.handle_pad(PadSnapshot())
        self.g.handle_pad(PadSnapshot(jump_pressed=True))
        # The new game asks the initials first: Start accepts them.
        self.assertEqual(self.g.state,'initials')
        self.g.handle_pad(PadSnapshot());self.g.handle_pad(PadSnapshot(start_pressed=True))
        self.assertEqual(self.g.state,'character')
        self.g.handle_pad(PadSnapshot());self.g.handle_pad(PadSnapshot(start_pressed=True))
        self.assertEqual(self.g.state,'travel');self.g.finish_world_journey()
        self.assertEqual(self.g.state,'play')

    def test_shoulder_toggles_sound(self):
        self.assertTrue(self.g.sound_on)
        self.g.handle_pad(PadSnapshot(sound_pressed=True))
        self.assertFalse(self.g.sound_on)
        self.g.draw(1)
        self.g.state='title'
        self.g.pad=PadSnapshot(connected=True,name='Manette test')
        self.g.draw(1)
