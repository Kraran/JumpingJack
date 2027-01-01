"""Frozen end-of-level results and the only player-facing save boundary."""
from jumpingjack.results_art import ResultsArt
from jumpingjack.portable_data import ASSETS_DIR
from jumpingjack.localization import fill
from jumpingjack.best_times import centiseconds,course

STAT_KEYS=('shards','medallions','kills','props')
WORLD_KEYS=(*STAT_KEYS,'elapsed','deaths','score')
REVEAL_TIME=1.8


def empty_stats():return dict.fromkeys(STAT_KEYS,0)


def empty_world_stats():return dict.fromkeys((*WORLD_KEYS,'life_bonus'),0)


def empty_cycle_stats():return dict.fromkeys(WORLD_KEYS,0)


class LevelResults:
    def cycle_summary(self):
        return {key:self.cycle_totals[key]+value for key,value in self.level_summary().items()}

    def show_cycle_finale(self):
        self.cycle_finale=True;self.victory_started=self.time
        self.menu.results_cycle=True;self.menu.selected['win']=0;self.menu.message=''
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
        self.gamepads.stop_rumble();self.spatial_audio.stop()
        self.prepare_results_labels();self.sync_menu_music();self.menu_sound('confirm')

    def boss_pending(self):
        if self.in_hades or self.secret_victory:return False
        return self.encounter_class() is not None and self.sobek is None

    def level_summary(self, *, include_malibu=True):
        summary=dict(self.level_stats,elapsed=self.elapsed,deaths=self.deaths,score=self.level_score)
        malibu=getattr(self,'secret_malibu',None)
        if include_malibu and self.level_id==17 and malibu and 'beach' in malibu:
            beach=malibu['beach']
            totals=dict(beach['level_stats'],elapsed=beach['elapsed'],deaths=beach['deaths'],score=beach['level_score'])
            for key in summary:summary[key]+=totals[key]+malibu['banked'][key]
        return summary

    def timer_seconds(self):
        if self.in_secret_excursion:
            if course(self) is None:return None
            return max(0.,self.elapsed-self.timer_offset)
        elapsed=max(0.,self.elapsed-self.timer_offset)
        if self.sobek is not None:elapsed+=self.world_totals['elapsed']
        return elapsed

    def time_key(self):
        key='boss-'+self.secret_victory if self.secret_victory else course(self)
        return f'{self.difficulty}/{key}' if key else None

    def record_time(self):
        self.new_record=False
        seconds=self.secret_duration if self.secret_victory else self.timer_seconds()
        if seconds is None or self.cheats or self.time_assisted or getattr(self,'is_attract',False):return
        try:self.new_record=self.best_times.submit(self.time_key(),centiseconds(seconds),self.player)
        except (OSError,ValueError):
            self.menu.message='Record non enregistré.' if self.settings.language=='fr' else 'Time record not saved.'

    def show_secret_victory(self,key,duration):
        # The world-specific boss art is resident at victory, not at game startup.
        self.secret_victory=key;self.secret_duration=duration
        if key not in self.results_art.stages:
            self.results_art.compute_stages(self,secret=key)
            self.native_canvas.preload([self.results_art.stages[key]])
        self.state='win';self.victory_started=self.time
        self.victory_lives=self.lives;self.victory_lives_sounded=0
        self.menu.selected['win']=0;self.menu.message='';self.menu.results_boss=True
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
        self.gamepads.stop_rumble();self.spatial_audio.stop()
        self.autosave()
        self.record_time()
        self.prepare_results_labels()
        self.sound('new_record' if self.new_record else 'win')

    def results_summary(self):
        summary=self.level_summary()
        if self.secret_victory:
            for key in WORLD_KEYS:summary[key]+=self.secret_state['banked'][key]
        elif self.sobek is not None:
            for key in WORLD_KEYS:summary[key]+=self.world_totals[key]
        return summary

    def results_bonus_lives(self):
        from jumpingjack.balance import cycle_multiplier
        if self.secret_victory:return 0
        if self.sobek is None:return self.victory_lives
        return self.world_totals['life_bonus']//(100*cycle_multiplier(self.cycle))

    def prepare_results(self):
        for size in (12,13,14,15,16,17,18,19,20,21,22,23,24,36,38):self.font(size)
        for size in (36,38):self.font(size,True)
        if not hasattr(self,'results_art'):self.results_art=ResultsArt(self,ASSETS_DIR)
        from jumpingjack.cycle_finale import CycleFinaleArt,draw_finale,GOLD
        if not hasattr(self,'cycle_art'):self.cycle_art=CycleFinaleArt(self,ASSETS_DIR)
        from copy import copy
        from jumpingjack.results_view import draw_results
        preview=copy(self);preview.asset_owner=self;preview.sound_on=False;preview.victory_started=None;preview.sobek=None
        preview.secret_victory=None
        preview.level_stats=empty_stats();preview.score=preview.level_score=0
        boss_layout=self.menu.results_boss;cycle_layout=self.menu.results_cycle
        try:
            for level in range(1,21):
                preview.level_id=level;draw_results(preview)
                if preview.encounter_class() is not None:
                    preview.sobek=preview.encounter_class()();draw_results(preview);preview.sobek=None
            draw_finale(preview)
            for slot in range(1,6):
                self.cache_text(fill('Partie sauvegardée dans l’emplacement {slot}.',self.settings.language,slot=slot),18,GOLD)
        finally:self.menu.results_boss=boss_layout;self.menu.results_cycle=cycle_layout
        self.native_canvas.preload([*self.results_art.images,*self.cycle_art.images])

    def prepare_results_labels(self):
        from copy import copy
        from jumpingjack.results_view import draw_results
        preview=copy(self);preview.asset_owner=self;preview.sound_on=False
        if self.cycle_finale:
            from jumpingjack.cycle_finale import draw_finale
            draw_finale(preview)
        else:draw_results(preview)
        self.native_canvas.preload(list(self.text_cache.values()))

    def results_ready(self):
        return self.victory_started is None or self.time-self.victory_started>=REVEAL_TIME

    def finish_results_reveal(self):
        if self.victory_started is not None:self.victory_started=self.time-REVEAL_TIME-1
        self.victory_lives_sounded=self.results_bonus_lives()

    def autosave(self,*,returned=False):
        from jumpingjack.savegame import AUTO_SAVE,capture
        if getattr(self,'is_attract',False):return
        if self.state=='duo':
            if not self.can_save():return
        elif self.lives<=0:return
        elif returned:
            if self.state!='play':return
        elif not self.can_save():return
        if getattr(self,'duo_player',False):
            if self.duo is not None:self.duo.autosave_pending=True
            return
        try:
            self.saves.write(AUTO_SAVE,capture(self))
        except (OSError,ValueError,TypeError):
            message='Échec de la sauvegarde. La case précédente est conservée.'
        else:
            message='Sauvegarde automatique effectuée.'
        if returned or self.state=='duo':self.control_notice(message)
        else:self.menu.message=message

    def can_save(self):
        if self.state=='duo':return not self.duo.over
        return ((self.level_bonus_awarded or self.secret_victory=='zeus') and self.lives>0 and not (self.attract is not None and self.attract.active)
                and self.state in ('win','save','overwrite'))

    def results_action(self,action):
        if action in ('left','right','up','down'):
            self.menu.selected['win']=1-self.menu.selected['win'];self.menu_sound('move')
        elif action=='back':
            self.menu.selected['win']=0
        elif action=='activate':
            if not self.results_ready():self.finish_results_reveal();return
            if self.menu.selected['win']==0:self.continue_or_restart()
            else:self.enter_menu('save')

    def draw_victory(self):
        if self.cycle_finale:
            from jumpingjack.cycle_finale import draw_finale
            draw_finale(self);return
        from jumpingjack.results_view import draw_results
        draw_results(self)
