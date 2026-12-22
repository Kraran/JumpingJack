import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import Mock,patch
import pygame as pg
from jumpingjack.spatial_audio import SpatialAudio,StereoPan,AmbientSource,stereo_gains
from jumpingjack.solar import SolarRay,WINDUP
from jumpingjack.main import Hero,Platform,Game


class SpatialMixerTests(unittest.TestCase):
    def test_transition_gain_preserves_stereo_position_and_mute(self):
        audio,channels=self.mixer(1);audio.play(Mock(),-640,0)
        channels[0].get_busy.return_value=True
        audio.gain=.5;audio.update(0);channels[0].set_volume.assert_called_with(.5,0.)
        audio.gain=0.;audio.update(0);channels[0].set_volume.assert_called_with(0.,0.)
        audio.gain=1.;audio.update(0,False);channels[0].set_volume.assert_called_with(0.,0.)
        audio.update(0);channels[0].set_volume.assert_called_with(1.,0.)

    def mixer(self,count=2):
        with patch('jumpingjack.spatial_audio.pg.mixer.get_init',return_value=(44100,-16,2)),\
             patch('jumpingjack.spatial_audio.pg.mixer.get_num_channels',return_value=8),\
             patch('jumpingjack.spatial_audio.pg.mixer.set_num_channels'),\
             patch('jumpingjack.spatial_audio.pg.mixer.Channel') as factory:
            channels=[Mock() for _ in range(count)]
            for channel in channels:channel.get_busy.return_value=False
            factory.side_effect=channels
            audio=SpatialAudio(640,count)
        return audio,channels

    def test_pan_is_symmetric_clamped_and_constant_power(self):
        for x in (-2000,-640,-320,0,320,640,2000):
            left,right=stereo_gains(100+x,100)
            self.assertAlmostEqual(left*left+right*right,1)
            self.assertAlmostEqual(left,stereo_gains(100-x,100)[1])
        self.assertAlmostEqual(stereo_gains(-640,0)[1],0)
        self.assertAlmostEqual(stereo_gains(640,0)[0],0)

    def test_simultaneous_voices_remain_independent_and_never_steal(self):
        audio,channels=self.mixer()
        sound=Mock();audio.play(sound,-640,0);channels[0].get_busy.return_value=True
        audio.play(sound,640,0);channels[1].get_busy.return_value=True
        self.assertIsNone(audio.play(sound,0,0))
        for channel in channels:channel.play.assert_called_once_with(sound)
        self.assertAlmostEqual(channels[0].set_volume.call_args.args[1],0)
        self.assertAlmostEqual(channels[1].set_volume.call_args.args[0],0)

    def test_ambient_loop_falls_off_with_distance_and_keeps_stereo_pan(self):
        audio,channels=self.mixer();sound=Mock();source=AmbientSource(0,1000,.22)
        channel=audio.play(sound,source,0,loops=-1)
        self.assertIs(channel,channels[0]);channel.play.assert_called_once_with(sound,loops=-1,fade_ms=180)
        gains=[]
        for listener in (0,250,500,750,1000,1500):
            audio._position(channel,source,listener,True)
            left,right=channel.set_volume.call_args.args
            gains.append((left*left+right*right)**.5)
        self.assertAlmostEqual(gains[0],.22);self.assertEqual(gains,sorted(gains,reverse=True))
        self.assertEqual(gains[-2:],[0.,0.])
        audio._position(channel,source,-500,True)
        left,right=channel.set_volume.call_args.args;self.assertGreater(right,left)
        audio._position(channel,source,500,True)
        left,right=channel.set_volume.call_args.args;self.assertGreater(left,right)
        audio._position(channel,source,0,False);channel.set_volume.assert_called_with(0.,0.)

    def test_reverb_tail_holds_last_pan_after_ray_ends(self):
        from jumpingjack.cave_audio import ReverbSource
        value=[StereoPan(.3)];source=ReverbSource(lambda:value[0])
        self.assertEqual(source(),StereoPan(.3))
        value[0]=StereoPan(1.);self.assertEqual(source(),StereoPan(1.))
        value[0]=None;self.assertEqual(source(),StereoPan(1.))
        value[0]=StereoPan(-1.);self.assertEqual(source(),StereoPan(1.))

    def test_world_sound_changes_pan_when_listener_moves(self):
        audio,channels=self.mixer();audio.play(Mock(),100,0)
        channels[0].get_busy.return_value=True
        audio.update(740)
        left,right=channels[0].set_volume.call_args.args
        self.assertAlmostEqual(left,1);self.assertAlmostEqual(right,0)

    def test_moving_source_mute_and_interruption(self):
        audio,channels=self.mixer();position=[640]
        audio.play(Mock(),lambda:position[0],0);channels[0].get_busy.return_value=True
        position[0]=-640;audio.update(0)
        self.assertAlmostEqual(channels[0].set_volume.call_args.args[0],1)
        audio.update(0,False);channels[0].set_volume.assert_called_with(0.,0.)
        position[0]=None;audio.update(0);channels[0].stop.assert_called_once()

    def test_centered_announcements_and_no_audio_device(self):
        audio,channels=self.mixer();audio.play(Mock(),None,10000)
        channels[0].set_volume.assert_called_with(1.,1.)
        with patch('jumpingjack.spatial_audio.pg.mixer.get_init',return_value=None):
            silent=SpatialAudio();silent.play(Mock(),0,0);silent.update(0);silent.stop()

    def test_finished_voice_can_be_reused_without_old_source(self):
        audio,channels=self.mixer(1)
        audio.play(Mock(),-640,0);audio.play(Mock(),640,0)
        channels[0].get_busy.return_value=True;audio.update(0)
        self.assertAlmostEqual(channels[0].set_volume.call_args.args[0],0)
        audio.stop();channels[0].stop.assert_called_once();self.assertFalse(audio.active)

    def test_explicit_sweep_starts_centered_and_reaches_each_side(self):
        for face in (-1,1):
            audio,channels=self.mixer(1);ray=SolarRay();ray.powered=True;ray.facing=face
            ray.visual_elapsed=WINDUP
            audio.play(Mock(),ray.sound_pan,10000);channels[0].get_busy.return_value=True
            left,right=channels[0].set_volume.call_args.args
            self.assertAlmostEqual(left,right)
            ray.visual_elapsed=WINDUP+.16;audio.update(-5000)
            left,right=channels[0].set_volume.call_args.args
            self.assertGreater(right if face>0 else left,left if face>0 else right)
            self.assertGreater(min(left,right),.1)
            ray.visual_elapsed=WINDUP+.32;audio.update(8000)
            left,right=channels[0].set_volume.call_args.args
            self.assertAlmostEqual(right if face>0 else left,1)
            self.assertAlmostEqual(left if face>0 else right,0)
            ray.visual_elapsed=None;audio.update(8000);channels[0].stop.assert_called_once()


class SolarTipTests(unittest.TestCase):
    def ray(self,face=1):
        hero=Hero(1000,500);hero.face=face
        ray=SolarRay(effect=object());ray.powered=True;ray.facing=face
        return ray,hero

    def test_front_progresses_from_hands_to_range_in_both_directions(self):
        for face in (-1,1):
            ray,hero=self.ray(face);positions=[]
            for age in (WINDUP,WINDUP+.02,WINDUP+.04,WINDUP+.08):
                ray.visual_elapsed=age;positions.append(ray.sound_x(hero,[]))
            start,_,end=ray.geometry(hero,[])
            self.assertAlmostEqual(positions[0],start)
            self.assertAlmostEqual(positions[-1],end)
            self.assertEqual(sorted((x-start)*face for x in positions),[(x-start)*face for x in positions])

    def test_front_stops_at_wall_and_uses_frozen_tail_origin(self):
        ray,hero=self.ray();ray.visual_elapsed=.25
        wall=Platform(1150,400,50,200)
        self.assertAlmostEqual(ray.sound_x(hero,[wall]),1150)
        ray.tail_root=(hero.x,hero.y);hero.x+=200
        self.assertAlmostEqual(ray.sound_x(hero,[wall]),1150)
        ray.visual_elapsed=None;self.assertIsNone(ray.sound_x(hero,[]))

    def test_audio_pan_takes_time_even_after_the_visual_tip_reaches_its_end(self):
        for face in (-1,1):
            ray,hero=self.ray(face);ray.visual_elapsed=WINDUP
            self.assertEqual(ray.sound_pan(),StereoPan(0.))
            ray.visual_elapsed=WINDUP+.08
            self.assertAlmostEqual(ray.sound_x(hero,[]),ray.geometry(hero,[])[2])
            self.assertLess(abs(ray.sound_pan().value),.2)
            ray.visual_elapsed=WINDUP+.16;self.assertAlmostEqual(ray.sound_pan().value,face*.5)
            ray.visual_elapsed=WINDUP+.32;self.assertEqual(ray.sound_pan(),StereoPan(face))


class GameSpatialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.game=Game(True)
    @classmethod
    def tearDownClass(cls):cls.game.close()
    def setUp(self):
        self.game.new_game();self.game.state='play';self.game.settings_path=None
        self.game.sound_on=True

    def test_real_mixer_is_stereo_and_ray_keeps_its_own_channel(self):
        game=self.game;self.assertEqual(pg.mixer.get_init()[2],2)
        self.assertEqual(len(game.spatial_audio.channels),32)
        game.solar.powered=True;game.solar.visual_elapsed=WINDUP
        ray_channel=game.sound('solar');self.assertIsNotNone(ray_channel)
        other=game.sound('robot_scorpion',game.hero.x+400)
        self.assertIsNotNone(other)
        self.assertIs(ray_channel.get_sound(),game.sounds['solar'])
        self.assertIs(other.get_sound(),game.sounds['robot_scorpion'])

    def test_temple_and_marble_galleries_use_reverb_but_menus_and_other_levels_are_dry(self):
        game=self.game
        for level in (3,7):
            game.start_level(level);game.state='play'
            with patch.object(game.spatial_audio,'play') as play:
                for name in ('gem','jump','barrel','robot_beetle','robot_gyrosphere',
                             'hoplite_destruction','blade_death','sword_death','fire_death'):
                    game.sound(name,game.hero.x+200)
                    self.assertIs(play.call_args.args[0],game.cave_sounds[name])
                    self.assertEqual(play.call_args.args[1],game.hero.x+200)
                game.sound('menu_confirm');self.assertIs(play.call_args.args[0],game.sounds['menu_confirm'])
                game.state='pause';game.sound('gem');self.assertIs(play.call_args.args[0],game.sounds['gem'])
        for level in (1,2,4,5,6,8):
            game.start_level(level);game.state='play'
            with patch.object(game.spatial_audio,'play') as play:
                game.sound('gem');self.assertIs(play.call_args.args[0],game.sounds['gem'])

    def test_enemy_explosions_and_pottery_pass_world_position(self):
        game=self.game;game.start_level(3);game.solar.powered=True;game.solar.elapsed=.2
        expected=[('robot_vulture',e.x) for e in game.vultures]
        expected += [('robot_scorpion',e.x) for e in game.scorpions]
        expected += [('robot_gyrosphere',e.x) for e in game.gyrospheres]
        expected += [('robot_beetle',x) for _,x,_ in game.beetles()]
        expected += [(f'pottery_{i%3}',vase.center) for i,vase in enumerate(game.vases)]
        with patch.object(game.solar,'bounds',return_value=pg.Rect(-1000,-1000,100000,100000)),\
             patch.object(game,'sound') as sound:
            game.solar_hits()
        self.assertCountEqual([call.args for call in sound.call_args_list],expected)

    def test_mute_updates_active_voices_immediately_and_reset_clears_them(self):
        game=self.game;game.sound('robot_scorpion',game.hero.x-640)
        with patch.object(game.spatial_audio,'update',wraps=game.spatial_audio.update) as update:
            game.toggle_sound();update.assert_called_with(game.hero.x,False)
        game.new_game();self.assertFalse(game.spatial_audio.active)
