import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,STEP
from jumpingjack.gpu_render import TEXT_CACHE_LIMIT,MAX_RESIDENT_TEXTURES


class StartupStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()

    def test_play_without_new_game_records_history(self):
        # `python -m jumpingjack --play` enters play straight from __init__.
        g=self.g;g.state='play'
        for _ in range(8):g.update(STEP,0,False,False)
        self.assertEqual((g.sewer_stage,g.sewer_medals),(0,[]))
        self.assertTrue(g.timeline.frames)

    def test_rewind_snapshot_is_compact_and_keeps_shared_geometry(self):
        from jumpingjack.time_control import Snapshot
        g=self.g;g.start_level(1);g.state='play';p=g.platforms[0];g.hero.drop_support=p
        snapshot=Snapshot(g,{'hero':g.hero,'score':g.score})
        self.assertIsInstance(snapshot.data,bytes)
        first,second=snapshot.load(),snapshot.load()
        self.assertIsNot(first['hero'],g.hero);self.assertIsNot(first['hero'],second['hero'])
        self.assertIs(first['hero'].drop_support,p);self.assertEqual(first['hero'].x,g.hero.x)

    def test_rewind_snapshot_falls_back_to_a_deep_copy_for_unpicklable_state(self):
        from jumpingjack.time_control import Snapshot
        g=self.g;g.start_level(1);marker=lambda:None
        snapshot=Snapshot(g,{'hero':g.hero,'callback':marker})
        self.assertIsNone(snapshot.data)
        restored=snapshot.load()
        self.assertIs(restored['callback'],marker);self.assertIsNot(restored['hero'],g.hero)
        self.assertEqual(restored['hero'].x,g.hero.x)

    def test_closing_waits_until_held_keys_are_released(self):
        # Quitting by holding Enter must not leave its auto-repeat to the console.
        g=self.g;naps=[]
        with patch('jumpingjack.main.pg.key.get_pressed',side_effect=[(1,),(1,),(0,)]):
            g.wait_for_key_release(sleep=naps.append)
        self.assertEqual(len(naps),2)
        now=[0.]
        def clock():now[0]+=.5;return now[0]
        with patch('jumpingjack.main.pg.key.get_pressed',return_value=(1,)):
            g.wait_for_key_release(timeout=3.,clock=clock,sleep=naps.append)
        self.assertLessEqual(len(naps),2+6)

    def test_startup_texts_and_textures_fit_their_caches(self):
        g=self.g
        self.assertLess(len(g.text_cache),TEXT_CACHE_LIMIT)
        self.assertLess(len(g.native_canvas.textures),MAX_RESIDENT_TEXTURES)

    def test_text_cache_keeps_recently_drawn_texts(self):
        g=self.g;first=g.cache_text('QZX 1',20);g.cache_text('QZX 2',20)
        self.assertIs(g.cache_text('QZX 1',20),first)
        self.assertIs(list(g.text_cache.values())[-1],first)

    def test_escape_on_game_over_continues_instead_of_quitting(self):
        g=self.g;g.new_game();g.score=500;g.state='game_over'
        pg.event.clear()
        pg.event.post(pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE,mod=0,unicode='\x1b',repeat=False))
        drawn=[]
        with patch.object(g,'close'),patch.object(g,'startup_intro',None),\
             patch.object(g,'draw',side_effect=lambda *a,**k:drawn.append(1)):
            g.run(frames=3)
        self.assertEqual(len(drawn),3)
        self.assertEqual(g.state,'initials')


class SplitModuleConstantsTests(unittest.TestCase):
    def test_extracted_modules_use_the_same_constants_as_main(self):
        from jumpingjack import main,game_input,hud
        for name in ('W','H','STEP','GOLD'):
            self.assertEqual(getattr(game_input,name),getattr(main,name),name)
        self.assertEqual(hud.GOLD,main.GOLD)
        self.assertEqual(hud.VIEW_W,main.VIEW_W)
        from jumpingjack import death_flow,game_update
        from jumpingjack import scene_drawing
        self.assertEqual(scene_drawing.VIEW_H,main.VIEW_H)
        from jumpingjack import menu_flow,asset_loading
        self.assertEqual(asset_loading.H,main.H)
        self.assertEqual(asset_loading.ROOT,main.ROOT)
        self.assertEqual(asset_loading.GOLD,main.GOLD)
        for module in (game_update,death_flow,scene_drawing,menu_flow):
            self.assertEqual(module.GOLD,main.GOLD,module.__name__)
            self.assertEqual(module.VIEW_W,main.VIEW_W,module.__name__)


if __name__=='__main__':unittest.main()
