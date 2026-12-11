import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.savegame import capture,restore,validate
from support import finish_respawn
from jumpingjack.desert_level import WATER_Y
from jumpingjack.water_death import AMBUSH_TIME
from jumpingjack.hero_death import WATER_FALL_DEPTH


class WaterDeathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()

    def kill_above_river(self,x=1150,y=350,lives=3):
        g=self.g;g.new_game();g.start_level(2);g.state='play';g.lives=lives
        g.hero=Hero(x,y);enemy=g.beetle_motions[0]
        enemy.x=enemy.px=x-25;enemy.y=enemy.py=y-27
        with patch.object(enemy,'update'):g.update(STEP,0,False,False)
        self.assertEqual(g.hero_death.kind,'beetle');self.assertTrue(g.hero_death.active)

    def reach_dead_water(self):
        g=self.g
        for _ in range(500):
            g.update(STEP,1,True,True,fire=True,down=True)
            if g.hero_death.kind=='water_fall':return
            self.assertTrue(g.hero_death.active,'Corpse disappeared before hitting water')
        self.fail('Corpse never reached the river')

    def test_dead_body_hits_water_once_without_ambush_or_second_life_cost(self):
        g=self.g
        for lives in (1,3):
            with patch.object(g,'sound') as sound:
                self.kill_above_river(lives=lives);self.reach_dead_water()
                self.assertEqual((g.lives,g.deaths),(lives-1,1))
                self.assertGreater(g.hero.y,WATER_Y+WATER_FALL_DEPTH)
                self.assertLessEqual(g.hero.y,WATER_Y+WATER_FALL_DEPTH+35)
                finish_respawn(g)
            names=[call.args[0] for call in sound.call_args_list]
            self.assertEqual(names.count('water_entry'),1)
            self.assertNotIn('crocodile_death',names)
            self.assertEqual((g.lives,g.deaths),(lives-1,1))
            self.assertEqual(g.state,'game_over' if lives==1 else 'play')

    def test_high_corpse_keeps_falling_and_bridge_landing_does_not_splash(self):
        g=self.g;self.kill_above_river(y=-180)
        for _ in range(145):g.update(STEP,0,False,False)
        self.assertTrue(g.hero_death.active)
        self.assertEqual(g.hero_death.kind,'beetle')
        self.reach_dead_water()
        self.kill_above_river(x=1380,y=350)
        with patch.object(g,'sound') as sound:finish_respawn(g)
        self.assertNotIn('water_entry',[call.args[0] for call in sound.call_args_list])
        self.assertEqual((g.lives,g.deaths),(2,1))

    def test_dead_water_pause_snapshot_and_rendering_never_replay_ambush(self):
        g=self.g;self.kill_above_river();self.reach_dead_water()
        g.update(STEP,0,False,False);g.enter_menu('pause');saved=copy.deepcopy(capture(g))
        validate(saved)
        with patch.object(g,'sound') as sound:
            for _ in range(90):g.update(STEP,0,False,False)
            self.assertEqual(capture(g),saved)
            restore(g,saved);g.resume_from_menu()
            with patch.object(g.native_canvas,'blit',wraps=g.native_canvas.blit) as blit,\
                 patch.object(g.native_canvas,'blit_faded',wraps=g.native_canvas.blit_faded) as faded,\
                 patch('pygame.transform.smoothscale',side_effect=AssertionError('late scale')):
                for t in (0.,.4,.7,1.):
                    g.hero_death.elapsed=g.hero_death.previous_elapsed=t
                    g.water_death_sprites.draw(g.canvas,g.hero_death,g.hero,400,670,1,g.animation_bank,corpse=g.beetle_death_sprites)
                self.assertFalse(any(c.args[0] is actor for c in faded.call_args_list for actor in g.water_death_sprites.actors))
                # After the first splash fades, no second ambush splash exists.
                g.hero_death.elapsed=g.hero_death.previous_elapsed=.9;blit.reset_mock()
                g.draw_hero(400,670,1)
                self.assertFalse(any(c.args[0] is splash for c in blit.call_args_list
                                     for splash in (g.water_death_sprites.splash,g.water_death_sprites.corpse_splash)))
            finish_respawn(g)
        self.assertNotIn('crocodile_death',[call.args[0] for call in sound.call_args_list])

    def test_splash_then_scream_follow_entry_and_ambush_once(self):
        g=self.g;g.sound_on=True
        self.assertAlmostEqual(g.sounds['water_entry'].get_length(),AMBUSH_TIME,delta=.003)
        for lives in (1,3):
            events=[]
            def hear(name,x=None,events=events):
                if name in ('water_entry','crocodile_death'):events.append((name,g.hero_death.elapsed))
            with patch.object(g,'sound',side_effect=hear):
                self.collide(lives=lives)
                for _ in range(280):g.update(STEP,0,False,False)
            self.assertEqual([name for name,_ in events],['water_entry','crocodile_death'])
            self.assertEqual(events[0][1],0.)
            self.assertAlmostEqual(events[1][1],AMBUSH_TIME,delta=STEP)
            self.assertLess(events[1][1]+g.sounds['crocodile_death'].get_length(),g.hero_death.duration)

    def test_pause_defers_scream_and_saved_ambush_does_not_replay(self):
        g=self.g;self.collide()
        for _ in range(30):g.update(STEP,0,False,False)
        g.enter_menu('pause')
        with patch.object(g,'sound') as sound:
            for _ in range(90):g.update(STEP,0,False,False)
            sound.assert_not_called()
            g.resume_from_menu()
            for _ in range(60):g.update(STEP,0,False,False)
            self.assertEqual(sum(c.args==('crocodile_death',) for c in sound.call_args_list),1)
        saved=capture(g)
        with patch.object(g,'sound') as sound:
            restore(g,saved)
            for _ in range(20):g.update(STEP,0,False,False)
        self.assertFalse(any(c.args[0] in ('water_entry','crocodile_death') for c in sound.call_args_list))

    def test_water_sequence_respects_effects_volume_and_mute(self):
        g=self.g;g.settings.sound_volume=35;g.apply_sound_volume()
        for name in ('water_entry','crocodile_death'):
            self.assertAlmostEqual(g.sounds[name].get_volume(),.35,delta=.01)
        g.sound_on=False
        with patch.object(g.spatial_audio,'play') as play:
            self.collide()
            for _ in range(100):g.update(STEP,0,False,False)
            play.assert_not_called()
        g.sound_on=True;g.settings.sound_volume=100;g.apply_sound_volume()

    def collide(self,vx=0,vy=600,lives=3):
        g=self.g;g.new_game();g.start_level(2);g.state='play';g.lives=lives
        g.hero=Hero(1150.,WATER_Y-2.);g.hero.vx=vx;g.hero.vy=vy;g.invuln=100
        for _ in range(60):
            g.update(STEP,0,False,False)
            if g.hero_death.active:break
        self.assertTrue(g.hero_death.active);self.assertEqual(g.hero_death.kind,'water')
        self.assertFalse(g.hero.floating)

    def test_real_entry_keeps_momentum_sinks_and_costs_one_life(self):
        g=self.g
        for vx in (-340,0,340):
            for vy in (100,1200):
                self.collide(vx,vy);x,y=g.hero.x,g.hero.y
                for _ in range(40):g.update(STEP,-1,True,True,fire=True,down=True)
                self.assertGreater(g.hero.y,y)
                if vx:self.assertGreater((g.hero.x-x)*(1 if vx>0 else -1),0)
                self.assertFalse(g.solar.active);self.assertFalse(g.hero.floating)
                self.assertEqual((g.lives,g.deaths),(2,1))
                finish_respawn(g)
                self.assertEqual((g.lives,g.deaths,g.state,g.energy.value),(2,1,'play',60))

    def test_last_life_finishes_bite_and_submersion_before_game_over(self):
        g=self.g
        with patch.object(g.gamepads,'rumble') as rumble:
            self.collide(lives=1);rumble.assert_called_once_with('water_entry',duration=550)
            for _ in range(200):g.update(STEP,0,False,False)
            self.assertEqual(g.state,'play');self.assertFalse(g.resurrection.active)
            finish_respawn(g)
            self.assertEqual(g.state,'game_over');self.assertAlmostEqual(g.hero_death.elapsed,2.6)
            self.assertEqual([c.args[0] for c in rumble.call_args_list],['water_entry','death','laser_fall','game_over'])
        with patch.object(g.native_canvas,'blit') as blit,patch.object(g.native_canvas,'blit_faded') as faded:
            g.water_death_sprites.draw(g.canvas,g.hero_death,g.hero,400,670,1,g.animation_bank)
            blit.assert_not_called();faded.assert_not_called()
        g.draw(1,present=False)

    def test_pause_save_and_reload_at_entry_bite_and_submersion(self):
        g=self.g
        for ticks in (20,110,245):
            self.collide()
            for _ in range(ticks):g.update(STEP,0,False,False)
            g.enter_menu('pause');data=copy.deepcopy(capture(g))
            for _ in range(10):g.update(STEP,1,True,True)
            self.assertEqual(capture(g),data)
            restore(g,data);self.assertEqual(capture(g),data)
            bad=copy.deepcopy(data);bad['hero_death']['x']=5000
            with self.assertRaises(ValueError):validate(bad)
            with patch.object(g.gamepads,'rumble') as rumble:
                g.resume_from_menu();self.assertTrue(rumble.called)
            finish_respawn(g);self.assertEqual((g.lives,g.deaths),(2,1))

    def test_rendering_uses_preloaded_cells_and_does_not_change_simulation(self):
        g=self.g;self.collide()
        with patch.object(pg.image,'load',side_effect=AssertionError('runtime load')),\
             patch.object(pg.transform,'smoothscale',side_effect=AssertionError('runtime scale')),\
             patch.object(pg.transform,'flip',side_effect=AssertionError('runtime mirror')):
            for i in range(80):
                g.hero_death.elapsed=i/79*2.6;g.hero_death.previous_elapsed=max(0,g.hero_death.elapsed-STEP)
                for face in (-1,1):
                    g.hero_death.hero_face=face;before=copy.deepcopy(capture(g))
                    g.water_death_sprites.draw(g.canvas,g.hero_death,g.hero,400,670,1,g.animation_bank)
                    self.assertEqual(capture(g),before)

    def test_bridge_posts_occlude_falling_hero_and_water_death_without_warning(self):
        g=self.g;g.new_game();g.start_level(2);g.state='play';g.invuln=100
        bridge=next(p for p in g.platforms if p.kind=='bridge')
        x=bridge.x+bridge.w*.92
        g.hero=Hero(x,WATER_Y-2);g.hero.vy=600
        g.cam=g.prev_cam=400.
        order=[]
        original_hero=g.draw_hero;original_front=g.desert_art.bridge_foreground
        def hero(*args,**kwargs):
            order.append('hero');return original_hero(*args,**kwargs)
        def front(*args,**kwargs):
            order.append('posts');return original_front(*args,**kwargs)
        with patch.object(g,'draw_hero',side_effect=hero),\
             patch.object(g.desert_art,'bridge_foreground',side_effect=front),\
             patch.object(g,'hud_notice') as notice:
            for dying in (False,True):
                if dying:g.update(STEP,0,False,False)
                g.cam=g.prev_cam=400.
                order.clear();g.draw(1,present=False)
                self.assertLess(order.index('hero'),order.index('posts'))
                px,py=g.canvas.point((x-400,620))
                self.assertEqual(tuple(g.native_canvas.surface.get_at((px,py)))[:3],(81,57,32))
                self.assertFalse(any('RIVIÈRE' in c.args[0] for c in notice.call_args_list))
