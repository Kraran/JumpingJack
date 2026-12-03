import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,create_game


class CloseTests(unittest.TestCase):
    def test_close_is_safe_when_init_did_not_finish(self):
        game=Game.__new__(Game)
        game.close();game.close()
        self.assertTrue(game._closed)

    def test_init_failure_after_pygame_init_shuts_pygame_down(self):
        with patch('jumpingjack.main.pg.display.get_desktop_sizes',side_effect=RuntimeError('desktop')),\
             patch('jumpingjack.main.pg.quit',wraps=pg.quit) as quit:
            with self.assertRaises(RuntimeError) as raised:
                create_game(True)
            self.assertEqual(str(raised.exception),'desktop')
            self.assertEqual(quit.call_count,1)
        self.assertFalse(pg.get_init())
        self.assertFalse(pg.display.get_init())
        self.assertFalse(pg.mixer.get_init())

    def test_second_close_is_a_noop(self):
        game=Game(True)
        with patch.object(game.native_canvas,'release',wraps=game.native_canvas.release) as release,\
             patch.object(game.menu_music,'close',wraps=game.menu_music.close) as music,\
             patch.object(game.gamepads,'close',wraps=game.gamepads.close) as pads,\
             patch.object(game.screenshots,'close',wraps=game.screenshots.close) as shots,\
             patch('jumpingjack.main.pg.quit',wraps=pg.quit) as quit:
            game.close();game.close()
            self.assertEqual(release.call_count,1)
            self.assertEqual(music.call_count,1)
            self.assertEqual(pads.call_count,1)
            self.assertEqual(shots.call_count,1)
            self.assertEqual(quit.call_count,1)
        self.assertTrue(game._closed)
        self.assertFalse(pg.get_init())

    def test_run_then_finalizer_closes_once(self):
        game=Game(True)
        with patch.object(game.native_canvas,'release',wraps=game.native_canvas.release) as release,\
             patch.object(game.menu_music,'close',wraps=game.menu_music.close) as music,\
             patch.object(game.gamepads,'close',wraps=game.gamepads.close) as pads,\
             patch.object(game.screenshots,'close',wraps=game.screenshots.close) as shots,\
             patch('jumpingjack.main.pg.quit',wraps=pg.quit) as quit:
            try:game.run(frames=1)
            finally:game.close()
            self.assertEqual(release.call_count,1)
            self.assertEqual(music.call_count,1)
            self.assertEqual(pads.call_count,1)
            self.assertEqual(shots.call_count,1)
            self.assertEqual(quit.call_count,1)
        self.assertTrue(game._closed)
        self.assertFalse(pg.get_init())


if __name__=='__main__':unittest.main()
