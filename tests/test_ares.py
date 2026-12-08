import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
import unittest
from unittest.mock import patch,Mock
from jumpingjack.ares import Ares,create_minion,sword_fire_frame
from jumpingjack.sobek import Sobek,platforms
from jumpingjack.sobek_shield import frame_key
from jumpingjack.main import Game,Hero,Platform,STEP,EXIT_MARGIN
from jumpingjack.solar import SolarRay
from jumpingjack.scorpion import LaserBolt
from jumpingjack.savegame import capture,restore,validate
from support import finish_respawn


class AresRules(unittest.TestCase):
    def test_fireballs_spawn_at_the_rendered_sword_tip_in_both_guards(self):
        from jumpingjack.gpu_render import SCALE
        from jumpingjack.sobek import BOSS_FOOT
        for guard in ('low','high'):
            for cycle in (1,3):
                boss=Ares();boss.state='volley';boss.guard=boss.guard_next=guard
                boss.update(STEP,Hero(330,525),cycle)
                self.assertEqual(len(boss.bolts),1)
                data=boss.geometry();frame=data['frames'][frame_key(boss)];tip=frame['sword_tip']
                expected=((round(boss.x*SCALE)-frame['anchor']+tip[0])/SCALE,
                          (round(BOSS_FOOT*SCALE)-data['foot']+tip[1])/SCALE)
                bolt=boss.bolts[0]
                self.assertEqual((bolt.x,bolt.y),expected)
                self.assertEqual((bolt.px,bolt.py),expected)
                self.assertAlmostEqual((boss.target[0]-bolt.x)*bolt.vy-(boss.target[1]-bolt.y)*bolt.vx,0,places=7)
                resumed=Ares.from_document(json.loads(json.dumps(boss.document())))
                self.assertEqual(resumed.projectile_origin(),expected)

    def test_sword_ignites_progressively_then_flickers_and_resumes_from_saved_clocks(self):
        boss=Ares();boss.state='aim'
        self.assertIsNone(sword_fire_frame(boss))
        frames=[]
        for time in (0.,.1,.2,.29):
            boss.timer=time;self.assertIsNone(sword_fire_frame(boss))
        for time in (.3,.35,.4,.45,.5,.55,.59):
            boss.timer=time;frames.append(sword_fire_frame(boss))
        self.assertEqual(frames,sorted(frames));self.assertEqual((frames[0],frames[-1]),(0,7))
        boss.timer=.6
        for tick in range(8):
            boss.clock=tick/20;self.assertEqual(sword_fire_frame(boss),8+tick)
        resumed=Ares.from_document(json.loads(json.dumps(boss.document())))
        self.assertEqual(sword_fire_frame(resumed),sword_fire_frame(boss))
        boss.guard_next='high';boss.guard_warning=.15
        self.assertIsNone(sword_fire_frame(boss))
        for state in ('idle','summon','recover','defeat','done'):
            boss.state=state;self.assertIsNone(sword_fire_frame(boss))

    def test_captions_cover_the_existing_interface_languages(self):
        from jumpingjack.localization import CODES,translate
        from jumpingjack.ares_catalog import TEXTS,ROWS
        self.assertEqual(set(ROWS),set(CODES)-{'fr'})
        for language in ROWS:
            for text in TEXTS:self.assertNotEqual(translate(text,language),text)

    def test_painted_guards_cover_both_postures_and_each_ray_costs_one_hp(self):
        for state in ('idle','aim','summon'):
            for guard in ('low','high'):
                for y,lane in ((525,'low'),(385,'high'),(650,None),(245,None)):
                    for down in (0,1):
                        with self.subTest(state=state,guard=guard,y=y,down=down):
                            boss=Ares();boss.state=state;boss.guard=guard
                            hero=Hero(260 if y==385 else 210 if y==245 else 330,y)
                            hero.grounded=True;hero.crouch=down
                            ray=SolarRay();ray.update(.16,hero,True)
                            for _ in range(5):boss.ray(ray,hero,platforms(Platform))
                            self.assertEqual(boss.hp,11 if lane is not None and lane!=guard else 12)

    def test_movement_uses_exact_resting_frames_and_matching_masks(self):
        boss=Ares();meta=boss.geometry()
        self.assertEqual(meta['frames']['move-0'],meta['frames']['action-0'])
        self.assertEqual(meta['frames']['move-7'],meta['frames']['action-3'])
        for warning in (.29,.25,.2,.15,.1,.05,.01):
            boss.guard_next='high';boss.guard_warning=warning
            self.assertIs(boss.shield.frame,meta['frames'][frame_key(boss)])
            self.assertIs(boss.body.frame,boss.shield.frame)

    def test_hoplite_patrols_the_whole_floor_and_roundtrips_with_its_tuning(self):
        enemy=create_minion(1120);hero=Hero(300,650);seen=[]
        for _ in range(4000):
            enemy.update(.05,hero,can_attack=False);seen.append(enemy.x)
        self.assertLess(min(seen),100);self.assertGreater(max(seen),1200)
        boss=Ares();boss.minion=enemy;boss.spawn_x=1120
        resumed=Ares.from_document(json.loads(json.dumps(boss.document())))
        self.assertEqual(resumed.document(),boss.document())
        self.assertEqual(resumed.minion.difficulty,enemy.difficulty)
        self.assertEqual(resumed.minion.difficulty.hoplite_alert,.35)


class AresIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        g=self.g;g.hotseat=None;g.new_game();g.start_level(8);g.state='play';g.sound_on=False
        g.enter_sobek();g.sobek.state='idle'

    def test_both_painted_soles_meet_the_marble_in_every_standing_pose(self):
        from jumpingjack.gpu_render import SCALE
        from jumpingjack.sobek import BOSS_FOOT,DAIS
        art=self.g.ares_art;meta=art.shield_meta
        for key,frame in meta['frames'].items():
            if key.startswith('defeat-'):continue
            bank=art.guard_bank if key.startswith('guard-') else art.shield_bank
            cell=bank.subsurface(frame['area'])
            origin_x=round(self.g.sobek.x*SCALE)-frame['anchor']
            origin_y=round(BOSS_FOOT*SCALE)-meta['foot']
            for left in (80,320):
                with self.subTest(pose=key,foot=left):
                    bounds=cell.subsurface((left,400,105,100)).get_bounding_rect(min_alpha=160)
                    self.assertGreater(bounds.w,0)
                    x=origin_x+left+bounds.centerx-round(DAIS[0]*SCALE)
                    top=next(y for y in range(art.dais.get_height()) if art.dais.get_at((x,y)).a>=160)
                    surface=round(DAIS[1]*SCALE)+top
                    sole=origin_y+400+bounds.bottom
                    self.assertGreaterEqual(sole,surface)
                    self.assertLessEqual(sole,surface+4)

    def test_level_eight_results_then_arena_keep_route_inventory_and_one_bonus(self):
        g=self.g;g.start_level(8);g.state='play';g.taken={0,1};original=g.platforms
        g.hero=Hero(g.world_length+EXIT_MARGIN+2,380);g.invuln=100;score=g.score
        g.update(STEP,0,False,False)
        self.assertIsNone(g.sobek);self.assertEqual(g.state,'win')
        self.assertEqual(g.score,score+8300);g.continue_or_restart()
        self.assertIsInstance(g.sobek,Ares);self.assertEqual(g.state,'play')
        self.assertEqual(g.score,score+8300);self.assertEqual(g.taken,{0,1});self.assertIs(g.platforms,original)

    def test_current_nonboss_save_stays_nonboss_and_arena_save_restores_exactly(self):
        g=self.g;g.start_level(8);data=capture(g);self.assertNotIn('ares',data)
        restore(g,data);self.assertIsNone(g.sobek)
        g.enter_sobek();g.sobek.hp=7;g.sobek.shard_wait=0
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data)
        self.assertIsInstance(g.sobek,Ares);self.assertIn('ares',data);self.assertNotIn('sobek',data)
        self.assertEqual(capture(g),data)
        wrong=dict(data,level=4)
        with self.assertRaises(ValueError):validate(wrong)

    def test_death_resume_keeps_damage_but_restart_starts_a_fresh_boss(self):
        g=self.g;g.sobek.hp=5;g.sobek.phase=2;g.kill_hero()
        data=json.loads(json.dumps(capture(g)));restore(g,data);finish_respawn(g)
        self.assertEqual((g.sobek.hp,g.sobek.phase,g.energy.value),(5,2,60))
        g.restart_level();self.assertIsNone(g.sobek)
        g.enter_sobek();self.assertEqual(g.sobek.hp,12)

    def test_hoplite_sword_death_and_mid_animation_save_use_the_arena_minion(self):
        g=self.g;g.invuln=0;g.sobek.minion=create_minion(500);g.hero=Hero(510,650)
        g.hero.grounded=True;g.update(STEP,0,False,False)
        self.assertEqual(g.hero_death.kind,'sword');self.assertTrue(g.hero_death.active)
        for _ in range(30):g.update(STEP,0,False,False)
        data=json.loads(json.dumps(capture(g)));restore(g,data);g.draw(1,present=False)
        self.assertIs(g.encounter_hoplite(),g.sobek.minion)
        finish_respawn(g);self.assertIsInstance(g.sobek,Ares);self.assertIsNone(g.sobek.minion)

    def test_fireballs_burn_play_one_sound_and_animate_the_impact(self):
        g=self.g;g.invuln=0;g.hero=Hero(600,650);g.hero.grounded=True
        g.sobek.bolts=[LaserBolt(590.,620.,340.,0.)]
        with patch.object(g,'sound') as sound:
            g.update(STEP,0,False,False)
            self.assertEqual(g.hero_death.kind,'fire');self.assertEqual(len(g.sobek.impacts),1)
            for _ in range(15):g.update(STEP,0,False,False)
            self.assertEqual(sum(call.args==('fire_death',) for call in sound.call_args_list),1)
        g.draw(1,present=False)

    def test_defeated_god_stays_on_the_last_fading_pose_after_victory(self):
        boss=self.g.sobek;boss.hp=0;boss.state='done';boss.timer=0
        canvas=Mock();self.g.ares_art.draw(canvas,boss,1)
        expected=self.g.ares_art.shield_meta['frames']['defeat-5']['area']
        self.assertEqual(canvas.native.blit.call_args.args[2],expected)

    def test_destroyed_hoplite_plays_its_sound_at_its_position_without_score(self):
        g=self.g;g.hero=Hero(330,650);g.hero.grounded=True;g.sobek.minion=create_minion(500)
        g.solar.update(.16,g.hero,True,g.energy);g.sobek.ray(g.solar,g.hero,g.collision_platforms())
        self.assertFalse(g.sobek.minion.alive);score=g.score
        with patch.object(g,'sound') as sound:
            g.update(STEP,0,False,False)
            self.assertIn(unittest.mock.call('hoplite_destruction',500.),sound.call_args_list)
        self.assertEqual(g.score,score)

    def test_hotseat_can_keep_ares_and_sobek_in_independent_runs(self):
        g=self.g;g.start_players(2);g.finish_world_journey();g.start_level(8);g.enter_sobek();g.sobek.hp=7
        g.hotseat.next_turn(g);g.start_level(4);g.enter_sobek();g.sobek.hp=4
        g.hotseat.next_turn(g);self.assertIsInstance(g.sobek,Ares);self.assertEqual(g.sobek.hp,7)
        validate(capture(g));g.hotseat.next_turn(g)
        self.assertIs(type(g.sobek),Sobek);self.assertEqual(g.sobek.hp,4)

    def test_defeat_rewards_once_and_travels_to_bavaria(self):
        g=self.g;g.sobek.hp=0;g.sobek.state='done';g.sobek.timer=3
        g.update(STEP,0,False,False);self.assertEqual(g.state,'win');score=g.score
        g.state='play';g.update(STEP,0,False,False);self.assertEqual(g.score,score)
        g.continue_or_restart();self.assertEqual(g.state,'travel');g.finish_world_journey()
        self.assertEqual(g.level_id,9);self.assertIsNone(g.sobek)
