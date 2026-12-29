"""Bounded in-memory rewind of simulation models, never textures or player files."""
from collections import deque
import copy
import io
import pickle

HISTORY_SECONDS=15
SAMPLE_TIME=1/30
SPEED=3
# Keep actor graphs together: animation references and the current obelisk alias
# must refer to the restored actors, not to objects from the abandoned future.
FIELDS=tuple('hero energy solar rest hero_animation hero_death resurrection temple_exit '
    'beetle_motions beetle_deaths vultures crocodiles hoplites scorpions gyrospheres sharks '
    'laser_bolts vases fauna obelisks obelisk sobek medallions taken dead_beetles particles '
    'lives deaths elapsed previous_elapsed timer_offset score level_score level_bonus_awarded run_totals achievements '
    'cam prev_cam cam_y prev_cam_y invuln checkpoint check_index notice extra_life_notice '
    'wake_blocked crouch_fire menu_gameplay_blocked state time victory_started victory_lives '
    'victory_lives_sounded level_stats world_totals cycle_totals cycle_finale secret_cave secret_olympus secret_zeus secret_hades secret_crypt secret_malibu malibu_fade sewer_stage sewer_medals'.split())


def shared_objects(game):
    # These are immutable geometry and prepared art. In particular SolarRay's
    # effect/impact contain GPU resources and must never be copied into history.
    shared=(*game.platforms,*game.sobek_platforms,game.solar.effect,game.solar.impact)
    return tuple(value for value in shared if value is not None)


def _deepcopy(data,shared):return copy.deepcopy(data,{id(value):value for value in shared})


def clone(game,data):return _deepcopy(data,shared_objects(game))


class _Pickler(pickle.Pickler):
    def __init__(self,stream,shared):
        super().__init__(stream,protocol=pickle.HIGHEST_PROTOCOL)
        self.shared={id(value):index for index,value in enumerate(shared)}

    def persistent_id(self,obj):return self.shared.get(id(obj))


class _Unpickler(pickle.Unpickler):
    def __init__(self,stream,shared):super().__init__(stream);self.shared=shared

    def persistent_load(self,index):return self.shared[index]


class Snapshot:
    """One history sample, pickled: about twice as fast as a deep copy, with far
    lower peaks in boss fights, and stored as a few kilobytes of bytes instead of
    an object graph. Shared geometry and art are kept as references, so a
    restore preserves their identity exactly like clone(). Each load builds
    fresh objects, so the history itself is never mutated by play."""
    __slots__=('data','shared','copied')

    def __init__(self,game,data):
        self.shared=shared_objects(game);self.copied=None
        stream=io.BytesIO()
        try:
            _Pickler(stream,self.shared).dump(data);self.data=stream.getvalue()
        except (pickle.PicklingError,TypeError,AttributeError):
            # An unpicklable model (a lambda, a local class) keeps the deep copy.
            self.data=None;self.copied=_deepcopy(data,self.shared)

    def load(self):
        if self.data is None:return _deepcopy(self.copied,self.shared)
        return _Unpickler(io.BytesIO(self.data),self.shared).load()

    def __getitem__(self,name):return self.load()[name]


class Timeline:
    def __init__(self):
        self.frames=deque(maxlen=round(HISTORY_SECONDS/SAMPLE_TIME)+1)
        self.elapsed=0.;self.rewind_acc=0.;self.mode=0

    def clear(self,game):
        self.set_mode(game,0)
        self.frames.clear();self.elapsed=self.rewind_acc=0.

    def record(self,game,dt):
        if game.state!='play' or getattr(game,'duo_player',False) or getattr(game,'is_attract',False):return
        self.elapsed+=dt
        if self.frames and self.elapsed<SAMPLE_TIME-1e-9:return
        self.elapsed=0.
        self.frames.append((Snapshot(game,{name:getattr(game,name) for name in FIELDS}),game.rng.getstate()))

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
            snapshot,rng=target
            vars(game).update(snapshot.load());game.rng.setstate(rng)
        self.elapsed=0.;game.acc=0.
        game.pending_jump=game.pending_drop=game.pending_fire=game.pending_activity=False

    @property
    def available(self):return max(0,len(self.frames)-1)*SAMPLE_TIME
