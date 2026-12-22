"""One ledger per run. IDs are stable across save versions and languages."""
from dataclasses import dataclass,field

COUNTERS=('kills','bosses','shards','props')
TIERS=((25,100,250,500),(5,10,20,35),(100,400,1000,2000),(15,50,125,250))
# 0..11 individual excursions, 12 all, 13..17 worlds, 18 gods, 19 cycle,
# 20..35 four consecutive ranks for each counter.
EXCURSIONS=frozenset(range(12))
DURATION=3.1


@dataclass
class Achievements:
    counts:dict=field(default_factory=lambda:dict.fromkeys(COUNTERS,0))
    earned:set=field(default_factory=set)
    levels:int=0  # 20 level completions followed by five main boss victories
    deaths:int=0
    gods:int=0
    seen:int=0
    # The notification queue belongs to the current simulation, never to a save.
    pending:list=field(default_factory=list)
    age:float=0.

    def document(self):
        return dict(counts=self.counts.copy(),earned=sorted(self.earned),
                    levels=self.levels,deaths=self.deaths,gods=self.gods,seen=self.seen)

    @classmethod
    def from_run(cls,run):
        if 'achievements' not in run:
            # Older files prove shard totals, but not a full deathless route.
            result=cls()
            result.counts['shards']=run['run_totals']['shards']+run.get('level_stats',{}).get('shards',0)
            result.counts['props']=run.get('cycle_totals',{}).get('props',0)+run.get('level_stats',{}).get('props',0)
            for i,key in enumerate(COUNTERS):
                for rank,target in enumerate(TIERS[i]):
                    if result.counts[key]>=target:result.earned.add(20+i*4+rank)
            if run['deaths'] or run.get('world_totals',{}).get('deaths'):
                result.died(run['level'])
            for name,key in (('secret_cave',0),('secret_olympus',1),('secret_crypt',6),('secret_malibu',11),
                             ('secret_zeus',12),('zeus',12),('hades',13)):
                if name in run:result.discover(key)
            if 'sewers' in run:result.discover(6+run['sewers']['stage'])
            if 'secret_hades' in run:result.discover(1+run['secret_hades']['stage'])
            return result
        data=run['achievements']
        if not isinstance(data,dict) or data.keys()!={'counts','earned','levels','deaths','gods','seen'}:
            raise ValueError('Hauts faits invalides')
        counts=data['counts'];earned=data['earned']
        if (not isinstance(counts,dict) or counts.keys()!=set(COUNTERS)
                or any(type(n) is not int or not 0<=n<=10**12 for n in counts.values())
                or not isinstance(earned,list) or len(earned)>36
                or any(type(n) is not int or not 0<=n<36 for n in earned) or len(set(earned))!=len(earned)):
            raise ValueError('Compteurs de hauts faits invalides')
        for key,bits in (('levels',25),('deaths',5),('gods',2),('seen',14)):
            if type(data[key]) is not int or not 0<=data[key]<1<<bits:raise ValueError('Progression invalide')
        return cls(counts.copy(),set(earned),data['levels'],data['deaths'],data['gods'],data['seen'])

    def discover(self,index):
        self.seen|=1<<index

    def enter(self,game):
        if game.in_sewers:self.discover(6+game.sewer_stage)
        elif game.in_hades:self.discover(1+game.secret_hades['stage'])
        elif game.in_secret_cave:self.discover(0)
        elif game.in_secret_olympus:self.discover(1)
        elif game.in_crypt:self.discover(6)
        elif game.in_malibu:self.discover(11)

    def visible(self,key):
        if key in self.earned:return True
        if key<12:return bool(self.seen&(1<<key))
        if key==12:return self.seen&4095==4095
        if key==18:return bool(self.seen>>12)
        return True

    def unlock(self,key):
        if key in self.earned:return
        if key in EXCURSIONS:self.discover(key)
        self.earned.add(key)
        self.pending.append(key)
        if key in EXCURSIONS and EXCURSIONS<=self.earned:self.unlock(12)

    def increment(self,key):
        self.counts[key]+=1
        i=COUNTERS.index(key)
        for rank,threshold in enumerate(TIERS[i]):
            if self.counts[key]==threshold:self.unlock(20+i*4+rank)

    def died(self,level):
        self.deaths|=1<<((level-1)//4)

    def finish(self,level):
        self.levels|=1<<(level-1)

    def boss(self,key,level):
        self.increment('bosses')
        if key in ('zeus','hades'):
            self.discover(12 if key=='zeus' else 13)
            self.gods|=1 if key=='zeus' else 2
            if self.gods==3:self.unlock(18)
            return
        world=(level-1)//4
        self.levels|=1<<(20+world)
        if not self.deaths&(1<<world) and (self.levels>>(world*4))&15==15:
            self.unlock(13+world)
        if level==20 and not self.deaths and self.levels==(1<<25)-1:self.unlock(19)

    def tick(self,dt,game):
        if not self.pending or game.state not in ('play','win') or game.timeline.mode:return
        if self.age==0:game.sound('achievement')
        self.age+=dt
        if self.age>=DURATION:
            self.pending.pop(0);self.age=0.


def tally(game,key):
    game.level_stats[key]+=1
    game.achievements.increment(key)
