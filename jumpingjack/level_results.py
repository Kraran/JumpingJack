"""Frozen end-of-level results and the only player-facing save boundary."""
from jumpingjack.results_art import ResultsArt
from jumpingjack.portable_data import ASSETS_DIR

STAT_KEYS=('shards','medallions','kills','props')
REVEAL_TIME=1.8


def empty_stats():return dict.fromkeys(STAT_KEYS,0)


class LevelResults:
    def prepare_results(self):
        for size in (12,13,14,15,16,17,18,19,20,21,22,23,24,36,38):self.font(size)
        for size in (36,38):self.font(size,True)
        if not hasattr(self,'results_art'):self.results_art=ResultsArt(self,ASSETS_DIR)
        from copy import copy
        from jumpingjack.results_view import draw_results
        preview=copy(self);preview.sound_on=False;preview.victory_started=None
        preview.level_stats=empty_stats();preview.score=preview.level_score=0
        boss_layout=self.menu.results_boss
        try:
            for level in range(1,21):preview.level_id=level;draw_results(preview)
        finally:self.menu.results_boss=boss_layout
        self.native_canvas.preload(self.results_art.images)

    def prepare_results_labels(self):
        from copy import copy
        from jumpingjack.results_view import draw_results
        preview=copy(self);preview.sound_on=False
        draw_results(preview)
        self.native_canvas.preload(list(self.text_cache.values()))

    def results_ready(self):
        return self.victory_started is None or self.time-self.victory_started>=REVEAL_TIME

    def finish_results_reveal(self):
        if self.victory_started is not None:self.victory_started=self.time-REVEAL_TIME-1
        self.victory_lives_sounded=self.victory_lives

    def can_save(self):
        return (self.level_bonus_awarded and self.lives>0 and not self.attract.active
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
        from jumpingjack.results_view import draw_results
        draw_results(self)
