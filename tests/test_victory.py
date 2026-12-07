import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
import unittest
from unittest.mock import patch
from jumpingjack.main import Game
from jumpingjack.savegame import capture
from jumpingjack.localization import CODES,translate


class VictoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()

    def test_every_level_renders_its_actual_results_without_changing_the_game(self):
        g=self.g
        from jumpingjack.boss_encounters import encounter_class
        for level_id in range(1,21):
            with self.subTest(level=level_id):
                g.new_game();g.start_level(level_id)
                g.taken={0,1,2};g.elapsed=125.9;g.deaths=2
                g.level_stats.update(shards=3,medallions=1,kills=7,props=4)
                g.complete_level();g.finish_results_reveal()
                before=json.loads(json.dumps(capture(g)))
                with patch.object(g,'text',wraps=g.text) as text,\
                     patch.object(g.results_art,'number',wraps=g.results_art.number) as number:
                    g.draw(.5,present=False)
                calls=[call.args[0] for call in text.call_args_list]
                heading=f'NIVEAU {level_id:02} TERMINÉ'
                if level_id%4==0:
                    self.assertIn(encounter_class(level_id).defeat_title,calls)
                    self.assertIn(f'{heading} · CYCLE 1',calls)
                else:self.assertIn(heading,calls)
                for label in ('Continuer','Sauvegarder','Éclats ramassés','Ennemis vaincus','Vies perdues','Temps'):
                    self.assertIn(label,calls)
                values=[call.args[1] for call in number.call_args_list]
                for value in (3,1,7,4,2,'02:05'):self.assertIn(value,values)
                self.assertEqual(json.loads(json.dumps(capture(g))),before)

    def test_results_preserve_numbers_in_every_supported_language(self):
        source='3 / 96 éclats solaires   ·   62:05   ·   2 morts'
        for language in CODES:
            with self.subTest(language=language):
                result=translate(source,language)
                for number in ('3 / 96','62:05','2'):self.assertIn(number,result)
                if language!='fr':
                    self.assertNotIn('éclats solaires',result);self.assertNotIn('morts',result)
