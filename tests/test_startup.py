import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch
from jumpingjack.main import Game,STEP


class StartupPreparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):self.g.reset();self.g.state='play';self.g.time=0;self.g.invuln=100

    def test_offscreen_preparation_preserves_gameplay_and_does_not_present_or_readback(self):
        g=self.g
        before=(dict(g.hero.__dict__),g.cam,g.prev_cam,g.time,g.elapsed,g.rng.getstate(),
                g.state,list(g.particles),set(g.taken),g.last_present,list(g.frame_intervals),list(g.submission_times))
        with patch.object(g.native_canvas,'present',side_effect=AssertionError('screen swap')),patch.object(g.native_canvas,'capture',side_effect=AssertionError('GPU readback')):
            g.prepare_rendering()
        after=(dict(g.hero.__dict__),g.cam,g.prev_cam,g.time,g.elapsed,g.rng.getstate(),
               g.state,list(g.particles),set(g.taken),g.last_present,list(g.frame_intervals),list(g.submission_times))
        self.assertEqual(before,after)

    def test_preparation_restores_start_menu_bezel_including_manual_setting(self):
        g=self.g;original=g.settings.bezel
        try:
            for mode,expected in (('auto','solar'),('egypt','egypt'),('greece','greece'),('none',None)):
                g.settings.bezel=mode;g.state='title';g.sync_bezel()
                g.prepare_rendering()
                self.assertEqual(g.state,'title');self.assertEqual(g.native_canvas.bezel_theme,expected)
        finally:g.settings.bezel=original;g.sync_bezel()

    def test_first_five_seconds_need_no_new_fonts_texts_or_common_rasters(self):
        g=self.g;g.prepare_rendering()
        texts=set(g.text_cache);primitives=set(g.native_canvas.primitives)
        with patch('jumpingjack.main.pg.font.SysFont',side_effect=AssertionError('lazy font in play')):
            for frame in range(300):
                for step in range(2):
                    g.time+=STEP
                    g.update(STEP,1,30<=frame<90,frame==30 and step==0,
                             fire=frame in (10,170) and step==0,down=110<=frame<145)
                g.draw(.5,present=False)
        self.assertEqual(set(g.text_cache),texts)
        self.assertEqual(set(g.native_canvas.primitives),primitives)

    def test_all_shard_counter_glyphs_are_already_prepared(self):
        # Counters are drawn glyph by glyph, so every value of every level is covered.
        for size in (20,23):
            for glyph in '0123456789/':
                self.assertIn((glyph,size,(237,194,105),False,'outlined'),self.g.text_cache)

    def test_counter_draws_from_glyphs_without_new_texts(self):
        g=self.g;texts=set(g.text_cache)
        for text in ('00 / 52','47 / 52','100 / 103','4 / 4'):
            g.counter_text(text,(0,0),23,(237,194,105),max_width=76)
        self.assertEqual(set(g.text_cache),texts)


if __name__=='__main__':unittest.main()
