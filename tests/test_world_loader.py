import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import threading
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack import world_assets
from jumpingjack.main import Game
from jumpingjack.world_loader import WorldLoader


class FakeArt:
    def __init__(self,name):
        self.name=name;self.images=[pg.Surface((4,4),pg.SRCALPHA)]


def fake_steps(log=None,block=None):
    def steps(game,key,assets):
        for name in world_assets.BY_KEY[key].attributes:
            if block is not None:block.wait()
            if log is not None:log.append(name)
            yield name,FakeArt(name)
    return steps


class LoaderGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):pg.init();pg.display.set_mode((1,1))

    def test_nothing_is_built_while_the_gate_is_closed(self):
        log=[]
        with patch.object(world_assets,'steps',fake_steps(log)):
            loader=WorldLoader(object())
            loader.request('bavaria')
            loader.thread.join(.2)
            self.assertEqual(log,[]);self.assertTrue(loader.running)
            loader.allow(True);loader.thread.join(2)
            key,lot=loader.take()
        self.assertEqual(key,'bavaria')
        self.assertEqual(list(lot),list(world_assets.BY_KEY['bavaria'].attributes))
        self.assertIsNone(loader.take())

    def test_hold_waits_for_the_attribute_in_progress(self):
        started=threading.Event();release=threading.Event();log=[]
        def steps(game,key,assets):
            started.set();release.wait()
            log.append('first');yield 'bavaria_art',FakeArt('first')
            log.append('second');yield 'crypt_art',FakeArt('second')
        with patch.object(world_assets,'steps',steps):
            loader=WorldLoader(object());loader.request('bavaria');loader.allow(True)
            started.wait(2)
            holder=threading.Thread(target=loader.hold);holder.start()
            holder.join(.2);self.assertTrue(holder.is_alive())  # still building 'first'
            release.set();holder.join(2);self.assertFalse(holder.is_alive())
            loader.thread.join(.2)
            self.assertEqual(log,['first'])  # the gate stayed closed afterwards
            loader.cancel()
        self.assertIsNone(loader.key)

    def test_a_failed_lot_is_reported_to_the_display_thread(self):
        def steps(game,key,assets):
            raise OSError('missing image');yield
        with patch.object(world_assets,'steps',steps):
            loader=WorldLoader(object());loader.request('egypt');loader.finish()
            with self.assertRaises(OSError):loader.take()


class WorldFlowTests(unittest.TestCase):
    """The real game rules, with tiny fake lots instead of the art."""
    @classmethod
    def setUpClass(cls):
        cls.g=Game(headless=True)

    @classmethod
    def tearDownClass(cls):cls.g.close()

    def setUp(self):
        g=self.g
        self.patch=patch.object(world_assets,'steps',fake_steps());self.patch.start()
        g.headless_assets=False  # free worlds as the real game does
        for key in list(g.loaded_worlds):
            if key!='egypt':g.unload_world(key)

    def tearDown(self):
        g=self.g;g.world_loader.cancel()
        for key in list(g.loaded_worlds):
            if key!='egypt':g.unload_world(key)
        self.patch.stop();g.headless_assets=True
        if 'egypt' not in g.loaded_worlds:
            g.headless_assets=True;g.load_world('egypt')

    def frames(self,count=20):
        for _ in range(count):
            self.g.update_world_loading()
            if self.g.world_loader.thread is not None:self.g.world_loader.thread.join(.01)

    def test_a_level_keeps_only_its_world_and_never_loads_during_play(self):
        g=self.g;g.new_game();g.start_level(5);g.state='play'
        self.assertEqual(g.loaded_worlds,{'greece'})
        self.frames()
        self.assertIsNone(g.world_loader.key)
        self.assertEqual(g.loaded_worlds,{'greece'})

    def test_results_after_a_boss_prepare_the_next_world_but_not_before_it(self):
        g=self.g;g.new_game();g.start_level(8);g.state='win'
        self.assertTrue(g.boss_pending())
        self.frames();self.assertEqual(g.loaded_worlds,{'greece'})  # the boss is still to come
        g.enter_sobek();g.state='play';self.frames();self.assertIsNone(g.world_loader.key)
        g.state='win';self.frames(60)
        self.assertEqual(g.loaded_worlds,{'greece','bavaria'})
        g.world_journey.begin(1,2);g.state='travel';self.frames()
        g.world_journey.elapsed=1.;g.finish_world_journey()
        self.assertEqual((g.level_id,g.loaded_worlds),(9,{'bavaria'}))

    def test_skipping_the_journey_waits_for_the_world_instead_of_playing_without_it(self):
        g=self.g;g.new_game();g.start_level(12);g.enter_sobek();g.state='win'
        g.world_journey.begin(2,3);g.state='travel'
        g.world_journey.elapsed=1.;g.finish_world_journey()
        self.assertEqual((g.level_id,g.state,g.loaded_worlds),(13,'play',{'new_york'}))

    def test_title_keeps_egypt_and_prepares_the_next_demo_world(self):
        g=self.g;g.new_game();g.start_level(17);g.state='title';g.menu.origin='title'
        g.demo_world='hollywood'
        self.frames(80)
        self.assertEqual(g.loaded_worlds,{'egypt','hollywood'})
        g.demo_world='bavaria';self.frames(80)
        self.assertEqual(g.loaded_worlds,{'egypt','bavaria'})

    def test_a_level_code_keeps_the_world_prepared_on_the_title(self):
        g=self.g;g.load_world('new_york');g.state='title';g.menu.origin='title'
        released=[]
        with patch.object(type(g),'unload_world',lambda game,key:released.append(key)),\
             patch.object(type(g),'load_world',lambda game,key:self.fail(f'{key} loaded again')):
            g.new_game();g.start_level(13)
        self.assertEqual(released,['egypt'])
        g.loaded_worlds.discard('egypt')

    def test_demo_plays_one_world_then_moves_to_the_next(self):
        g=self.g;g.load_world('greece');g.demo_world='greece'
        g.attract.start()
        try:
            self.assertEqual(g.attract.world,'greece')
            for _ in range(8):
                g.attract.next_level()
                self.assertIn(g.attract.selection[1],range(5,9))
        finally:g.attract.wake()
        self.assertEqual(g.demo_world,'bavaria')
        g.demo_world='new_york';g.attract.start()  # not prepared yet: Egypt instead
        try:self.assertEqual(g.attract.world,'egypt')
        finally:g.attract.wake()


if __name__=='__main__':unittest.main()
