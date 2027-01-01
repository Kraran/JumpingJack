"""One optional encounter inside Olympus, with an exact parent round trip."""
import copy

RETURN=(11870.,190.)


class SecretZeusGame:
    secret_zeus=None

    @property
    def in_secret_zeus(self):return bool(self.secret_zeus and self.secret_zeus['active'])

    def zeus_entry_jump(self):
        return (self.in_secret_olympus and self.secret_zeus is None
                and not getattr(self,'is_attract',False) and not self.hero.grounded
                and 11790<self.hero.x<11950 and self.hero.y<-4.)

    def enter_secret_zeus(self):
        from jumpingjack.savegame import capture
        from jumpingjack.level_results import empty_stats
        if not self.in_secret_olympus or self.secret_zeus is not None:return False
        self.secret_zeus=dict(active=True,parent=capture(self,session=False))
        self.level_stats=empty_stats();self.level_score=0
        self.elapsed=self.previous_elapsed=0.;self.deaths=0
        self.enter_sobek();self.state='play'
        return True

    def finish_secret_zeus(self):
        from jumpingjack.savegame import restore
        from jumpingjack.main import Hero,VIEW_W
        if not self.in_secret_zeus or self.sobek is None or self.sobek.hp:return False
        parent=copy.deepcopy(self.secret_zeus['parent']);summary=self.level_summary()
        preserved=dict(score=self.score,lives=self.lives+1,energy=self.energy.value,
                       medallions=copy.deepcopy(self.medallions),cheats=list(self.cheats),
                       assisted=self.time_assisted)
        duration=self.timer_seconds()
        if not self.sobek.rewarded:
            summary['kills']+=1
            self.sobek.rewarded=True
        restore(self,parent,restore_session=False,keep_achievements=True)
        self.achievements.boss('zeus',self.level_id)
        self.secret_zeus=dict(active=False,parent=None)
        self.score=preserved['score'];self.lives=preserved['lives']
        self.energy.reset(preserved['energy']);self.medallions=preserved['medallions']
        self.cheats=preserved['cheats'];self.time_assisted|=preserved['assisted']
        self.level_score+=summary['score'];self.deaths+=summary['deaths']
        self.elapsed+=summary['elapsed'];self.previous_elapsed=self.elapsed
        for key in self.level_stats:self.level_stats[key]+=summary[key]
        self.hero=Hero(*RETURN);self.hero.grounded=True
        self.hero_animation.reset();self.solar.reset();self.rest.reset()
        self.hero_animation.hero=self.hero;self.hero_animation.solar=self.solar;self.hero_animation.rest=self.rest
        self.cam=self.prev_cam=max(0,self.hero.x-VIEW_W*.4);self.cam_y=self.prev_cam_y=0.
        self.invuln=2.4;self.state='play';self.extra_life_notice=3.
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
        self.show_secret_victory('zeus',duration)
        return True
