import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from jumpingjack.hero_death import FRAMES,HeroDeath
from jumpingjack.main import Game,STEP
from jumpingjack.savegame import capture,restore
from support import finish_respawn


class JennyDeathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)

    @classmethod
    def tearDownClass(cls):cls.g.close()

    def setUp(self):
        self.g.new_game(names=['JEN'],characters=['jenny'])
        self.g.state='play'

    def test_screams_follow_player_and_acoustics_without_changing_impacts(self):
        g=self.g;g.sound_on=True
        with patch.object(g.spatial_audio,'play') as play:
            for name in ('crocodile_death','pit_death','fire_death'):
                voice=g.jenny_voices[name]
                self.assertAlmostEqual(voice.get_length(),g.sounds[name].get_length(),delta=.005)
                g.sound(name);self.assertIs(play.call_args.args[0],voice)
            for name in ('water_entry','electric_death','blade_death','sword_death'):
                g.sound(name);self.assertIs(play.call_args.args[0],g.sounds[name])
            g.start_level(3)
            for name in ('pit_death','fire_death'):
                g.sound(name);self.assertIs(play.call_args.args[0],g.jenny_voices['cave_'+name])
                self.assertGreater(play.call_args.args[0].get_length(),g.jenny_voices[name].get_length()+.65)
            g.start_players(2,['JEN','JCK'],['jenny','jack'])
            g.sound('fire_death');self.assertIs(play.call_args.args[0],g.jenny_voices['fire_death'])
            g.hotseat.next_turn(g)
            g.sound('fire_death');self.assertIs(play.call_args.args[0],g.sounds['fire_death'])

    def test_water_ambush_uses_jenny_once_and_obeys_volume(self):
        g=self.g;g.sound_on=True
        with patch.object(g.settings,'sound_volume',40),patch.object(g.spatial_audio,'play') as play:
            g.apply_sound_volume()
            for sound in g.jenny_voices.values():self.assertAlmostEqual(sound.get_volume(),.4,delta=.01)
            g.kill_hero(water=True)
            for _ in range(120):g.update(STEP,0,False,False)
            self.assertEqual(sum(c.args[0] is g.jenny_voices['crocodile_death'] for c in play.call_args_list),1)
            play.reset_mock()
            with patch.object(g,'sound_on',False):g.sound('fire_death')
            play.assert_not_called()
        g.apply_sound_volume()

    def test_prepared_frames_and_mirrored_pivots(self):
        for clip in self.g.jenny_deaths.clips.values():
            self.assertEqual(len(clip.areas),FRAMES*2)
            for i in range(FRAMES):
                (left,x,y),(right,mx,my)=clip.areas[2*i:2*i+2]
                self.assertEqual(left.size,right.size)
                self.assertEqual((x+mx,y),(left.w-1,my))
                for area in (left,right):
                    self.assertTrue(clip.atlas.get_rect().contains(area))
                    self.assertGreater(clip.atlas.subsurface(area).get_bounding_rect().w,10)

    def test_all_causes_use_jenny_without_loading_during_play(self):
        g=self.g;bank=g.jenny_deaths
        causes={name:name for name in bank.clips}
        causes.update(secret_pit='pit',water_fall='beetle',hades='fire',
                      vulture='beetle',shark='beetle',gyrosphere='beetle',scorpion='beetle')
        with patch('pygame.image.load',side_effect=AssertionError('late load')), \
                patch('pygame.transform.flip',side_effect=AssertionError('late mirror')):
            for cause,key in causes.items():
                for face in (-1,1):
                    with self.subTest(cause=cause,face=face):
                        t={'water':1.,'water_fall':.05,'crocodile':.45}.get(cause,.2)
                        g.hero_death=HeroDeath(active=True,kind='fire' if cause=='hades' else cause,
                            hero_face=face,facing=face,x=320,y=620,elapsed=t,previous_elapsed=t)
                        g.sobek=SimpleNamespace(save_key='hades') if cause=='hades' else None
                        with patch.object(g.native_canvas,'blit') as blit,patch.object(g.native_canvas,'blit_faded') as fade:
                            if cause=='crocodile':g.draw_crocodiles(0,1)
                            else:g.draw_hero(320,620,1)
                            images=[c.args[0] for c in blit.call_args_list+fade.call_args_list]
                            self.assertIn(bank.clips[key].atlas,images)
                            if key=='fire':
                                self.assertIn(bank.violet if cause=='hades' else bank.flames.atlas,images)

    def test_restore_mid_death_and_respawn_then_switch_to_jack(self):
        g=self.g;g.kill_hero(beetle=g.beetle_motions[0])
        for _ in range(35):g.update(STEP,0,False,False)
        data=capture(g);g.new_game(names=['JCK']);restore(g,data)
        self.assertEqual(g.character,'jenny')
        clip=g.jenny_deaths.clips['beetle']
        with patch.object(clip,'draw',wraps=clip.draw) as draw:
            g.draw(1,present=False);draw.assert_called_once()
            finish_respawn(g)
            self.assertEqual((g.lives,g.deaths,g.character),(2,1,'jenny'))
            g.new_game(names=['JCK']);g.state='play'
            g.kill_hero(beetle=g.beetle_motions[0]);g.draw(1,present=False)
            self.assertEqual(g.character,'jack')
            draw.assert_called_once()
