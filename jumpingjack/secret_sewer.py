"""Progression through the sewers, using the normal level recap boundary."""
from jumpingjack import sewer_levels


class SecretSewerGame:
    sewer_stage=0

    @property
    def in_sewers(self):return self.sewer_stage!=0

    @property
    def sewer_config(self):return sewer_levels.LEVELS[self.sewer_stage]

    def start_sewer(self,stage):
        self.sewer_stage=stage
        self.reset(preserve_energy=True)
        self.state='play'

    def enter_sewers(self):
        x=self.hero.x-sewer_levels.ENTRY_CAMERA
        y=self.hero.y
        velocity=max(120.,self.hero.vy)
        self.bank_run_stats()
        self.sewer_stage=1
        self.reset_secret_passage()
        self.state='play'
        self.hero.x=self.hero.px=x
        self.hero.y=self.hero.py=y
        self.hero.vy=velocity
        self.hero.grounded=False
        self.cam_y=self.prev_cam_y=0.

    def complete_sewer(self):
        if self.level_bonus_awarded:return
        self.achievements.unlock(6+self.sewer_stage)
        if self.sewer_stage==4:self.achievements.finish(self.level_id)
        self.victory_lives=self.lives
        self.award_points(self.sewer_stage*1000+self.lives*100)
        self.level_bonus_awarded=True
        self.victory_started=self.time
        self.victory_lives_sounded=0
        self.menu.selected['win']=0
        self.menu.message=''
        self.pending_jump=self.pending_drop=self.pending_fire=self.pending_activity=False
        self.gamepads.stop_rumble()
        self.spatial_audio.stop()
        self.state='win'
        self.autosave()
        self.prepare_results_labels()
        self.sound('win')

    def continue_sewer(self):
        self.bank_run_stats()
        if self.sewer_stage==4:
            self.start_level(14,preserve_energy=True)
        else:
            self.sewer_stage+=1
            self.reset(preserve_energy=True)
        self.resume_from_menu()
