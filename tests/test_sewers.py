import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'

from pathlib import Path
import tempfile
import unittest
import pygame as pg

from jumpingjack.cheat_codes import SEWER_STAGES,invincible
from jumpingjack.main import Game,Hero,Platform,STEP
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.sewer_levels import ENTRY_LEFT,ENTRY_RIGHT,LEVELS
from support import finish_respawn


class SewerGeometry(unittest.TestCase):
    def test_treasure_approach_without_gliding(self):
        platforms,_=LEVELS[3].build(Platform)
        step,treasure=platforms[-2:]
        for start,y,landing in ((6590,620,step),(6900,step.y,treasure)):
            hero=Hero(start,y)
            hero.grounded=True
            hero.vx=290
            for frame in range(125):
                hero.update(STEP,1,False,frame==0,platforms,allow_glide=False)
                if hero.grounded and hero.y==landing.y:
                    break
            self.assertTrue(hero.grounded)
            self.assertEqual(hero.y,landing.y)


class Sewers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        root=Path(cls.temp.name)
        cls.game=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')

    @classmethod
    def tearDownClass(cls):
        cls.game.close()
        cls.temp.cleanup()

    def setUp(self):
        g=self.game
        g.new_game()
        g.start_level(13)
        g.state='play'

    def drop_into_sewers(self):
        g=self.game
        g.hero=Hero((ENTRY_LEFT+ENTRY_RIGHT)/2,621)
        g.hero.vy=220
        g.update(STEP,0,False,False)
        self.assertEqual(g.sewer_stage,1)
        self.assertEqual(g.cam_y,0)
        self.assertEqual(g.hero.x,640)

    def test_quay_entrance_and_save_boundaries_to_start_of_level14(self):
        g=self.game
        g.energy.reset(45)
        self.drop_into_sewers()
        for _ in range(220):
            g.update(STEP,0,False,False)
        self.assertEqual(g.hero.y,LEVELS[1].START[1])
        self.assertTrue(g.hero.grounded)
        for stage,config in LEVELS.items():
            self.assertEqual(g.sewer_stage,stage)
            self.assertFalse(g.obelisks)
            if stage==3:
                self.assertEqual(len(g.hoplites),3)
                self.assertEqual(len(config.MEDALLIONS),3)
                lives=g.lives
                for x,y in config.MEDALLIONS:
                    g.hero=Hero(x,y+30)
                    g.collect_secret_medallions()
                self.assertEqual(g.lives,lives+1)
            if stage==1:
                g.hero=Hero(1120,config.BASE_Y)
                g.hero.grounded=True
                g.update(STEP,0,False,False)
                self.assertEqual(g.state,'play')
                for _ in range(160):
                    g.update(STEP,1,False,False)
                    if g.state=='win':break
                finish=None
            elif stage==4:
                x,y,width=config.LEDGES[-1]
                finish=(x+width/2,y)
            else:
                finish=(config.LENGTH+50,620)
            if finish is not None:
                g.hero=Hero(*finish)
                g.hero.grounded=True
                g.invuln=99
                g.update(STEP,0,False,False)
            self.assertEqual(g.state,'win')
            self.assertTrue(g.can_save())
            restore(g,validate(capture(g)))
            g.state='win'
            g.continue_or_restart()
        self.assertEqual((g.level_id,g.sewer_stage,g.hero.x),(14,0,160))
        self.assertEqual(g.lives,lives+1)
        self.assertEqual(g.energy.value,45)

    def test_crocodile_death_roundtrips_and_respawns_in_shaft(self):
        g=self.game
        self.drop_into_sewers()
        start=g.sewer_config.START
        g.gyrospheres[0].destroy()
        crocodile=g.crocodiles[-1]
        g.hero=Hero(crocodile.x,crocodile.y)
        g.kill_hero(crocodile=crocodile)
        restore(g,validate(capture(g)))
        g.state='play'
        finish_respawn(g)
        self.assertEqual((g.hero.x,g.hero.y),start)
        self.assertFalse(g.gyrospheres[0].alive)
        self.assertEqual(g.sewer_stage,1)

    def test_all_sewer_codes_start_their_stages_with_invincibility(self):
        g=self.game
        for code,stage in SEWER_STAGES.items():
            g.enter_menu('title')
            for char in code:
                g.menu_key(pg.key.key_code(char.lower()),char)
            self.assertEqual((g.state,g.level_id,g.sewer_stage,g.cheats),('play',13,stage,[code]))
            self.assertTrue(invincible(g.cheats))
            self.assertTrue(any(p.spiked for p in g.platforms))
            if g.sewer_config.vertical:
                self.assertEqual([enemy.y for enemy in g.crocodiles],[g.sewer_config.BASE_Y])
                self.assertEqual(len(g.scorpions),2)
            else:
                self.assertEqual(sum(enemy.y<620 for enemy in g.crocodiles),3)
                self.assertEqual(len(g.crocodiles),8 if stage==2 else 11)
                self.assertEqual(len(g.gems),25 if stage==2 else 30)
            validate(capture(g))
