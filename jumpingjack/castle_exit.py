"""Level 10: approach the arch, turn and walk into the castle's depth."""
from dataclasses import dataclass
from jumpingjack.temple_exit import TempleExit,TempleExitSprites,smooth

CENTER_X=14120.
ENTRY_X=14030.
FLOOR_Y=440.
APPROACH=.55
TURN=.32
WALK=1.65
DURATION=APPROACH+TURN+WALK+.25


@dataclass
class CastleExit(TempleExit):
    start_x:float=ENTRY_X
    start_y:float=FLOOR_Y
    center_x=CENTER_X
    entry_x=ENTRY_X
    floor_y=FLOOR_Y

    def can_start(self,hero):
        return hero.x>=self.entry_x and hero.grounded and abs(hero.y-self.floor_y)<2

    def begin(self,hero):
        super().begin(hero)
        self.start_x=hero.x
        hero.face=1 if hero.x<=self.center_x else -1

    def update(self,dt,hero):
        self.previous_elapsed=self.elapsed;self.elapsed=min(DURATION,self.elapsed+dt)
        hero.px,hero.py=hero.x,hero.y
        approach=smooth(self.elapsed/APPROACH)
        depth=smooth((self.elapsed-APPROACH-TURN)/WALK)
        hero.x=self.start_x+(self.center_x-self.start_x)*approach
        hero.y=self.start_y+(self.floor_y-self.start_y)*approach-13*depth
        hero.vx=(hero.x-hero.px)/dt if dt else 0.
        hero.vy=0.;hero.grounded=True
        return self.elapsed>=DURATION


class CastleExitSprites(TempleExitSprites):
    approach=APPROACH
    turn_time=TURN
    step_time=.42
    walk_time=WALK
