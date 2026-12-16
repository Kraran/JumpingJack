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


if __name__=='__main__':unittest.main()
