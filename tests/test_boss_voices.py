"""Every boss speaks: intro, fury at 60 % and 30 % of life, defeat, and the hero's game over."""
import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import subprocess
import unittest
from pathlib import Path
import imageio_ffmpeg
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.sobek import Sobek
from jumpingjack.ares import Ares
from jumpingjack.hades import Hades
from jumpingjack.lohengrin import Lohengrin
from jumpingjack.m16 import M16
from jumpingjack.zeus import Zeus
from jumpingjack.pyroclaste import Pyroclaste
from jumpingjack.solar import SolarRay
from jumpingjack.energy import SolarEnergy
from jumpingjack import boss_voices
from jumpingjack.boss_voices import BossVoice,LINES,VOICED,sound_key,voice_file

AUDIO=Path(__file__).resolve().parents[1]/'assets'/'audio'


def hit_until_dead(boss):
    """Every event of a fight where each shot of the ray lands."""
    boss.state='idle';boss.guard='high';hero=Hero(500,525);hero.grounded=True
    energy=SolarEnergy();events=[]
    for _ in range(boss.max_hp):
        ray=SolarRay();energy.reset(100)
        for i in range(60):
            ray.update(STEP,hero,i==0,energy);boss.ray(ray,hero,[])
        events.append((boss.hp,list(boss.events)));boss.events.clear()
        if boss.state=='phase':boss.change('idle')
    assert boss.hp==0,boss.hp
    return events


class VoiceFiles(unittest.TestCase):
    def test_every_line_is_an_optimised_vorbis_file(self):
        # Each recording keeps its format: Sobek in stereo, Ares in mono…
        stereo,mono='44100 Hz, stereo','44100 Hz, mono'
        formats={'sobek':'48000 Hz, stereo','ares':mono,'hades':stereo,'lohengrin':mono,'m16':mono,'zeus':stereo,
                 'pyroclaste':{'intro':stereo,'defeat':stereo,'fury60':mono}}
        self.assertEqual(set(VOICED),set(formats))
        for boss in VOICED:
            for line in LINES:
                path=AUDIO/voice_file(boss,line)
                self.assertTrue(path.is_file(),path)
                self.assertLess(path.stat().st_size,400_000,path)
                info=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-i',str(path)],
                                    capture_output=True,text=True).stderr
                expected=formats[boss] if isinstance(formats[boss],str) else formats[boss][path.stem.split('-')[2]]
                self.assertIn(f'Audio: vorbis, {expected}',info,path)
                # No cover picture left in the file (some recordings carry one).
                self.assertNotIn('Video:',info,path)

    def test_pyroclaste_says_one_recording_at_two_moments(self):
        self.assertEqual(voice_file('pyroclaste','victory'),voice_file('pyroclaste','intro'))
        self.assertEqual(voice_file('pyroclaste','fury30'),voice_file('pyroclaste','fury60'))
        self.assertEqual(voice_file('sobek','victory'),'sobek-voice-victory-v1.ogg')
        sounds=boss_voices.load(AUDIO)
        if sounds:
            for line in LINES:self.assertIn(sound_key('pyroclaste',line),sounds)
        self.assertEqual(sorted(p.name for p in AUDIO.glob('pyroclaste-voice-*.ogg')),
                         ['pyroclaste-voice-defeat-v1.ogg','pyroclaste-voice-fury60-v1.ogg','pyroclaste-voice-intro-v1.ogg'])


class FuryEvent(unittest.TestCase):
    def test_fury_is_announced_once_when_crossing_60_then_30_percent(self):
        # Lohengrin never shoots, but still announces each step of his fury.
        for cls in (Sobek,Ares,Lohengrin,M16):
            events=hit_until_dead(cls())
            fury=[hp for hp,names in events if 'fury' in names]
            # 12 hp: below 60 % from 7 hp (< 7.2), below 30 % from 3 hp (< 3.6).
            self.assertEqual(fury,[7,3],cls.__name__)
            self.assertIn('defeat',events[-1][1]);self.assertNotIn('fury',events[-1][1])
        # Hades, Zeus and Pyroclaste have 15 hp: below 60 % from 8 hp (< 9), below 30 % from 4 hp (< 4.5).
        for cls in (Hades,Zeus,Pyroclaste):
            events=hit_until_dead(cls())
            self.assertEqual([hp for hp,names in events if 'fury' in names],[8,4],cls.__name__)


class FakeChannel:
    def __init__(self):self.sound=None;self.paused=False
    def get_sound(self):return self.sound
    def stop(self):self.sound=None
    def pause(self):self.paused=True
    def unpause(self):self.paused=False


class FakeBoss:save_key='sobek'


class FakeGame(BossVoice):
    def __init__(self):
        self.sobek=FakeBoss();self.state='play';self.played=[]
        self.sounds={sound_key('sobek',line):object() for line in LINES}
    def sound(self,name,x=None):
        channel=FakeChannel();channel.sound=self.sounds[name];self.played.append((name,channel));return channel


class VoiceMixin(unittest.TestCase):
    def test_a_new_line_cuts_the_previous_one(self):
        g=FakeGame();g.boss_voice('intro');first=g.played[0][1]
        g.fury_voice(1.5)
        self.assertIsNone(first.get_sound())
        self.assertEqual([name for name,_ in g.played],['sobek_voice_intro','sobek_voice_fury60'])
        g.fury_voice(2.);g.fury_voice(1.)
        self.assertEqual(g.played[-1][0],'sobek_voice_fury30');self.assertEqual(len(g.played),3)

    def test_pause_holds_the_line_and_play_resumes_it(self):
        g=FakeGame();channel=g.boss_voice('fury60')
        g.state='pause';g.update_boss_voice();self.assertTrue(channel.paused)
        g.state='settings';g.update_boss_voice();self.assertTrue(channel.paused)
        g.state='play';g.update_boss_voice();self.assertFalse(channel.paused)

    def test_a_channel_reused_by_another_sound_is_left_alone(self):
        g=FakeGame();channel=g.boss_voice('intro');other=object();channel.sound=other
        g.boss_voice('defeat');self.assertIs(channel.get_sound(),other)

    def test_silent_bosses_and_the_title_demo(self):
        g=FakeGame();g.sobek.save_key='unknown';self.assertIsNone(g.boss_voice('intro'))
        g=FakeGame();g.is_attract=True;self.assertIsNone(g.boss_voice('intro'))
        g=FakeGame();g.sobek=None;self.assertIsNone(g.boss_voice('intro'))
        self.assertEqual(g.played,[])


class VoiceIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        g=self.g;g.hotseat=None;g.new_game();g.start_level(4);g.state='play';g.sound_on=False
        self.lines=[];g.boss_voice=self.lines.append
    def tearDown(self):del self.g.boss_voice

    def test_sounds_are_loaded_when_the_mixer_works(self):
        if not self.g.sounds:self.skipTest('pas de mixeur audio')
        for line in LINES:self.assertIn(sound_key('sobek',line),self.g.sounds)
        self.assertEqual(set(boss_voices.load(AUDIO)),{sound_key(boss,line) for boss in VOICED for line in LINES+boss_voices.EXTRA_LINES.get(boss,())})
        for line in LINES:self.assertIn(sound_key('ares',line),self.g.sounds)

    def test_intro_at_arena_entry_but_not_after_a_death(self):
        g=self.g;g.enter_sobek();self.assertEqual(self.lines,['intro'])
        g.kill_hero();g.respawn_hero();self.assertEqual(self.lines,['intro'])

    def test_ares_speaks_at_his_arena_entry(self):
        g=self.g;g.start_level(8);g.state='play';g.enter_sobek()
        self.assertEqual(g.sobek.save_key,'ares');self.assertEqual(self.lines,['intro'])

    def test_fury_and_defeat_lines_follow_the_boss_events(self):
        g=self.g;g.enter_sobek();self.lines.clear();g.invuln=100;g.sobek.state='idle'
        for hp,expected in ((8,[]),(7,['fury60']),(4,['fury60']),(3,['fury60','fury30'])):
            g.sobek.hp=hp;g.sobek.events.append('fury' if hp in (7,3) else 'hit')
            g.update(STEP,0,False,False);self.assertEqual(self.lines,expected,hp)
        g.sobek.hp=0;g.sobek.change('defeat');g.sobek.events.append('defeat')
        g.update(STEP,0,False,False);self.assertEqual(self.lines[-1],'defeat')

    def test_game_over_in_the_arena_is_the_boss_victory(self):
        g=self.g;g.enter_sobek();self.lines.clear();g.lives=1;g.resurrection.active=False;g.kill_hero()
        self.assertEqual(g.state,'game_over');self.assertEqual(self.lines,['victory'])

    def test_game_over_outside_an_arena_is_silent(self):
        g=self.g;g.lives=1;g.resurrection.active=False;g.kill_hero()
        self.assertEqual(g.state,'game_over');self.assertEqual(self.lines,[])



class HadesDistantVoice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        g=self.g;g.hotseat=None;g.new_game();g.start_level(8);g.state='play';g.enter_secret_olympus()
        self.played=[];g.sound=lambda name,x=None:self.played.append((name,x))
        g.hero=Hero(1700,621);g.hero.vy=220;g.hero.grounded=False
        g.update(STEP,0,False,False);self.assertTrue(g.in_hades)
    def tearDown(self):del self.g.sound

    def distant(self):return [x for name,x in self.played if name=='hades_voice_distant']

    def test_file_is_loaded_with_the_other_lines(self):
        self.assertIn('hades_voice_distant',boss_voices.load(AUDIO))
        path=AUDIO/'hades-voice-distant-v1.ogg';self.assertLess(path.stat().st_size,100_000)

    def test_heard_once_three_seconds_into_the_fall_slightly_from_the_right(self):
        from jumpingjack.spatial_audio import StereoPan
        g=self.g;g.invuln=99
        start=g.elapsed
        while g.elapsed-start<3.-2*STEP:
            g.update(STEP,0,False,False);self.assertEqual(self.distant(),[],g.elapsed)
        for _ in range(3):g.update(STEP,0,False,False)
        self.assertEqual(len(self.distant()),1)
        pan=self.distant()[0];self.assertIsInstance(pan,StereoPan);self.assertTrue(0<pan.value<.5)
        for _ in range(300):g.update(STEP,0,False,False)
        self.assertEqual(len(self.distant()),1)


    def test_leaving_before_three_seconds_cancels_it(self):
        g=self.g;g.new_game();g.start_level(1);g.state='play'
        for _ in range(400):g.update(STEP,0,False,False)
        self.assertEqual(self.distant(),[])


if __name__=='__main__':unittest.main()
