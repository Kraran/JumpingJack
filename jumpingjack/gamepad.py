"""Manettes SDL, avec un repli joystick à la disposition Xbox."""
from dataclasses import dataclass,replace
import pygame as pg

try:
    import pygame._sdl2.controller as sdl_controller
except ImportError:
    sdl_controller = None

DEADZONE = 0.28
TRIGGER = 0.45
AXIS_MAX = 32767
RUMBLE_EFFECTS = {
    'land_heavy': (0.55, 0.25, 170),
    'death': (1.0, 1.0, 400),
    'laser_fall': (.30, .18, 250),
    'water_entry': (.65, .35, 550),
    'fire_burn': (.75, .48, 120),
    'fire_flicker': (.45, .28, 120),
    'fire_embers': (.20, .10, 120),
    'game_over': (1.0, 1.0, 1000),
    'head_bump': (0.35, 0.60, 110),
}


@dataclass(frozen=True)
class PadButtons:
    axis: int = 0
    jump: bool = False
    start: bool = False
    back: bool = False
    sound: bool = False
    down: bool = False
    fire: bool = False
    activity: bool = False
    menu_axis: int = 0
    confirm: bool = False
    cancel: bool = False
    menu_horizontal: int|None = None


@dataclass(frozen=True)
class PadSnapshot:
    axis: int = 0
    jump_held: bool = False
    jump_pressed: bool = False
    start_pressed: bool = False
    back_pressed: bool = False
    sound_pressed: bool = False
    connected: bool = False
    name: str = ''
    down_held: bool = False
    fire_pressed: bool = False
    activity: bool = False
    menu_axis: int = 0
    confirm_pressed: bool = False
    cancel_pressed: bool = False
    disconnected: bool = False
    menu_horizontal: int|None = None
    confirm_held: bool|None = None
    start_held: bool = False
    actions_pressed: frozenset = frozenset()
    actions_held: frozenset = frozenset()
    raw_inputs: frozenset = frozenset()
    capture_inputs: frozenset = frozenset()
    mapped: bool = False
    time_direction: int = 0
    cancel_held: bool = False


class MenuStick:
    """Menu hysteresis and dominant-axis lock; gameplay keeps its own deadzone."""
    def __init__(self):self.direction=(0,0)

    def sample(self,raw_x,raw_y):
        x=float(raw_x)/AXIS_MAX if isinstance(raw_x,int) else float(raw_x)
        y=float(raw_y)/AXIS_MAX if isinstance(raw_y,int) else float(raw_y)
        hx,hy=self.direction
        if hx and x*hx>.35 or hy and y*hy>.35:return self.direction
        self.direction=(0,0)
        if max(abs(x),abs(y))>=.60:
            self.direction=((1 if x>0 else -1),0) if abs(x)>abs(y) else (0,(1 if y>0 else -1))
        return self.direction


def stick_axis(raw, deadzone=DEADZONE):
    """Digitalise un axe. Les entiers SDL vont de -32768 à 32767."""
    value = float(raw) / AXIS_MAX if isinstance(raw, int) else float(raw)
    if value > deadzone:
        return 1
    if value < -deadzone:
        return -1
    return 0


def trigger_held(raw, threshold=TRIGGER):
    value = float(raw) / AXIS_MAX if isinstance(raw, int) else float(raw)
    return value > threshold


def merge_axis(*axes):
    total = sum(axes)
    if total > 0:
        return 1
    if total < 0:
        return -1
    return 0


def input_sets(buttons,axes,left_menu,right_menu):
    """Capture uses a firmer tilt than play; menu axes keep their hysteresis."""
    raw=set(buttons);capture=set(buttons);menu=set(buttons)
    for index,value in axes.items():
        if index>=4 and value<0:continue
        threshold=TRIGGER if index>=4 else DEADZONE
        token=f'a:{index}:{"+" if value>0 else "-"}'
        if abs(value)>threshold:raw.add(token)
        if abs(value)>.65:capture.add(token)
        if index>=4 and abs(value)>TRIGGER:menu.add(token)
    for offset,direction in ((0,left_menu),(2,right_menu)):
        for axis,value in enumerate(direction):
            if value:menu.add(f'a:{offset+axis}:{"+" if value>0 else "-"}')
    return frozenset(raw),frozenset(capture),frozenset(menu)


class ControllerPad:
    def __init__(self, pad):
        self.pad = pad
        self.instance_id = pad.id
        self.name = pad.name or 'Manette'
        self.menu_stick=MenuStick()
        self.right_menu_stick=MenuStick()

    def inputs(self):
        buttons={f'b:{i}' for i in range(pg.CONTROLLER_BUTTON_MAX) if self.pad.get_button(i)}
        axes={i:self.pad.get_axis(i)/AXIS_MAX for i in range(6)}
        right=self.right_menu_stick.sample(self.pad.get_axis(2),self.pad.get_axis(3))
        return input_sets(buttons,axes,self.menu_stick.direction,right)

    def attached(self):
        return bool(self.pad.attached())

    def sample(self):
        pad = self.pad
        stick = stick_axis(pad.get_axis(pg.CONTROLLER_AXIS_LEFTX))
        right = pad.get_button(pg.CONTROLLER_BUTTON_DPAD_RIGHT)
        left = pad.get_button(pg.CONTROLLER_BUTTON_DPAD_LEFT)
        up=pad.get_button(pg.CONTROLLER_BUTTON_DPAD_UP);down=pad.get_button(pg.CONTROLLER_BUTTON_DPAD_DOWN)
        menu_x,menu_y=self.menu_stick.sample(pad.get_axis(pg.CONTROLLER_AXIS_LEFTX),pad.get_axis(pg.CONTROLLER_AXIS_LEFTY))
        if right or left or up or down:menu_x,menu_y=int(bool(right))-int(bool(left)),int(bool(down))-int(bool(up))
        axis = merge_axis(stick, 1 if right else -1 if left else 0)
        jump = bool(
            pad.get_button(pg.CONTROLLER_BUTTON_A)
            or pad.get_button(pg.CONTROLLER_BUTTON_DPAD_UP)
        )
        return PadButtons(
            axis,
            jump,
            bool(pad.get_button(pg.CONTROLLER_BUTTON_START)),
            bool(pad.get_button(pg.CONTROLLER_BUTTON_BACK)),
            bool(pad.get_button(pg.CONTROLLER_BUTTON_RIGHTSHOULDER)),
            stick_axis(pad.get_axis(pg.CONTROLLER_AXIS_LEFTY))>0
            or bool(pad.get_button(pg.CONTROLLER_BUTTON_DPAD_DOWN)),
            bool(pad.get_button(pg.CONTROLLER_BUTTON_B))
            or trigger_held(pad.get_axis(pg.CONTROLLER_AXIS_TRIGGERRIGHT)),
            any(pad.get_button(i) for i in range(pg.CONTROLLER_BUTTON_MAX))
            or any(stick_axis(pad.get_axis(i)) for i in range(4))
            or any(trigger_held(pad.get_axis(i)) for i in (pg.CONTROLLER_AXIS_TRIGGERLEFT,pg.CONTROLLER_AXIS_TRIGGERRIGHT)),
            menu_y,
            bool(pad.get_button(pg.CONTROLLER_BUTTON_A)),
            bool(pad.get_button(pg.CONTROLLER_BUTTON_B)),
            menu_x,
        )

    def close(self):
        self.pad.quit()

    def rumble(self, low, high, duration):
        return self.pad.rumble(low, high, duration)

    def stop_rumble(self):
        self.pad.stop_rumble()


class JoystickPad:
    """Disposition fréquente hors base SDL : axe 0, croix, boutons Xbox."""

    def __init__(self, joy):
        self.joy = joy
        self.instance_id = joy.get_instance_id()
        self.name = joy.get_name() or 'Manette'
        self.menu_stick=MenuStick()
        self.right_menu_stick=MenuStick()

    def inputs(self):
        mapping={0:0,1:1,2:2,3:3,4:9,5:10,6:4,7:6,8:4,9:6,10:7,11:8}
        buttons={f'b:{mapping[i]}' if i in mapping else f'j:{i}' for i in range(self.joy.get_numbuttons()) if self._button(i)}
        for i in range(self.joy.get_numhats()):
            x,y=self.joy.get_hat(i)
            if i==0:
                if x:buttons.add('b:14' if x>0 else 'b:13')
                if y:buttons.add('b:11' if y>0 else 'b:12')
            else:
                if x:buttons.add(f'h:{i}:x:{"+" if x>0 else "-"}')
                if y:buttons.add(f'h:{i}:y:{"+" if y>0 else "-"}')
        axes={target:self.joy.get_axis(source) for source,target in ((0,0),(1,1),(3,2),(4,3),(2,4),(5,5)) if source<self.joy.get_numaxes()}
        right=self.right_menu_stick.sample(float(axes.get(2,0)),float(axes.get(3,0)))
        return input_sets(buttons,axes,self.menu_stick.direction,right)

    def attached(self):
        return bool(self.joy.get_init())

    def _button(self, index):
        return index < self.joy.get_numbuttons() and bool(self.joy.get_button(index))

    def sample(self):
        joy = self.joy
        stick = stick_axis(joy.get_axis(0)) if joy.get_numaxes() else 0
        hat_x = hat_y = 0
        if joy.get_numhats():
            hat_x, hat_y = joy.get_hat(0)
        menu_x,menu_y=self.menu_stick.sample(joy.get_axis(0) if joy.get_numaxes() else 0.,
                                           joy.get_axis(1) if joy.get_numaxes()>1 else 0.)
        if hat_x or hat_y:menu_x,menu_y=hat_x,-hat_y
        trigger = trigger_held(joy.get_axis(5)) if joy.get_numaxes() > 5 else False
        return PadButtons(
            merge_axis(stick, hat_x),
            self._button(0) or hat_y > 0,
            self._button(7) or self._button(9),
            self._button(6) or self._button(8),
            self._button(5),
            hat_y<0 or (joy.get_numaxes()>1 and stick_axis(joy.get_axis(1))>0),
            self._button(1) or trigger,
            any(self._button(i) for i in range(joy.get_numbuttons()))
            or any(stick_axis(joy.get_axis(i)) for i in (0,1,3,4) if i<joy.get_numaxes())
            or bool(hat_x or hat_y) or trigger
            or (joy.get_numaxes()>2 and trigger_held(joy.get_axis(2))),
            menu_y,
            self._button(0),self._button(1),
            menu_x,
        )

    def close(self):
        self.joy.quit()

    def rumble(self, low, high, duration):
        return self.joy.rumble(low, high, duration)

    def stop_rumble(self):
        self.joy.stop_rumble()


class Gamepads:
    def __init__(self, autodetect=True):
        self.devices = {}
        self._held = {'jump': False, 'start': False, 'back': False, 'sound': False, 'fire': False,'confirm':False,'cancel':False}
        self.rumble_enabled=True
        self._connected_ids=set()
        self._lost_ids=set()
        self.bindings=None;self._action_held=frozenset()
        self._shortcut_latches={}
        self._active_device=None
        self._menu_inputs={}
        if autodetect:
            self.refresh()

    def _ensure(self):
        if not pg.get_init():
            return False
        try:
            if not pg.joystick.get_init():
                pg.joystick.init()
        except pg.error:
            return False
        if sdl_controller is not None and not sdl_controller.get_init():
            try:
                sdl_controller.init()
            except pg.error:
                pass
        return True

    def refresh(self):
        if not self._ensure():
            return
        found = {}
        for index in range(pg.joystick.get_count()):
            try:
                probe = pg.joystick.Joystick(index)
                instance=probe.get_instance_id()
            except pg.error:
                continue
            found[instance] = (index, probe)
        for instance in list(self.devices):
            device = self.devices[instance]
            try:attached=instance in found and device.attached()
            except pg.error:attached=False
            if not attached:
                if instance in self._connected_ids:self._lost_ids.add(instance)
                self.devices.pop(instance)
                self._close(device)
        for instance, (index, probe) in found.items():
            if instance in self.devices:
                # pygame can return the very same Joystick object already held
                # by JoystickPad. Closing the probe would close the active pad.
                continue
            device = self._open(index, probe)
            if device is not None:
                self.devices[device.instance_id] = device

    def _open(self, index, probe):
        recognized = (
            sdl_controller is not None
            and sdl_controller.get_init()
            and sdl_controller.is_controller(index)
        )
        if not recognized:
            return JoystickPad(probe)
        probe.quit()
        try:
            return ControllerPad(sdl_controller.Controller(index))
        except pg.error:
            return None

    def poll(self):
        self.individual={}
        axis = 0
        menu_axis=0;menu_horizontal=0;confirm=cancel=False
        jump = start = back = sound = down = fire = False
        connected = False
        activity = False
        menu_inputs={}
        connected_ids=set();actions=set();raw_inputs=set();capture_inputs=set();mapped=False;time_directions=set()
        for instance,device in list(self.devices.items()):
            try:
                if not device.attached():
                    if instance in self._connected_ids:self._lost_ids.add(instance)
                    self.devices.pop(instance);self._close(device)
                    continue
                sample = device.sample()
                inputs=device.inputs() if isinstance(device,(ControllerPad,JoystickPad)) else None
                if inputs is not None:
                    raw,capture,menu=inputs
                    from jumpingjack.input_bindings import Bindings
                    bindings=self.bindings if self.bindings is not None else Bindings()
                    blocked=self._shortcut_latches.get(instance,set())&raw
                    held,consumed=bindings.pad_actions(raw,menu,blocked)
                    self._shortcut_latches[instance]=consumed&raw
                    direction=int('fast_forward' in held)-int('rewind' in held)
                    if direction:time_directions.add(direction)
                    if consumed:sample=replace(sample,axis=0,menu_horizontal=0)
                if self.bindings is not None and isinstance(device,(ControllerPad,JoystickPad)):
                    raw_inputs.update(raw);capture_inputs.update(capture);mapped=True
                    actions.update(held)
                    sample=PadButtons(int('right' in held)-int('left' in held),'jump' in held,bool({'pause','main_menu'}&held),'restart' in held,'sound' in held,
                                      'down' in held,'fire' in held,sample.activity,int('menu_down' in held)-int('menu_up' in held),
                                      'confirm' in held,'cancel' in held,int('menu_right' in held)-int('menu_left' in held))
            except pg.error:
                if instance in self._connected_ids:self._lost_ids.add(instance)
                self.devices.pop(instance);self._close(device)
                continue
            self.individual[instance]=held if inputs is not None else set()
            connected_ids.add(instance)
            connected = True
            # Keep the last controller's prompts visible after button release.
            # A held stick on another pad must not take focus back every frame.
            if inputs is not None:
                menu_inputs[instance]=menu
                if menu-self._menu_inputs.get(instance,frozenset()):
                    self._active_device=instance
            elif sample.activity or sample.menu_axis or sample.confirm or sample.cancel:
                self._active_device=instance
            axis = merge_axis(axis, sample.axis)
            jump = jump or sample.jump
            start = start or sample.start
            back = back or sample.back
            sound = sound or sample.sound
            down = down or sample.down
            fire = fire or sample.fire
            menu_axis=merge_axis(menu_axis,sample.menu_axis)
            menu_horizontal=merge_axis(menu_horizontal,sample.axis if sample.menu_horizontal is None else sample.menu_horizontal)
            confirm=confirm or sample.confirm
            cancel=cancel or sample.cancel
            activity = activity or sample.activity or bool(sample.axis or sample.jump or sample.start or sample.back or sample.sound or sample.down or sample.fire)
        self._menu_inputs=menu_inputs
        if self._active_device not in connected_ids:
            self._active_device=next(iter(self.devices),None)
        name=self.devices[self._active_device].name if self._active_device is not None else ''
        snapshot = PadSnapshot(
            axis, jump,
            jump and not self._held['jump'],
            start and not self._held['start'],
            back and not self._held['back'],
            sound and not self._held['sound'],
            connected, name, down, fire and not self._held['fire'], activity,
            menu_axis,confirm and not self._held['confirm'],cancel and not self._held['cancel'],
            bool(self._lost_ids-connected_ids),
            menu_horizontal,
            confirm,start,
            frozenset(actions-self._action_held),frozenset(actions),frozenset(raw_inputs),frozenset(capture_inputs),mapped,
            next(iter(time_directions)) if len(time_directions)==1 else 0,
            cancel,
        )
        self._connected_ids=connected_ids;self._lost_ids.clear()
        self._shortcut_latches={i:tokens for i,tokens in self._shortcut_latches.items() if i in connected_ids}
        self._held.update(jump=jump, start=start, back=back, sound=sound, fire=fire,confirm=confirm,cancel=cancel)
        self._action_held=frozenset(actions)
        return snapshot

    def rumble(self, event, duration=None):
        if not self.rumble_enabled:return False
        effect = RUMBLE_EFFECTS[event]
        if duration is not None:effect=(*effect[:2],max(1,int(duration)))
        played = False
        for device in self.devices.values():
            try:
                if device.attached():
                    played = bool(device.rumble(*effect)) or played
            except (pg.error, AttributeError, NotImplementedError):
                pass
        return played

    def stop_rumble(self):
        for device in self.devices.values():
            self._stop(device)

    @staticmethod
    def _stop(device):
        try:
            device.stop_rumble()
        except (pg.error, AttributeError, NotImplementedError):
            pass

    def close(self):
        for device in self.devices.values():
            self._close(device)
        self.devices.clear()

    @staticmethod
    def _close(device):
        Gamepads._stop(device)
        try:
            device.close()
        except pg.error:
            pass
