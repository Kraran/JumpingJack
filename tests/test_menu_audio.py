import math
import unittest
from jumpingjack.menu_audio import PROFILES,samples


class MenuPaletteTests(unittest.TestCase):
    def test_palette_has_clean_centered_stereo_and_expected_durations(self):
        for kind,(duration,_) in PROFILES.items():
            audio=samples(kind,44100,2)
            self.assertEqual(len(audio),round(duration*44100)*2)
            self.assertEqual(audio[::2],audio[1::2])
            self.assertEqual(audio[0],0)
            self.assertLess(max(abs(v) for v in audio),5000)
            self.assertLess(abs(audio[-1]),16)

    def test_confirmation_ascends_and_back_descends_like_fluvial_strike(self):
        rate=44100
        def frequency(audio,start,end):
            window=audio[round(start*rate):round(end*rate)]
            crossings=sum(a<=0<b for a,b in zip(window,window[1:]))
            return crossings/(end-start)
        for kind,first,second in (('confirm',760,1140),('back',1000,660)):
            audio=samples(kind,rate,1)
            self.assertAlmostEqual(frequency(audio,.01,.045),first,delta=35)
            self.assertAlmostEqual(frequency(audio,.065,.1),second,delta=35)

    def test_navigation_is_softer_than_confirmation(self):
        def rms(kind):
            audio=samples(kind,44100,1)
            return math.sqrt(sum(v*v for v in audio)/len(audio))
        self.assertLess(rms('move'),rms('confirm')*.6)
