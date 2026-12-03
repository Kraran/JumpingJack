"""Hold-to-confirm, inspired by Fluvial Strike's HoldButton (0.8 seconds).

Reference: https://github.com/Kraran/FluvialStrike/blob/main/Prototype/flight_menu.gd
Copyright (c) 2026 Franck Fornasari, MIT; license in
assets/audio/sources/FluvialStrike-LICENSE.txt.
"""
from dataclasses import dataclass

HOLD_TIME=.8


@dataclass
class HoldConfirmation:
    target:tuple|None=None
    source:tuple|None=None
    elapsed:float=0.

    @property
    def progress(self):return min(1.,self.elapsed/HOLD_TIME)

    def begin(self,page,index,source):
        if self.target is None:self.target=(page,index);self.source=source;self.elapsed=0.

    def cancel(self):self.target=self.source=None;self.elapsed=0.

    def update(self,dt,page,index,held):
        if self.target is None:return False
        if not held or self.target!=(page,index):self.cancel();return False
        self.elapsed+=max(0.,dt)
        if self.elapsed>=HOLD_TIME-1e-9:self.cancel();return True
        return False
