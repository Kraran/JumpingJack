import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from jumpingjack import secret_olympus_level as olympus,hades_levels,sewer_levels
from jumpingjack.main import Game,Hero,Platform,STEP
from jumpingjack.royal_barrel import create_obstacles,ANCHOR,CELL
from jumpingjack.savegame import capture,restore
from jumpingjack.vase import BREAK_FRAMES


class SecretPropGeometry(unittest.TestCase):
    def test_support_collectibles_patrols_and_two_way_jumps(self):
        for config in (olympus,*hades_levels.LEVELS.values(),*sewer_levels.LEVELS.values()):
            platforms,gems=config.build(Platform)
            props=create_obstacles(13 if config.PROP_KIND=='tank' else 8,config)
            self.assertTrue(props)
            for prop in props:
                x,y=prop.center,prop.floor
                with self.subTest(kind=config.PROP_KIND,stage=getattr(config,'stage',0),x=x,y=y):
                    self.assertTrue(any(p.y==y and p.x+60<=x<=p.x+p.w-60 and not p.spiked for p in platforms))
                    self.assertFalse(any(prop.rect.inflate(40,20).collidepoint(a,b) for a,b in gems))
                    self.assertFalse(any(abs(x-a)<140 and abs(y-b)<85 for a,b in
                                         (config.START,*config.CHECKPOINTS,*config.MEDALLIONS)))
                    for patrol in config.CROCODILES+config.HOPLITES+config.SCORPIONS:
                        self.assertFalse(patrol[-2]==y and patrol[1]-65<x<patrol[2]+65)
                    hero=Hero(x,prop.y)
                    hero.grounded=True
                    hero.update(STEP,0,False,False,platforms+props)
                    self.assertTrue(hero.grounded and hero.y==prop.y)
                    for direction in (-1,1):
                        hero=Hero(x-direction*43,y)
                        hero.grounded=True
                        for tick in range(180):
                            axis=direction if (hero.x-x)*direction<23 else 0
                            hero.update(STEP,axis,False,tick==0,platforms+props,allow_glide=False)
                            if hero.grounded and (hero.x-x)*direction>=34:break
                        else:self.fail(f'Cannot cross in direction {direction}')


class SecretPropGame(unittest.TestCase):
    def test_break_sound_score_save_and_respawn(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            game=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
            try:
                for kind,stages in [('amphora',(0,)),('reliquary',range(1,5)),('tank',range(1,5))]:
                    for stage in stages:
                        with self.subTest(kind=kind,stage=stage):
                            game.new_game()
                            game.start_level(13 if kind=='tank' else 8)
                            game.state='play'
                            if kind=='tank':game.start_sewer(stage)
                            else:
                                game.enter_secret_olympus()
                                if stage:game.enter_hades(stage=stage)
                            self.assertEqual(game.secret_prop_kind,kind)
                            self.assertAlmostEqual(game.sounds[kind+'_break'].get_length(),.8,places=2)
                            bank=game.obstacle_sprites
                            self.assertEqual(bank.intact.get_size(),(57,96))
                            for i in range(BREAK_FRAMES):
                                bounds=bank.atlas.subsurface((i%8*CELL[0],i//8*CELL[1],*CELL)).get_bounding_rect(10)
                                self.assertTrue(0<bounds.left<bounds.right<CELL[0])
                                self.assertTrue(0<bounds.top<bounds.bottom<=ANCHOR[1])
                            self.assertEqual(capture(game)['vases'],[])
                            prop=game.vases[0]
                            game.hero=Hero(prop.center-70,prop.floor)
                            game.hero.grounded=True
                            game.solar.elapsed=.2
                            game.solar.powered=True
                            before=game.score
                            with patch.object(game,'sound') as sound:
                                game.solar_hits()
                                sound.assert_any_call(kind+'_break',prop.center)
                            self.assertEqual(game.score,before+10)
                            self.assertNotIn(prop,game.collision_platforms())
                            prop.update(.24)
                            game.solar.reset()
                            saved=json.loads(json.dumps(capture(game)))
                            self.assertEqual(len(saved['vases']),1)
                            restore(game,saved)
                            self.assertEqual(game.vases[0].age,.24)
                            game.respawn_hero()
                            self.assertTrue(game.vases[0].broken)
                            self.assertFalse(game.vases[1].broken)
            finally:game.close()
