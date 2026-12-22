"""Optional excursions: preserve each parent level independently per run."""
import copy
from jumpingjack import secret_cave_level as cave
from jumpingjack.level_results import empty_cycle_stats
from jumpingjack.medallion import touches,position


class SecretCaveGame:
    secret_cave=None
    secret_olympus=None
    secret_crypt=None
    secret_malibu=None
    malibu_fade=0.
    MALIBU_FADE_TIME=.32
    waterfall_channel=None
    waterfall_sound=None

    @property
    def secret_key(self):
        if self.level_id==12:return 'secret_crypt'
        if self.level_id==17:return 'secret_malibu'
        return 'secret_hades' if self.in_hades else 'secret_olympus' if self.level_id==8 else 'secret_cave'

    @property
    def secret_state(self):
        if self.in_sewers:return {'collected':self.sewer_medals}
        return getattr(self,self.secret_key,None)

    @property
    def secret_config(self):
        if self.in_malibu:
            from jumpingjack import malibu_level
            return malibu_level
        if self.in_sewers:return self.sewer_config
        if self.in_crypt:
            from jumpingjack import secret_crypt
            return secret_crypt
        if self.in_hades:
            from jumpingjack.hades_levels import LEVELS
            return LEVELS[self.secret_hades['stage']]
        from jumpingjack import secret_olympus_level
        return secret_olympus_level if self.level_id==8 else cave

    @property
    def in_secret_olympus(self):return self.level_id==8 and not self.in_hades and bool(self.secret_olympus and self.secret_olympus['active'])

    @property
    def in_crypt(self):return self.level_id==12 and bool(self.secret_crypt and self.secret_crypt['active'])

    @property
    def in_malibu(self):
        return self.level_id==17 and bool(self.secret_malibu and self.secret_malibu['active'])

    @property
    def in_secret_excursion(self):
        return self.in_hades or self.in_secret_cave or self.in_secret_olympus or self.in_crypt or self.in_sewers or self.in_malibu

    def malibu_exit_threshold(self,axis):
        from jumpingjack.malibu_level import EXIT_X,RIGHT_EXIT_X
        if (self.level_id!=17 or self.state!='play' or not self.hero.grounded
                or getattr(self,'is_attract',False)):
            return False
        return (axis<0 and self.hero.x<=EXIT_X
                or self.in_malibu and axis>0 and self.hero.x>=RIGHT_EXIT_X)

    def update_malibu_fade(self,dt):
        if self.malibu_fade>0:
            self.malibu_fade=max(0.,self.malibu_fade-dt)
            return False
        if self.malibu_fade==0:
            return False
        self.malibu_fade=min(0.,self.malibu_fade+dt)
        self.hero.px,self.hero.py=self.hero.x,self.hero.y
        self.prev_cam=self.cam
        self.previous_elapsed=self.elapsed
        if self.malibu_fade<0:
            return True
        if self.in_malibu:
            self.leave_secret_excursion()
        else:
            from jumpingjack.savegame import capture,restore
            parent=capture(self,session=False)
            state=parent.pop('secret_malibu',dict(collected=[],banked=empty_cycle_stats()))
            beach=state.pop('beach',None)
            state.update(active=True,parent=parent)
            if beach is None:
                self.secret_malibu=state
                self.reset_secret_passage()
            else:
                # Resume the beach's clock, actors and checkpoint with the current run inventory.
                for key in ('score','lives','energy','medallions','cheats','time_assisted',
                            'run_totals','world_totals','cycle_totals'):
                    beach[key]=parent[key]
                restore(self,dict(beach,secret_malibu=state),restore_session=False,keep_achievements=True)
                from jumpingjack.main import Hero,VIEW_W
                from jumpingjack.malibu_level import START
                self.hero=Hero(*START);self.hero.grounded=True;self.hero.face=-1
                self.hero_animation.reset();self.hero_animation.hero=self.hero
                self.solar.reset();self.rest.reset()
                self.hero_animation.solar=self.solar;self.hero_animation.rest=self.rest
                self.cam=self.prev_cam=self.world_length-VIEW_W
            self.hero.vx=-100.
            self.invuln=1.
        self.malibu_fade=self.MALIBU_FADE_TIME
        return True

    def reset_secret_passage(self):
        # Only actual entrances call this, never reloads, deaths or stage changes.
        seen=self.achievements.seen
        self.reset(preserve_energy=True)
        if self.achievements.seen!=seen:self.sound('secret_discovery')

    def enter_crypt(self):
        from jumpingjack.savegame import capture
        if (self.level_id!=12 or getattr(self.sobek,'save_key',None)!='lohengrin'
                or not self.sobek.hp or getattr(self,'is_attract',False)):return False
        parent=capture(self,session=False)
        # Carry only the latest visit. Never nest earlier round trips.
        state=parent.pop('secret_crypt',dict(collected=[],taken=[],defeated=[],banked=empty_cycle_stats()))
        state.update(active=True,parent=parent)
        self.secret_crypt=state
        self.reset_secret_passage();self.invuln=1.
        return True

    def remember_crypt(self):
        self.secret_crypt.update(taken=sorted(self.taken),
                                 defeated=[i for i,guard in enumerate(self.hoplites) if not guard.alive])

    def restore_crypt_items(self):
        from jumpingjack.hoplite import DEATH_TIME
        self.taken.update(self.secret_crypt['taken'])
        for i in self.secret_crypt['defeated']:
            guard=self.hoplites[i]
            guard.ignite();guard.death_timer=guard.previous_death_timer=DEATH_TIME

    def olympus_entry_jump(self):
        from jumpingjack.secret_olympus_level import ENTRY
        return (self.level_id==8 and self.secret_olympus is None and not getattr(self,'is_attract',False)
                and not self.hero.grounded and ENTRY[0]<self.hero.x<ENTRY[1]
                and self.hero.y<self.cam_y-8)

    def seal_olympus_entry(self):
        from jumpingjack.secret_olympus_level import seal_platforms
        from jumpingjack.main import pit_regions
        self.platforms=seal_platforms(self.platforms)
        self.pit_regions=pit_regions(self.platforms,self.level_id)

    def enter_secret_olympus(self):
        from jumpingjack.savegame import capture
        if self.level_id!=8 or self.secret_olympus is not None:return False
        self.secret_olympus=dict(active=True,collected=[],banked=empty_cycle_stats(),parent=capture(self,session=False))
        self.reset_secret_passage();self.state='play';self.invuln=2.
        return True

    def waterfall_audio_source(self):
        if (not self.in_secret_excursion or self.in_malibu or self.in_sewers or self.in_crypt or self.in_hades or getattr(self,'in_secret_zeus',False) or self.state!='play' or not self.sound_on
                or self.settings.sound_volume<=0 or self.timeline.mode or getattr(self,'_closed',False)):
            return None
        from jumpingjack.spatial_audio import AmbientSource
        from jumpingjack.gpu_render import SCALE
        # A background source follows its visible projection, like the water.
        if self.in_secret_olympus:
            anchor=self.secret_olympus_art.water.sound_x;ratio=.48;strength=.18
        else:
            anchor=self.secret_cave_art.waterfall.sound_x;ratio=.24;strength=.22
        x=self.cam+(anchor-self.cam*SCALE*ratio)/SCALE
        source=AmbientSource(x,strength=strength)
        return source if abs(x-self.hero.x)<source.reach else None

    def update_waterfall_audio(self):
        channel=self.waterfall_channel
        if channel is None and not self.in_secret_excursion:return
        # Outdoors uses the dry loop; the cave retains its prepared reverb.
        sound=self.sounds.get('cave_waterfall')
        if self.in_secret_cave:sound=getattr(self,'cave_sounds',{}).get('cave_waterfall',sound)
        owned=self.waterfall_sound
        if channel is not None and sound is not owned:
            if channel.get_sound() is owned:channel.stop()
            self.waterfall_channel=channel=None;self.waterfall_sound=None
        if sound is None or self.waterfall_audio_source() is None:
            if channel is not None and channel.get_sound() is sound:channel.stop()
            self.waterfall_channel=None;self.waterfall_sound=None
            return
        if channel is None or not channel.get_busy() or channel.get_sound() is not sound:
            self.waterfall_channel=self.spatial_audio.play(sound,self.waterfall_audio_source,self.hero.x,loops=-1)
            self.waterfall_sound=sound if self.waterfall_channel is not None else None

    @property
    def in_secret_cave(self):return self.level_id==3 and bool(getattr(self,'secret_cave',None) and self.secret_cave['active'])

    def secret_entry_fall(self):
        return (self.level_id==3 and getattr(self,'secret_cave',None) is None
                and not getattr(self,'is_attract',False) and not self.hero.grounded
                and self.hero.y>622 and cave.ENTRY[0]<self.hero.x<cave.ENTRY[1])

    @property
    def secret_entry_sealed(self):
        return self.level_id==3 and self.secret_cave is not None and not self.secret_cave['active']

    def begin_secret_descent(self):
        # Reuse the falling pose/timeline without kill_hero, scream or life loss.
        self.hero_death.begin_pit(self.hero);self.hero_death.kind='secret_pit'
        self.solar.reset();self.rest.reset()
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False

    def finish_secret_descent(self):
        from jumpingjack.hero_death import HeroDeath
        death=self.hero_death
        self.hero.x=self.hero.px=death.hero_x;self.hero.y=self.hero.py=death.hero_y
        self.hero_death=HeroDeath()
        self.enter_secret_cave()

    def seal_secret_entry(self):
        from jumpingjack.main import Platform,pit_regions
        if not any(p.kind=='secret_rubble' for p in self.platforms):
            self.platforms.append(cave.entry_cover(Platform))
        self.pit_regions=pit_regions(self.platforms,self.level_id)

    def enter_secret_cave(self):
        from jumpingjack.savegame import capture
        if self.level_id!=3 or getattr(self,'secret_cave',None) is not None:return False
        parent=capture(self,session=False)
        self.secret_cave=dict(active=True,collected=[],banked=empty_cycle_stats(),parent=parent)
        self.reset_secret_passage();self.state='play';self.invuln=2.
        # Only the actual entrance falls from the ceiling. Resets, revival and
        # snapshot restoration keep their ordinary floor/spawn coordinates.
        self.hero.y=self.hero.py=-40.;self.hero.vy=120.;self.hero.grounded=False
        self.hero_animation.update(0.,self.hero,False,self.solar,self.rest)
        return True

    def bank_secret_attempt(self):
        if self.in_crypt:self.remember_crypt()
        for key,value in self.level_summary().items():self.secret_state['banked'][key]+=value

    def leave_secret_cave(self):
        return self.leave_secret_excursion() if self.in_secret_cave else False

    def leave_secret_excursion(self,*,completed=True,from_hades=False):
        from jumpingjack.savegame import capture,restore
        if not self.in_secret_excursion or self.in_hades or self.in_sewers or getattr(self,'in_secret_zeus',False):return False
        config=self.secret_config;secret_key=self.secret_key
        is_malibu=secret_key=='secret_malibu'
        if self.in_crypt:self.remember_crypt()
        if is_malibu:
            completed=completed and self.hero.x<=config.EXIT_X
            if completed:self.achievements.unlock(11)
        elif self.in_crypt:
            completed=completed and bool(self.secret_state['collected'])
            if completed:self.achievements.unlock(6)
        elif completed:self.achievements.unlock(0 if secret_key=='secret_cave' else 1)
        state=copy.deepcopy(self.secret_state)
        if is_malibu:
            beach=capture(self,session=False)
            beach.pop(secret_key)
            state['beach']=beach
        else:
            summary=self.level_summary()
            for key,value in state['banked'].items():summary[key]+=value
            state['banked']=empty_cycle_stats()
        preserved=dict(score=self.score,lives=self.lives,medallions=copy.deepcopy(self.medallions),
                       energy=self.energy.value,cheats=list(self.cheats),assisted=self.time_assisted)
        restore(self,state['parent'],restore_session=False,keep_achievements=True)
        state.update(active=False,parent=None)
        setattr(self,secret_key,state)
        if secret_key=='secret_cave':self.seal_secret_entry()
        elif secret_key=='secret_olympus':self.seal_olympus_entry()
        self.score=preserved['score'];self.lives=preserved['lives'];self.medallions=preserved['medallions']
        self.cheats=preserved['cheats'];self.time_assisted=self.time_assisted or preserved['assisted']
        self.energy.reset(preserved['energy'])
        if not is_malibu:
            self.level_score+=summary['score']
            self.deaths+=summary['deaths'];self.elapsed+=summary['elapsed'];self.previous_elapsed=self.elapsed
            self.timer_offset+=summary['elapsed']
            for key in self.level_stats:self.level_stats[key]+=summary[key]
        from jumpingjack.main import Hero,VIEW_W
        self.hero=Hero(*config.RETURN);self.hero.grounded=True
        self.hero_animation.reset();self.solar.reset();self.rest.reset();self.hero_death.active=False
        self.hero_animation.hero=self.hero;self.hero_animation.solar=self.solar;self.hero_animation.rest=self.rest
        self.cam=self.prev_cam=max(0,self.hero.x-VIEW_W*.4);self.invuln=2.;self.state='play'
        if secret_key=='secret_crypt':
            self.hero.face=-1
            self.cam=self.prev_cam=self.cam_y=self.prev_cam_y=0.
        if secret_key=='secret_olympus':
            from jumpingjack.campaign import CONFIGS
            self.cam_y=self.prev_cam_y=CONFIGS[8].floor_height(self.hero.x)-620
        if not is_malibu:self.laser_bolts.clear()
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
        if completed and not from_hades:self.autosave(returned=True)
        return True

    def collect_secret_medallions(self):
        if self.in_hades:return self.collect_hades_medallion()
        from jumpingjack.main import GOLD
        for index,anchor in enumerate(self.secret_config.MEDALLIONS):
            if index in self.secret_state['collected'] or not touches(self.hero,self.elapsed,anchor):continue
            self.secret_state['collected'].append(index);self.secret_state['collected'].sort()
            self.medallions.count+=1;self.level_stats['medallions']+=1;self.award_points(500)
            x,y=position(self.elapsed,anchor);self.burst(x,y,GOLD,24);self.sound('medallion',x)
            if self.medallions.redeem_extra_life():
                self.lives+=1;self.extra_life_notice=3.;self.sound('life')
