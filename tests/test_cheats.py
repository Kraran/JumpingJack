import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import copy
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.scorpion import LaserBolt
from jumpingjack.campaign import PLAYABLE_LEVELS,LAST_LEVEL


class CheatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        self.g.new_game();self.g.state='play';self.g.invuln=0

    def type_code(self,code):
        for c in code:self.g.menu_key(pg.key.key_code(c.lower()),c)

    def test_boss_codes_enter_the_arena_with_normal_health_and_no_invincibility(self):
        from jumpingjack.sobek import Sobek,START
        from jumpingjack.ares import Ares
        from jumpingjack.lohengrin import Lohengrin
        from jumpingjack.m16 import M16
        from jumpingjack.pyroclaste import Pyroclaste
        from jumpingjack.zeus import Zeus
        from jumpingjack.hades import Hades
        from jumpingjack.cheat_codes import invincible
        g=self.g
        for code,level,kind in (('bos1',4,Sobek),('BoS2',8,Ares),('bos3',12,Lohengrin),('BOS4',16,M16),('BOS5',20,Pyroclaste),('bos6',8,Zeus),('bos7',8,Hades)):
            g.enter_menu('title');self.type_code(code)
            self.assertEqual((g.state,g.level_id,g.cheats),('play',level,[code.upper()]))
            self.assertIs(type(g.sobek),kind)
            self.assertEqual((g.hero.x,g.hero.y),START)
            self.assertEqual(g.sobek.hp,kind.max_hp);self.assertEqual(g.sobek.state,'intro')
            self.assertEqual(g.energy.value,60);self.assertFalse(invincible(g.cheats))
            with patch.object(g,'text') as text:g.hud()
            self.assertIn('CHEAT : '+code.upper(),[call.args[0] for call in text.call_args_list])

    def test_all_boss_codes_have_an_implemented_encounter(self):
        from jumpingjack.cheat_codes import BOSSES
        self.assertEqual(BOSSES,{**{f'BOS{i}':4*i for i in range(1,6)},'BOS6':8,'BOS7':8})
        for _code,level in BOSSES.items():self.assertIsNotNone(self.g.encounter_class(level))

    def test_boss_code_supports_keypad_and_is_limited_to_the_title(self):
        g=self.g;g.enter_menu('title')
        for key,text in ((pg.K_b,'b'),(pg.K_o,'o'),(pg.K_s,'s'),(pg.K_KP2,'')):g.menu_key(key,text)
        self.assertEqual((g.state,g.level_id,g.cheats),('play',8,['BOS2']))
        self.assertIsNotNone(g.sobek)
        for page in ('pause','settings'):
            g.new_game();g.enter_menu(page);self.type_code('BOS1')
            self.assertEqual((g.state,g.cheats),(page,[]));self.assertIsNone(g.sobek)
        for code in ('BOS0','BOS8','SP00','SP11'):
            g.new_game();g.enter_menu('title');self.type_code(code)
            self.assertEqual((g.state,g.cheats),('title',[]));self.assertIsNone(g.sobek)

    def test_boss_code_and_damage_survive_save_death_and_hotseat(self):
        from support import finish_respawn
        g=self.g;g.enter_menu('title');self.type_code('BOS2');g.sobek.hp=7
        data=copy.deepcopy(capture(g));validate(data)
        g.new_game();restore(g,data)
        self.assertEqual((g.level_id,g.cheats,g.sobek.hp),(8,['BOS2'],7))
        g.kill_hero();finish_respawn(g)
        self.assertEqual((g.cheats,g.sobek.hp),(['BOS2'],7))
        g.new_game(2);restore(g,data,restore_session=False)
        g.hotseat.next_turn(g)
        self.assertEqual(g.cheats,[]);self.assertIsNone(g.sobek)
        session=capture(g);validate(session);restore(g,session)
        g.hotseat.next_turn(g)
        self.assertEqual((g.level_id,g.cheats,g.sobek.hp),(8,['BOS2'],7))
        g.new_game();self.assertEqual(g.cheats,[]);self.assertIsNone(g.sobek)

    def test_secret_codes_enter_invincible_and_keep_the_flag_after_return(self):
        from jumpingjack.cheat_codes import invincible
        g=self.g
        for code,level,active in (('sp01',3,'in_secret_cave'),('Sp02',8,'in_secret_olympus')):
            g.new_game();g.enter_menu('title');self.type_code(code)
            self.assertEqual((g.state,g.level_id,g.cheats),('play',level,[code.upper()]))
            self.assertTrue(getattr(g,active));self.assertTrue(invincible(g.cheats))
            self.assertIsNone(g.sobek)
            g.invuln=0
            with patch.object(g,'enemy_positions',return_value=[(g.hero.x,g.hero.y-g.hero.body_height/2)]),\
                 patch('jumpingjack.scorpion.Scorpion.hits',return_value=True),\
                 patch('jumpingjack.hoplite.Hoplite.hits',return_value=True),\
                 patch('jumpingjack.gyrosphere.Gyrosphere.hits',return_value=True):
                g.update(STEP,0,False,False)
            self.assertEqual(g.deaths,0)
            data=capture(g);validate(data);g.new_game();restore(g,data)
            self.assertTrue(getattr(g,active));self.assertTrue(invincible(g.cheats))
            g.leave_secret_excursion()
            self.assertEqual((g.state,g.level_id,g.cheats),('play',level,[code.upper()]))
            self.assertTrue(invincible(g.cheats))

    def test_hades_codes_select_the_stage_and_preserve_invincibility(self):
        from jumpingjack.cheat_codes import invincible
        g=self.g
        for stage,code in enumerate(('SP03','SP04','SP05','SP06'),1):
            g.enter_menu('title');self.type_code(code.lower())
            self.assertTrue(g.in_hades);self.assertIsNone(g.sobek)
            self.assertEqual((g.state,g.secret_config.stage,g.cheats),('play',stage,[code]))
            if stage>1:self.assertEqual((g.hero.x,g.hero.y),g.secret_config.START)
            g.invuln=0
            with patch('jumpingjack.hoplite.Hoplite.hits',return_value=True):
                g.update(STEP,0,False,False)
            self.assertEqual(g.deaths,0)
            data=capture(g);g.new_game();restore(g,data)
            self.assertEqual(g.secret_config.stage,stage)
            self.assertTrue(invincible(g.cheats))

    def test_bos7_returns_to_level08_with_one_life(self):
        g=self.g;g.enter_menu('title');self.type_code('BOS7')
        self.assertEqual(g.sobek.save_key,'hades')
        data=capture(g);g.new_game();restore(g,data);g.state='play'
        lives=g.lives;g.sobek.hp=0;g.sobek.state='done';g.update(STEP,0,False,False)
        self.assertEqual(g.state,'win');g.continue_or_restart()
        self.assertFalse(g.in_secret_excursion)
        self.assertEqual((g.level_id,g.lives,g.cheats),(8,lives+1,['BOS7']))
        validate(capture(g))

    def test_bos6_round_trip_preserves_zeus_and_returns_to_olympus_with_one_life(self):
        g=self.g;g.enter_menu('title');self.type_code('BOS6')
        self.assertTrue(g.in_secret_zeus);self.assertTrue(g.in_secret_olympus)
        g.sobek.hp=4;data=capture(g);validate(data)
        g.new_game();restore(g,data)
        self.assertEqual((g.cheats,g.sobek.hp),(['BOS6'],4))
        lives=g.lives;g.sobek.hp=0;g.sobek.state='done';g.update(STEP,0,False,False)
        self.assertTrue(g.in_secret_olympus);self.assertFalse(g.in_secret_zeus)
        self.assertEqual((g.lives,g.cheats),(lives+1,['BOS6']))
        validate(capture(g))

    def test_title_codes_start_flagged_runs_and_normal_new_game_clears_them(self):
        g=self.g
        for code,level in (('invi',1),('LV10',10),*((f'in{i:02}',i) for i in PLAYABLE_LEVELS)):
            g.enter_menu('title');self.type_code(code)
            self.assertEqual((g.state,g.level_id),('play',level))
            self.assertEqual(g.cheats,[code.upper()])
            with patch.object(g,'text') as text:g.hud()
            self.assertIn('CHEAT : '+code.upper(),[call.args[0] for call in text.call_args_list])
        g.new_game();self.assertEqual(g.cheats,[])
        g.enter_menu('settings');self.type_code('INVI')
        self.assertEqual(g.cheats,[]);self.assertEqual(g.state,'settings')

    def test_contact_from_every_enemy_family_is_ignored_only_with_invi(self):
        g=self.g
        for code,level in ((code,level) for code in ('INVI','IN14') for level in (1,3,6,10,12,13,16)):
            g.new_game();g.start_level(level);g.state='play';g.invuln=0;g.cheats=[code]
            with patch.object(g,'enemy_positions',return_value=[(g.hero.x,g.hero.y-g.hero.body_height/2)]),\
                 patch('jumpingjack.crocodile.Crocodile.hits',return_value=True),\
                 patch('jumpingjack.vulture.Vulture.hits',return_value=True),\
                 patch('jumpingjack.scorpion.Scorpion.hits',return_value=True),\
                 patch('jumpingjack.gyrosphere.Gyrosphere.hits',return_value=True),\
                 patch('jumpingjack.hoplite.Hoplite.hits',return_value=True):
                g.update(STEP,0,False,False)
            self.assertEqual((g.lives,g.deaths),(3,0),level)
        g.new_game();g.state='play';g.cheats=['LV02']
        with patch.object(g,'enemy_positions',return_value=[(g.hero.x,g.hero.y-27)]):
            g.update(STEP,0,False,False)
        self.assertEqual(g.deaths,1)

    def test_real_projectile_cannot_kill_invi_but_still_kills_normal_hero(self):
        g=self.g
        for code in ('INVI','IN14',None):
            g.new_game();g.start_level(3);g.state='play';g.invuln=0
            g.cheats=[code] if code else []
            g.laser_bolts=[LaserBolt(g.hero.x-25,g.hero.y-27,1200.,0.)]
            for _ in range(4):g.update(STEP,0,False,False)
            self.assertEqual(g.deaths,0 if code else 1)

    def test_invi_does_not_protect_from_falling(self):
        g=self.g
        for code in ('INVI','IN14','SP01','SP02','SP03','SP04','SP05','SP06'):
            g.new_game();g.state='play';g.cheats=[code];g.hero=Hero(2000,800)
            g.update(STEP,0,False,False)
            self.assertEqual(g.deaths,1);self.assertTrue(g.hero_death.active)

    def test_combined_code_from_keypad_and_only_on_title(self):
        g=self.g;g.enter_menu('title')
        for key,text in ((pg.K_i,'i'),(pg.K_n,'n'),(pg.K_KP1,''),(pg.K_KP4,'')):g.menu_key(key,text)
        self.assertEqual((g.state,g.level_id,g.cheats),('play',14,['IN14']))
        for page in ('pause','settings'):
            g.new_game();g.enter_menu(page);self.type_code('IN14')
            self.assertEqual((g.state,g.cheats),(page,[]))

    def test_unplayable_combined_codes_cannot_start_or_load(self):
        g=self.g
        for code in ('IN00',f'IN{LAST_LEVEL+1:02}'):
            g.new_game();g.enter_menu('title');self.type_code(code)
            self.assertEqual((g.state,g.level_id,g.cheats),('title',1,[]))
            data=capture(g);data['cheats']=[code]
            with self.assertRaises(ValueError):validate(data)

    def test_combined_effect_survives_save_hotseat_and_next_level(self):
        g=self.g;g.new_game(2);g.start_level(14);g.state='play';g.cheats=['IN14']
        g.hotseat.next_turn(g);g.start_level(8);g.state='play'
        session=capture(g);restore(g,session)
        self.assertEqual((g.level_id,g.cheats),(8,[]))
        g.hotseat.next_turn(g)
        self.assertEqual((g.level_id,g.cheats),(14,['IN14']))
        g.state='win';g.continue_or_restart()
        self.assertEqual((g.level_id,g.cheats),(15,['IN14']))
        g.invuln=0
        with patch('jumpingjack.hoplite.Hoplite.hits',return_value=True):g.update(STEP,0,False,False)
        self.assertEqual(g.deaths,0)
        g.new_game();self.assertEqual(g.cheats,[])

    def test_save_migration_and_two_independent_players(self):
        g=self.g;g.cheats=['INVI'];data=capture(g)
        g.new_game();restore(g,data);self.assertEqual(g.cheats,['INVI'])
        old=copy.deepcopy(data);del old['cheats'];restore(g,old);self.assertEqual(g.cheats,[])
        for invalid in (True,['OTHER'],['INVI','INVI'],[{}]):
            bad=copy.deepcopy(data);bad['cheats']=invalid
            with self.assertRaises(ValueError):validate(bad)
        g.new_game(2);g.state='play';g.cheats=['INVI']
        g.hotseat.next_turn(g);self.assertEqual(g.cheats,[])
        session=capture(g);restore(g,session)
        g.hotseat.next_turn(g);self.assertEqual(g.cheats,['INVI'])

    def test_any_code_excludes_game_over_and_final_win_from_high_scores(self):
        from jumpingjack.cheat_codes import SEWER_STAGES
        g=self.g
        for code in ('INVI','LV02','IN14','BOS1','BOS2','BOS6','BOS7','SP01','SP02','SP03','SP04','SP05','SP06',*SEWER_STAGES):
            for state in ('game_over','win'):
                g.new_game();g.start_level(LAST_LEVEL);g.cheats=[code];g.score=999999;g.state=state
                with patch.object(g.high_scores,'qualifies') as qualifies,patch.object(g.high_scores,'submit') as submit:
                    g.continue_or_restart();qualifies.assert_not_called();submit.assert_not_called()
                self.assertNotEqual(g.state,'initials')
            g.cheats=[code];g.pending_high_score=dict(score=100,level=1,outcome='game_over',run_id=g.run_id)
            with patch.object(g.high_scores,'submit') as submit:g.submit_high_score();submit.assert_not_called()
