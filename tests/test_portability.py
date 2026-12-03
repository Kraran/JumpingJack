import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import pygame as pg
from jumpingjack import portability
from jumpingjack.portability import DEFAULT_DESKTOP_SIZE,SANS,SERIF,desktop_size,sys_font,valid_size


class DesktopSizeTests(unittest.TestCase):
    def test_first_valid_desktop_size_is_unchanged(self):
        with patch('jumpingjack.portability.pg.display.get_desktop_sizes',return_value=[(2560,1440),(1920,1080)]):
            self.assertEqual(desktop_size(),(2560,1440))

    def test_empty_list_uses_the_current_display_size(self):
        with patch('jumpingjack.portability.pg.display.get_desktop_sizes',return_value=[]),\
             patch('jumpingjack.portability.pg.display.Info',return_value=SimpleNamespace(current_w=1600,current_h=900)):
            self.assertEqual(desktop_size(),(1600,900))

    def test_invalid_sizes_and_info_fall_back_to_full_hd(self):
        info=SimpleNamespace(current_w=-1,current_h=-1)
        for sizes in ([],[(0,0)],[(-1,720)],[None],[(1920,)],[(1920.0,1080.0)]):
            with self.subTest(sizes=sizes),patch('jumpingjack.portability.pg.display.get_desktop_sizes',return_value=sizes),\
                 patch('jumpingjack.portability.pg.display.Info',return_value=info):
                self.assertEqual(desktop_size(),DEFAULT_DESKTOP_SIZE)

    def test_sdl_errors_fall_back_to_full_hd(self):
        with patch('jumpingjack.portability.pg.display.get_desktop_sizes',side_effect=pg.error('no display')),\
             patch('jumpingjack.portability.pg.display.Info',side_effect=pg.error('no display')):
            self.assertEqual(desktop_size(),(1920,1080))

    def test_size_validation(self):
        self.assertTrue(valid_size((1,1)));self.assertFalse(valid_size((True,True)))
        self.assertFalse(valid_size(None));self.assertFalse(valid_size((0,1080)))

    def test_game_survives_an_empty_desktop_size_list(self):
        from jumpingjack.main import Game
        with patch('jumpingjack.portability.pg.display.get_desktop_sizes',return_value=[]),\
             patch('jumpingjack.portability.pg.display.Info',return_value=SimpleNamespace(current_w=0,current_h=0)):
            game=Game(True)
        try:self.assertEqual(game.desktop_size,DEFAULT_DESKTOP_SIZE)
        finally:game.close()


class FontFallbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):pg.init()
    @classmethod
    def tearDownClass(cls):pg.quit()

    def test_windows_fonts_stay_first_in_each_chain(self):
        sans=[name.strip() for name in SANS.split(',')];serif=[name.strip() for name in SERIF.split(',')]
        self.assertEqual((sans[0],serif[0]),('Segoe UI','Georgia'))
        self.assertTrue({'Noto Sans','DejaVu Sans','Liberation Sans','Arial'}<=set(sans))
        self.assertTrue({'DejaVu Serif','Liberation Serif','Noto Serif'}<=set(serif))

    def test_helper_requests_the_chains_with_size_and_weight(self):
        with patch('jumpingjack.portability.pg.font.SysFont') as make:
            sys_font(27);sys_font(88,True);sys_font(23,True,True)
        self.assertEqual([call.args for call in make.call_args_list],[(SANS,27),(SERIF,88),(SERIF,23)])
        self.assertEqual([call.kwargs for call in make.call_args_list],[dict(bold=False),dict(bold=False),dict(bold=True)])

    def test_fonts_render_when_the_windows_fonts_are_missing(self):
        real=pg.font.SysFont
        def without_windows(name,*args,**kwargs):
            names=[item.strip() for item in name.split(',') if item.strip() not in ('Segoe UI','Georgia')]
            return real(', '.join(names),*args,**kwargs)
        with patch('jumpingjack.portability.pg.font.SysFont',side_effect=without_windows):
            for font in (sys_font(27),sys_font(88,True),sys_font(23,True,True)):
                image=font.render('JUMPING JACK · Échap',True,(255,255,255))
                self.assertGreater(image.get_width(),0);self.assertGreater(image.get_height(),0)

    def test_unknown_fonts_still_give_a_usable_default(self):
        with patch.object(portability,'SANS','No Such Font, Another Missing One'):
            self.assertGreater(sys_font(20).size('Test')[0],0)


if __name__=='__main__':unittest.main()
