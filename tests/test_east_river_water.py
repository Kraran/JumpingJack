import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,STEP
from jumpingjack.gpu_render import NativeCanvas
from jumpingjack.new_york_art import NewYorkArt,region_blit
from jumpingjack.savegame import capture,restore


class EastRiverWaterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.art=NewYorkArt.load(Path(__file__).resolve().parents[1]/'assets')
    @classmethod
    def tearDownClass(cls):pg.quit()

    def render(self,camera,time):
        native=NativeCanvas();native.begin()
        region_blit(native,self.art.far[13],-400-round(camera*.12))
        self.art.river.draw(native,camera,time)
        return native.capture()

    def test_reflections_move_but_city_shore_and_entire_bridge_pier_stay_fixed(self):
        for camera in (0,11456):
            a=self.render(camera,0);b=self.render(camera,1.1)
            self.assertNotEqual(pg.image.tobytes(a,'RGB'),pg.image.tobytes(b,'RGB'))
            self.assertEqual(pg.image.tobytes(a.subsurface((0,0,1920,804)),'RGB'),
                             pg.image.tobytes(b.subsurface((0,0,1920,804)),'RGB'))
            self.assertEqual(pg.image.tobytes(a.subsurface((0,904,1920,176)),'RGB'),
                             pg.image.tobytes(b.subsurface((0,904,1920,176)),'RGB'))
        # The visible foot of the pier is within this conservative protected area.
        self.assertEqual(pg.image.tobytes(a.subsurface((1320,804,590,45)),'RGB'),
                         pg.image.tobytes(b.subsurface((1320,804,590,45)),'RGB'))

    def test_loop_fractional_blend_and_repeated_time_are_deterministic(self):
        river=self.art.river
        a=pg.image.tobytes(self.render(2000,0),'RGB')
        self.assertEqual(a,pg.image.tobytes(self.render(2000,river.PERIOD),'RGB'))
        t=river.PERIOD/river.FRAMES*.5
        self.assertNotEqual(a,pg.image.tobytes(self.render(2000,t),'RGB'))
        self.assertEqual(pg.image.tobytes(self.render(2000,t),'RGB'),pg.image.tobytes(self.render(2000,t),'RGB'))
        self.assertAlmostEqual(river.sample(t)[2],.5)
        self.assertIn(river.atlas,self.art.images)

    def test_reflections_scroll_with_the_far_panorama_not_with_the_quay(self):
        a=self.render(2000,.43);b=self.render(2100,.43)
        self.assertEqual(pg.image.tobytes(a.subsurface((12,804,1800,100)),'RGB'),
                         pg.image.tobytes(b.subsurface((0,804,1800,100)),'RGB'))

    def test_animation_draw_loads_or_allocates_no_images(self):
        native=NativeCanvas();native.begin()
        with patch('pygame.image.load',side_effect=AssertionError('lazy image load')),\
             patch('pygame.Surface',side_effect=AssertionError('surface during animation')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('scale during animation')):
            self.art.river.draw(native,2000,.43)


class EastRiverClockTests(unittest.TestCase):
    def test_pause_and_save_restore_keep_the_level_clock_and_water_phase(self):
        with tempfile.TemporaryDirectory(prefix='jumpingjack-river-test-') as directory:
            root=Path(directory)
            g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
            try:
                g.start_level(13);g.state='play';g.elapsed=g.previous_elapsed=7.43
                before=g.new_york_art.river.sample(g.elapsed)
                flag_before=g.new_york_art.flag.sample(g.elapsed)
                g.state='pause'
                # The application loop suspends simulation while menus are open.
                with patch.object(g,'close'),patch.object(g.pacer,'wait'),patch('jumpingjack.main.pg.event.get',return_value=[]):
                    g.run(frames=12)
                self.assertEqual(g.new_york_art.river.sample(g.elapsed),before)
                self.assertEqual(g.new_york_art.flag.sample(g.elapsed),flag_before)
                snapshot=json.loads(json.dumps(capture(g)))
                g.new_game();restore(g,snapshot)
                self.assertEqual(g.new_york_art.river.sample(g.elapsed),before)
                self.assertEqual(g.new_york_art.flag.sample(g.elapsed),flag_before)
                self.assertEqual(g.previous_elapsed,g.elapsed)
                g.state='play';g.update(STEP,0,False,False)
                self.assertNotEqual(g.new_york_art.river.sample(g.elapsed),before)
            finally:g.close()
