"""Four stages, the Tartarus encounter and a shared level 08 exit."""
import copy
from jumpingjack.campaign import TOWERS
from jumpingjack.level_results import empty_cycle_stats
from jumpingjack.hades_levels import LEVELS
from jumpingjack.spatial_audio import StereoPan

# Hades calls from afar, slightly from the right, 3 s of play after the
# hero starts falling into his first stage. Not saved: a load skips it.
DISTANT_VOICE_DELAY=3.
DISTANT_VOICE_PAN=StereoPan(.35)


class SecretHadesGame:
    secret_hades=None

    @property
    def in_hades(self):return bool(self.secret_hades and self.secret_hades['active'])

    @property
    def tower_config(self):
        if self.in_sewers:return self.sewer_config if self.sewer_config.vertical else None
        if self.in_crypt:return None
        return LEVELS[4] if self.in_hades and self.secret_hades['stage']==4 else None if self.in_hades else TOWERS.get(self.level_id)

    def enter_hades(self,*,stage=1):
        from jumpingjack.savegame import capture
        if not self.in_secret_olympus or self.secret_hades is not None:return False
        floor=min((p for p in self.platforms if p.ground),key=lambda p:min(abs(self.hero.x-p.x),abs(self.hero.x-p.x-p.w)))
        return_x=max(floor.x+100,min(floor.x+floor.w-100,self.hero.x))
        self.secret_hades=dict(active=True,stage=stage,collected=[],banked=empty_cycle_stats(),
                               parent=capture(self,session=False),return_to=[return_x,620.],completed=False)
        self.reset_secret_passage();self.state='play';self.invuln=2.
        if stage==1:
            self.hero.y=self.hero.py=-40.;self.hero.vy=120.;self.hero.grounded=False
            self.hades_voice_at=self.elapsed+DISTANT_VOICE_DELAY
        self.hero_animation.update(0.,self.hero,False,self.solar,self.rest)
        return True

    def update_hades_voice(self):
        due=getattr(self,'hades_voice_at',None)
        if due is None:return
        if not self.in_hades or self.secret_hades['stage']!=1:
            self.hades_voice_at=None
        elif self.elapsed>=due:
            self.hades_voice_at=None
            if not getattr(self,'is_attract',False):self.sound('hades_voice_distant',DISTANT_VOICE_PAN)

    def complete_hades_stage(self):
        if not self.in_hades or self.secret_hades['completed']:return False
        if self.secret_hades['stage']==4:
            if getattr(self.sobek,'save_key',None)!='hades' or self.sobek.hp:return False
            # Keep H4's save boundary independent from the campaign boss.
            if not self.sobek.rewarded:
                self.level_stats['kills']+=1
                self.sobek.rewarded=True
            self.sobek=None;self.sobek_platforms=[]
            self.lives+=1
            self.achievements.boss('hades',self.level_id)
            self.timeline.clear(self)
        self.secret_hades['completed']=True
        self.achievements.unlock(1+self.secret_hades['stage'])
        # Use the normal inter-level recap/save boundary, without campaign
        # world progression, boss dispatch or a duplicated level-08 bonus.
        self.victory_lives=self.lives;self.level_bonus_awarded=True
        self.award_points(self.secret_hades['stage']*1000+self.lives*100)
        if self.secret_hades['stage']==4:
            self.show_secret_victory('hades',self.timer_seconds())
            return True
        self.victory_started=self.time;self.victory_lives_sounded=0
        self.menu.selected['win']=0;self.menu.message='';self.menu.results_boss=False
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
        self.gamepads.stop_rumble();self.spatial_audio.stop();self.state='win'
        self.autosave()
        self.prepare_results_labels();self.sound('win')
        return True

    def continue_hades(self):
        if not self.in_hades or not self.secret_hades['completed']:return False
        for key,value in self.level_summary().items():self.secret_hades['banked'][key]+=value
        if self.secret_hades['stage']==4:return self.leave_hades()
        self.secret_hades['stage']+=1;self.secret_hades['completed']=False
        self.reset(preserve_energy=True);self.state='play';self.invuln=2.
        self.resume_from_menu();self.sound('checkpoint',self.hero.x)
        return True

    def leave_hades(self):
        from jumpingjack.savegame import restore
        state=copy.deepcopy(self.secret_hades)
        if not self.in_hades or state['stage']!=4 or not state['completed']:return False
        preserved=dict(score=self.score,lives=self.lives,energy=self.energy.value,
                       medals=copy.deepcopy(self.medallions),cheats=list(self.cheats),assisted=self.time_assisted)
        summary=copy.deepcopy(state['banked'])
        restore(self,state['parent'],restore_session=False,keep_achievements=True)
        state.update(active=False,parent=None,banked=empty_cycle_stats())
        self.secret_hades=state
        self.score=preserved['score'];self.lives=preserved['lives'];self.energy.reset(preserved['energy'])
        self.medallions=preserved['medals'];self.cheats=preserved['cheats'];self.time_assisted|=preserved['assisted']
        for key in self.level_stats:self.level_stats[key]+=summary[key]
        self.elapsed+=summary['elapsed'];self.previous_elapsed=self.elapsed
        self.deaths+=summary['deaths'];self.level_score+=summary['score']
        # Merge Olympus too, using its normal level 08 exit and sealed entrance.
        if not self.leave_secret_excursion(from_hades=True):return False
        self.timeline.clear(self);self.extra_life_notice=3.
        self.sound('life',self.hero.x)
        return True

    def collect_hades_medallion(self):
        from jumpingjack.medallion import touches,position
        from jumpingjack.main import GOLD
        state=self.secret_hades;index=state['stage']-1;anchor=LEVELS[state['stage']].MEDALLION
        if index in state['collected'] or not touches(self.hero,self.elapsed,anchor):return
        state['collected'].append(index);state['collected'].sort()
        self.medallions.count+=1;self.level_stats['medallions']+=1;self.award_points(500)
        x,y=position(self.elapsed,anchor);self.burst(x,y,GOLD,24);self.sound('medallion',x)
        if self.medallions.redeem_extra_life():
            self.lives+=1;self.extra_life_notice=3.;self.sound('life')
