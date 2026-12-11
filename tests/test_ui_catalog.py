import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import pygame as pg
from jumpingjack.portability import sys_font
from jumpingjack.ui_catalog import ROWS
from jumpingjack.localization import CODES,translate
from jumpingjack.balance import CYCLE_MULTIPLIER_CAP
from jumpingjack.input_bindings import Bindings
from jumpingjack.controls_menu import ControlsMenu
from jumpingjack.game_help import HelpBook,localized
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas


class InterfaceCatalogTests(unittest.TestCase):
    def test_results_help_and_english_aliases_follow_the_selected_language(self):
        from jumpingjack.level_results_catalog import SOURCES,ROWS as RESULTS,EXTRA_SOURCES,EXTRA
        for language in CODES:
            for index,source in enumerate(RESULTS['en']):
                self.assertEqual(translate(source,language),RESULTS[language][index])
            for index,source in enumerate(EXTRA['en']):
                self.assertEqual(translate(source,language),EXTRA[language][index])
            self.assertEqual(localized(RESULTS['en'][-1],language),RESULTS[language][-1])
            self.assertIn(RESULTS[language][-1],ROWS[language]['help'])
            self.assertEqual(len(SOURCES),len(RESULTS[language]))
            self.assertEqual(len(EXTRA_SOURCES),len(EXTRA[language]))

    def test_all_twenty_languages_cover_every_new_interface_text(self):
        self.assertEqual(set(ROWS),set(CODES))
        for language,groups in ROWS.items():
            self.assertEqual(set(groups),set(ROWS['fr']))
            for group,values in groups.items():
                self.assertEqual(len(values),len(ROWS['fr'][group]),(language,group))
                self.assertTrue(all(isinstance(value,str) and value.strip() for value in values))
            self.assertIn('(4000+300)×2=8600',groups['score'][10].replace(' ','').replace(',',''))
            self.assertIn('{cap}',groups['help'][18]);self.assertIn('{cap}',groups['score'][10])
            for source,group,index in ((ROWS['fr']['help'][18],'help',18),(ROWS['fr']['score'][10],'score',10)):
                shown=localized(source,language)
                self.assertIn(f'×{CYCLE_MULTIPLIER_CAP}',shown)
                self.assertNotIn('{cap}',shown)
                self.assertEqual(shown,groups[group][index].format(cap=CYCLE_MULTIPLIER_CAP))
            for group,i in (('ui',0),('help',3),('about',5),('notice',0)):
                self.assertEqual(translate(ROWS['fr'][group][i],language),groups[group][i])

    def test_english_source_aliases_do_not_force_english_in_other_languages(self):
        for language in CODES:
            self.assertEqual(translate('Restore default controls',language),ROWS[language]['ui'][24])
            self.assertEqual(translate('HELP',language),ROWS[language]['ui'][1])
            self.assertEqual(translate('Score',language),ROWS[language]['words'][13])
            if language!='fr':self.assertEqual(translate('Sauter',language),translate('Saut',language))

    def test_all_help_panels_and_input_dialogs_fit_in_every_language(self):
        pg.init();pg.display.set_mode((1,1));fonts={}
        def font(size,serif=False):
            key=(size,serif)
            if key not in fonts:fonts[key]=sys_font(round(size*1.5),serif)
            return fonts[key]
        native=NativeCanvas()
        rendered=[]
        game=SimpleNamespace(settings=SimpleNamespace(language='fr'),bindings=Bindings(),font=font,native_canvas=native,canvas=DesignCanvas(native))
        from jumpingjack.origin_story import StoryScreens
        from jumpingjack.portable_data import ASSETS_DIR
        game.story_art=StoryScreens(ASSETS_DIR)
        game.text=lambda value,*args,**kwargs:rendered.append(translate(value,game.settings.language))
        book=HelpBook();book.boss_icons=[(name,pg.Surface((24,48),pg.SRCALPHA)) for name in ('SOBEK','ARÈS','LOHENGRIN','M-16','PYROCLASTE')]
        book.icons={name:pg.Surface((24,48),pg.SRCALPHA) for name in ('beetle','croc','hoplite','knight','guard','film','vulture','gyro','scorpion','shard','vase','barrel','press','bin','medal','life')}
        try:
            with patch.object(book,'prepare_icons'),patch.object(book,'prepare_boss_icons'):
                for language in CODES:
                    with self.subTest(language=language):
                        game.settings.language=language;book.prepare(game)
                        self.assertEqual(len(book.panels),5)
                        rendered.clear();book.draw(game,0,0)
                        self.assertIn(translate('Jouer',language),rendered)
                        self.assertIn(translate('Retour',language),rendered)
                        editor=ControlsMenu();editor.prepare(game)
                        for mode in ('capture','conflict','reset'):
                            editor.mode=mode;editor.peers=['jump','glide'];editor.prepare(game)
                            self.assertIsNotNone(editor.dialog)
        finally:native.release();pg.quit()
