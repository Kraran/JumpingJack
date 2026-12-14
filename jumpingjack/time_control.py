"""Bounded in-memory rewind of simulation models, never textures or player files."""
from collections import deque
import copy

HISTORY_SECONDS=15
SAMPLE_TIME=1/30
SPEED=3
# Keep actor graphs together: animation references and the current obelisk alias
# must refer to the restored actors, not to objects from the abandoned future.
FIELDS=tuple('hero energy solar rest hero_animation hero_death resurrection temple_exit '
    'beetle_motions beetle_deaths vultures crocodiles hoplites scorpions gyrospheres '
    'laser_bolts vases obelisks obelisk sobek medallions taken dead_beetles particles '
    'lives deaths elapsed previous_elapsed score level_score level_bonus_awarded run_totals '
    'cam prev_cam cam_y prev_cam_y invuln checkpoint check_index notice extra_life_notice '
    'wake_blocked crouch_fire menu_gameplay_blocked state time victory_started victory_lives '
    'victory_lives_sounded level_stats world_totals cycle_totals cycle_finale secret_cave secret_olympus secret_zeus secret_hades secret_crypt secret_malibu malibu_fade sewer_stage sewer_medals'.split())


def clone(game,data):
    # These are immutable geometry and prepared art. In particular SolarRay's
    # effect/impact contain GPU resources and must never be copied into history.
    shared=[*game.platforms,*game.sobek_platforms,game.solar.effect,game.solar.impact]
    return copy.deepcopy(data,{id(value):value for value in shared if value is not None})


class Timeline:
    def __init__(self):
        self.frames=deque(maxlen=round(HISTORY_SECONDS/SAMPLE_TIME)+1)
        self.elapsed=0.;self.rewind_acc=0.;self.mode=0

    def clear(self,game):
        self.set_mode(game,0)
        self.frames.clear();self.elapsed=self.rewind_acc=0.

    def record(self,game,dt):
        if game.state!='play' or getattr(game,'is_attract',False):return
        self.elapsed+=dt
        if self.frames and self.elapsed<SAMPLE_TIME-1e-9:return
        self.elapsed=0.
        self.frames.append((clone(game,{name:getattr(game,name) for name in FIELDS}),game.rng.getstate()))

    def requested_mode(self,game):
        if getattr(game,'is_attract',False):return 0
        attract=getattr(game,'attract',None)
        if attract is not None and (attract.active or not attract.focused):return 0
        direction=max(-1,min(1,game.pad.time_direction+getattr(game,'keyboard_time_direction',0)))
        if game.state=='play' or direction<0 and game.state in ('win','game_over'):
            return direction
        return 0

    def set_mode(self,game,mode):
        if mode:
            game.time_assisted=True
            game.assisted_runs.add(game.run_id)
        if mode!=self.mode:
            game.spatial_audio.stop();game.gamepads.stop_rumble()
            self.rewind_acc=0.
        self.mode=mode

    def rewind(self,game,dt):
        self.rewind_acc+=max(0.,dt)*SPEED
        target=None
        while self.rewind_acc+1e-9>=SAMPLE_TIME:
            self.rewind_acc-=SAMPLE_TIME
            if len(self.frames)<2:
                self.rewind_acc=0.;break
            self.frames.pop()
            target=self.frames[-1]
        # A long presentation frame can consume several samples; only copy the
        # final displayed state, not every intermediate state being skipped.
        if target is not None:
            data,rng=target
            vars(game).update(clone(game,data));game.rng.setstate(rng)
        self.elapsed=0.;game.acc=0.
        game.pending_jump=game.pending_drop=game.pending_fire=game.pending_activity=False

    @property
    def available(self):return max(0,len(self.frames)-1)*SAMPLE_TIME
