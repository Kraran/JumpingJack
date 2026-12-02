"""Independent stereo voices positioned in world space relative to the hero."""
import math
from dataclasses import dataclass
import pygame as pg


@dataclass(frozen=True)
class StereoPan:
    """Explicit artistic pan, independent of listener/camera coordinates."""
    value:float


def stereo_gains(source_x,listener_x,span=640.):
    """Equal-power pan; world/camera scrolling never changes the listener."""
    pan=max(-1.,min(1.,(source_x-listener_x)/span))
    angle=(pan+1)*math.pi/4
    return math.cos(angle),math.sin(angle)


class SpatialAudio:
    def __init__(self,span=640.,voices=32):
        self.span=span
        self.channels=[]
        self.active={}
        self.gain=1.
        if pg.mixer.get_init():
            pg.mixer.set_num_channels(max(voices,pg.mixer.get_num_channels()))
            self.channels=[pg.mixer.Channel(i) for i in range(voices)]

    def play(self,sound,source,listener,enabled=True):
        if not enabled:return
        for index,channel in enumerate(self.channels):
            if not channel.get_busy():
                # A voice owns its channel until it finishes. Never steal the ray
                # channel when several robots explode during the same shot.
                self.active[index]=source
                channel.play(sound)
                self._position(channel,source,listener,enabled)
                return channel

    def _position(self,channel,source,listener,enabled):
        x=source() if callable(source) else source
        if callable(source) and x is None:
            channel.stop()
            return
        if isinstance(x,StereoPan):left,right=stereo_gains(x.value,0.,1.)
        else:left,right=(1.,1.) if x is None else stereo_gains(x,listener,self.span)
        channel.set_volume(left*self.gain if enabled else 0.,right*self.gain if enabled else 0.)

    def update(self,listener,enabled=True):
        for index,source in list(self.active.items()):
            channel=self.channels[index]
            if not channel.get_busy():del self.active[index]
            else:self._position(channel,source,listener,enabled)

    def stop(self):
        for index in self.active:self.channels[index].stop()
        self.active.clear()
