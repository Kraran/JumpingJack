import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import pygame as pg
from jumpingjack import portability
from jumpingjack.portability import (DEFAULT_DESKTOP_SIZE,FONT_FILES,FallbackFont,SANS,SERIF,
                                   bundled_font,desktop_size,sys_font,valid_size)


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




ARROWS='←→↑↓'


class ArrowlessFont:
    """A font that reports and draws arrows as missing .notdef boxes."""

    def __init__(self,font):
        self._font=font

    def metrics(self,text):
        return [None if char in ARROWS else item for char,item in zip(text,self._font.metrics(text))]

    def render(self,text,antialias,color,background=None):
        replaced=''.join('\ufffe' if char in ARROWS else char for char in text)
        if background is None:return self._font.render(replaced,antialias,color)
        return self._font.render(replaced,antialias,color,background)

    def size(self,text):
        replaced=''.join('\ufffe' if char in ARROWS else char for char in text)
        return self._font.size(replaced)

    def __getattr__(self,name):return getattr(self._font,name)


def _bytes(image):
    return pg.image.tobytes(image,'RGBA')


class BundledFontTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):pg.init()
    @classmethod
    def tearDownClass(cls):pg.quit()

    def test_bundled_faces_and_license_live_in_the_game_folder(self):
        from jumpingjack.portable_data import ASSETS_DIR
        folder=ASSETS_DIR/'fonts'
        self.assertTrue((folder/'LICENSE.txt').is_file())
        license_text=(folder/'LICENSE.txt').read_text(encoding='utf-8')
        self.assertIn('Bitstream Vera',license_text)
        self.assertIn('Tavmjong Bah',license_text)
        self.assertIn('DejaVu changes are in public domain',license_text)
        for name in FONT_FILES.values():
            path=folder/name
            self.assertTrue(path.is_file(),name)
            self.assertGreater(path.stat().st_size,100_000)

    def test_bundled_faces_have_arrows_and_the_interface_scripts(self):
        sample='JUMPING JACK Échap Åå Çç Őő ß ← → ↑ ↓ Русский Български Српски Čeština Magyar Türkçe Íslenska'
        for serif,bold in FONT_FILES:
            font=bundled_font(24,serif,bold)
            stamp=font.render('\ufffe',True,(255,255,255))
            for char in sample:
                with self.subTest(font=FONT_FILES[serif,bold],char=char):
                    metrics=font.metrics(char)
                    self.assertTrue(metrics and metrics[0] is not None)
                    glyph=font.render(char,True,(255,255,255))
                    self.assertGreater(glyph.get_width(),0)
                    if char.strip():
                        self.assertNotEqual(_bytes(glyph),_bytes(stamp))

    def test_fallback_keeps_the_primary_look_when_glyphs_exist(self):
        primary=bundled_font(22)
        font=FallbackFont(primary,bundled_font(22,bold=True))
        color=(246,236,210)
        for text in ('JUMPING JACK','← →  Choisir','Русский ↑ ↓','Maintenir'):
            expected=primary.render(text,True,color)
            image=font.render(text,True,color)
            self.assertEqual(image.get_size(),expected.get_size(),text)
            self.assertEqual(_bytes(image),_bytes(expected),text)
            self.assertEqual(font.size(text),primary.size(text))

    def test_missing_arrows_are_taken_from_the_bundled_face(self):
        fallback=bundled_font(26)
        font=FallbackFont(ArrowlessFont(pg.font.SysFont('Arial, DejaVu Sans, Liberation Sans',26)),fallback)
        color=(255,255,255)
        text='Stick / ← →  Bouger    ↓ accroupir'
        self.assertTrue(any(font.missing(char) for char in ARROWS))
        image=font.render(text,True,color)
        broken=font.primary.render(text,True,color)
        self.assertNotEqual(_bytes(image),_bytes(broken))
        for char in ARROWS:
            glyph=font.render(char,True,color)
            expected=fallback.render(char,True,color)
            self.assertEqual(_bytes(glyph),_bytes(expected),char)
            tofu=font.primary.render(char,True,color)
            self.assertNotEqual(_bytes(glyph),_bytes(tofu),char)

    def test_ui_strings_with_arrows_render_without_a_notdef_glyph(self):
        from jumpingjack.input_bindings import AXIS_NAMES,Bindings,GROUPS,PAD_NAMES
        from jumpingjack.localization import CODES,translate
        sources=[
            '↑ ↓ / Stick  Choisir     Entrée / A  Valider     Échap / B  Retour',
            '↑ ↓ / Stick  Choisir     Entrée / A  Valider     Échap / B  Quitter',
            '↑ ↓ / Stick  Choisir     Entrée / A  Valider     Échap / B  Reprendre',
            'Stick / ← →  Bouger    A / Espace  Saut    Bas / S  Accroupir    RT / B / F  Tir    Maintenir A  Planer',
            '← → / Stick : rubriques · Échap / B : retour',
            'Manette : ↑ ↓ lettre · ← → position · A suivante · Start valider · B retour',
            '←  →','← → / Q D','Espace / ↑','A / croix haut',
            'Se déplacer : ← → ou Q / D · Stick gauche ou croix directionnelle.',
            'Sauter : Espace ou ↑ · A ou croix haut.',
            'S’accroupir : ↓ ou S · Stick ou croix bas.',
            'Move: ← → or Q / D · Left stick or D-pad.',
            'Jump: Space or ↑ · A or D-pad up.',
            'Crouch: ↓ or S · Stick or D-pad down.',
            'Choisir une case puis Entrée / A, ou cliquer. ← → : colonne · ↑ ↓ : ligne · Tab : onglet.',
            'Select a cell and press Enter / A, or click. ← →: column · ↑ ↓: row · Tab: section.',
        ]
        strings=set(PAD_NAMES.values())|set(AXIS_NAMES.values())
        bindings=Bindings()
        actions=[action for _,group in GROUPS for action in group]
        for language in CODES:
            for text in sources:
                strings.add(translate(text,language))
                strings.add(bindings.hint(text,language))
            for device in ('keyboard','pad'):
                for action in actions:
                    strings.add(bindings.label(device,action,language))
        with_arrows={text for text in strings if text and any(char in ARROWS for char in text)}
        self.assertGreaterEqual(len(with_arrows),20)
        font=sys_font(20)
        stamp=font.fallback.render('\ufffe',True,(255,255,255))
        tofu=_bytes(stamp)
        for text in sorted(with_arrows):
            image=font.render(text,True,(255,255,255))
            self.assertGreater(image.get_width(),0,text)
            for char in text:
                if char not in ARROWS:continue
                glyph=font.render(char,True,(255,255,255))
                self.assertGreater(glyph.get_width(),0,char)
                self.assertNotEqual(_bytes(glyph),tofu,f'{text!r} -> {char}')
                metrics=font.metrics(char)
                self.assertTrue(metrics and metrics[0] is not None,char)


if __name__=='__main__':unittest.main()
