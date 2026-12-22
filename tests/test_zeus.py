"""Secret access, physical guard, electrical combat and one-time life reward."""
import os
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from jumpingjack.main import Game,Hero,Platform,STEP
from jumpingjack.zeus import Zeus,LightningBolt
from jumpingjack.sobek import platforms
from jumpingjack.solar import SolarRay
from jumpingjack.savegame import capture,restore,validate


def document(game):return json.loads(json.dumps(capture(game)))


class ZeusRules(unittest.TestCase):
    def test_head_follows_height_gently_and_returns_to_neutral_behind(self):
        from jumpingjack.ares_animation import head_target,head_index
        boss=Zeus();boss.state='idle'
        targets=[head_target(boss,Hero(180,y)) for y in (245,385,525,650)]
        self.assertEqual((targets[0],targets[-1]),(0,8))
        self.assertTrue(all(a<b for a,b in zip(targets,targets[1:])))
        for _ in range(120):
            previous=boss._head_pitch;boss.update_head(STEP,Hero(180,650))
            self.assertLessEqual(abs(boss._head_pitch-previous),18*STEP+1e-8)
        self.assertGreater(boss._head_pitch,7.8)
        self.assertEqual(head_target(boss,Hero(1100,650)),0)
        for _ in range(120):boss.update_head(STEP,Hero(1100,650))
        self.assertEqual(head_index(boss),0)
        boss.state='defeat';self.assertEqual(head_target(boss,Hero(180,650)),0)

    def test_head_keeps_save_format_guard_and_lower_body_unchanged(self):
        from jumpingjack.zeus import geometry
        from jumpingjack.zeus_animation import head_data,posed_geometry
        boss=Zeus();saved=boss.document();boss._head_pitch=boss._head_previous=8
        self.assertEqual(boss.document(),saved)
        self.assertEqual(Zeus.from_document(saved)._head_pitch,0.)
        x,y,w,h=head_data()['roi']
        self.assertLess(y+h,300)
        for step in range(37):
            key=f'guard-{step}';original=geometry()['frames'][key]
            for index in (1,12,24):
                frame=posed_geometry(key,index)['frames'][key]
                self.assertEqual(frame['rows'],original['rows'])
                self.assertEqual(frame['body_rows'][:y],original['body_rows'][:y])
                self.assertEqual(frame['body_rows'][y+h:],original['body_rows'][y+h:])
                self.assertEqual(frame['bolt_tip'],original['bolt_tip'])

    def test_neutral_head_tiles_match_every_original_guard(self):
        import pygame as pg
        from jumpingjack.zeus import geometry
        from jumpingjack.zeus_animation import head_data
        root=Path(__file__).resolve().parents[1]/'assets/zeus'
        bank=pg.image.load(str(root/'atlas.png'));heads=pg.image.load(str(root/'head-atlas.png'))
        data=head_data();x,y,w,h=data['roi'];cols=data['columns']
        for step in range(37):
            key=f'guard-{step}';sx,sy,_,_=geometry()['frames'][key]['area'];tile=data['frames'][key][0]
            self.assertEqual(pg.image.tobytes(bank.subsurface((sx+x,sy+y,w,h)),'RGBA'),
                             pg.image.tobytes(heads.subsurface((tile%cols*w,tile//cols*h,w,h)),'RGBA'))

    def test_guard_motion_keeps_visible_chest_and_belt_fixed(self):
        import pygame as pg
        from jumpingjack.zeus import geometry
        atlas=pg.image.load(str(Path(__file__).resolve().parents[1]/'assets/zeus/atlas.png'))
        frames=geometry()['frames']
        base=atlas.subsurface(frames['guard-0']['area'])
        for step in range(1,37):
            frame=frames[f'guard-{step}']
            pose=atlas.subsurface(frame['area'])
            # The low guard exposes the whole torso down to the belt.
            # Skip only the moving disk and its antialiased edge.
            x,y,w,h=frame['bounds']
            for row in range(155,254):
                for col in range(234,307):
                    if (col+.5-x-w/2)**2+(row+.5-y-h/2)**2 <= (w/2+1)**2:
                        continue
                    point=(col,row)
                    self.assertEqual(pose.get_at(point),base.get_at(point),(step,point))

    def test_shield_has_a_continuous_gold_left_rim(self):
        import pygame as pg
        from jumpingjack.zeus import geometry
        atlas=pg.image.load(str(Path(__file__).resolve().parents[1]/'assets/zeus/atlas.png'))
        for step in range(37):
            frame=geometry()['frames'][f'guard-{step}']
            sx,sy=frame['area'][:2]
            x,y,w,h=frame['bounds']
            self.assertEqual(w,h)
            # Nothing should float in front of the disk during the arm morph.
            for row in range(y,min(y+h,300)):
                stop=min(166,frame['rows'][row][0]-2)
                strip=atlas.subsurface((sx,sy+row,stop,1))
                self.assertFalse(strip.get_bounding_rect(min_alpha=6).width,(step,row))
            for row in range(y,y+h):
                left,right=frame['rows'][row]
                self.assertEqual(left-x,x+w-right,(step,row))
                red,green,blue,alpha=atlas.get_at((sx+left+1,sy+row))
                self.assertGreaterEqual(alpha,128)
                self.assertTrue(red>green>blue,(step,row))

    def test_beard_follows_head_only_above_the_shield(self):
        import pygame as pg
        from jumpingjack.zeus import geometry
        from jumpingjack.zeus_animation import head_data
        root=Path(__file__).resolve().parents[1]/'assets/zeus'
        heads=pg.image.load(str(root/'head-atlas.png'))
        data=head_data();x,y,w,h=data['roi'];cols=data['columns']
        def beard(key,pitch,bottom):
            tile=data['frames'][key][pitch]
            rect=(tile%cols*w+232-x,tile//cols*h+107-y,40,bottom-107)
            return pg.image.tobytes(heads.subsurface(rect),'RGBA')
        for step in range(37):
            key=f'guard-{step}'
            # Leave space for the antialiased edge of the moving metal.
            bottom=min(151,geometry()['frames'][key]['bounds'][1]-3)
            for pitch in range(25):
                self.assertEqual(beard(key,pitch,bottom),beard('guard-0',pitch,bottom),(step,pitch))

    def test_existing_crouch_can_avoid_a_locked_upper_body_lightning_salvo(self):
        boss=Zeus();boss.state='aim';hero=Hero(330,525);hero.grounded=True
        solids=platforms(Platform);hit=False
        for tick in range(500):
            hero.update(STEP,0,False,False,solids,down=tick>=61)
            boss.update(STEP,hero,1)
            for bolt in boss.bolts:hit=bolt.update(STEP,hero,solids) or hit
        self.assertFalse(hit);self.assertEqual(hero.crouch,1)

    def test_all_supported_languages_have_the_new_captions(self):
        from jumpingjack.zeus_catalog import ROWS,TEXTS
        from jumpingjack.localization import CODES,translate
        self.assertEqual(set(ROWS),set(CODES)-{'fr'})
        for language in ROWS:
            for text in TEXTS:self.assertTrue(translate(text,language))

    def test_exact_fifteen_hp_and_two_guard_lanes_in_both_postures(self):
        for guard in ('low','high'):
            for floor,lane in ((650,None),(525,'low'),(385,'high'),(245,None)):
                for down in (0,1):
                    with self.subTest(guard=guard,floor=floor,down=down):
                        boss=Zeus();boss.state='idle';boss.guard=boss.guard_next=guard
                        hero=Hero(260 if floor==385 else 210 if floor==245 else 330,floor)
                        hero.grounded=True;hero.crouch=down
                        ray=SolarRay();ray.update(.16,hero,True)
                        for _ in range(5):boss.ray(ray,hero,platforms(Platform))
                        self.assertEqual(boss.hp,14 if lane is not None and guard!=lane else 15)

    def test_bolts_start_on_foudre_and_roundtrip_without_changing_type(self):
        for guard in ('low','high'):
            boss=Zeus();boss.state='volley';boss.guard=boss.guard_next=guard
            boss.update(STEP,Hero(330,525),1)
            self.assertEqual(len(boss.bolts),1);bolt=boss.bolts[0]
            self.assertIsInstance(bolt,LightningBolt);self.assertEqual((bolt.px,bolt.py),boss.projectile_origin())
            saved=Zeus.from_document(json.loads(json.dumps(boss.document())))
            self.assertEqual(saved.document(),boss.document());self.assertIsInstance(saved.bolts[0],LightningBolt)

    def test_finite_initial_energy_never_blocks_renewable_shards(self):
        from jumpingjack.energy import SolarEnergy
        boss=Zeus();energy=SolarEnergy();energy.value=0
        for _round in range(3):
            for _i,x,y in list(boss.shard_spawns()):boss.collect(Hero(x,y+28),energy)
            self.assertGreaterEqual(energy.value,30);energy.value=0
            boss.update(2.,Hero(300,650),1)
            self.assertTrue(any(boss.shards[i]==0 for i,_x,_y in boss.shard_spawns()))


class ZeusGame(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='jj-zeus-tests-');root=Path(cls.temp.name)
        cls.g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
    @classmethod
    def tearDownClass(cls):cls.g.close();cls.temp.cleanup()
    def setUp(self):
        g=self.g;g.new_game();g.start_level(8);g.state='play';g.enter_secret_olympus()
    def enter(self):
        g=self.g;g.hero=Hero(11870,190);g.hero.grounded=True;g.invuln=2
        for tick in range(100):
            g.update(STEP,0,False,tick==0)
            if g.in_secret_zeus:break
        self.assertTrue(g.in_secret_zeus);self.assertEqual(g.sobek.save_key,'zeus')

    def test_only_final_small_platform_enters_by_real_no_energy_jump(self):
        g=self.g;g.energy.value=0;g.hero=Hero(2820,190);g.hero.grounded=True
        for tick in range(100):g.update(STEP,0,False,tick==0)
        self.assertFalse(g.in_secret_zeus)
        lives=g.lives;self.enter();self.assertEqual(g.lives,lives)
        self.assertFalse(g.hero.floating);self.assertEqual(g.sobek.hp,15)
        self.assertFalse(g.can_save());self.assertIsNone(g.waterfall_audio_source())
        validate(document(g))

    def test_victory_returns_parent_progress_and_gives_exactly_one_free_life(self):
        g=self.g;g.taken={0,42};g.hoplites[0].ignite();g.level_stats['shards']=2
        self.enter();parent=copy.deepcopy(g.secret_zeus['parent'])
        g.award_points(300);g.level_stats['kills']=2;g.elapsed=9;g.energy.value=17
        lives=g.lives;score=g.score;g.sobek.hp=0;g.sobek.state='done'
        g.update(STEP,0,False,False)
        self.assertFalse(g.in_secret_zeus);self.assertTrue(g.in_secret_olympus);self.assertIsNone(g.sobek)
        self.assertEqual(g.lives,lives+1);self.assertEqual(g.score,score);self.assertEqual(g.energy.value,17)
        self.assertEqual(g.taken,set(parent['taken']));self.assertFalse(g.hoplites[0].alive)
        self.assertEqual((g.hero.x,g.hero.y),(11870,190));self.assertFalse(g.level_bonus_awarded)
        self.assertEqual(g.level_stats['kills'],parent['level_stats']['kills']+3)
        self.assertEqual((g.state,g.secret_victory,g.menu.results_boss),('win','zeus',True))
        self.assertEqual(g.results_summary()['shards'],parent['level_stats']['shards'])
        self.assertEqual(g.results_summary()['kills'],parent['level_stats']['kills']+3)
        self.assertEqual(g.results_summary()['score'],parent['level_score']+300)
        self.assertAlmostEqual(g.secret_duration,9+STEP)
        g.draw(1,present=False)
        self.assertTrue(g.save_slot(0))
        g.results_action('activate')
        self.assertEqual((g.state,g.sobek,g.lives,g.score),('play',None,lives+1,score))
        self.assertTrue(g.load_slot(0))
        self.assertTrue(g.in_secret_olympus)
        self.assertEqual((g.lives,g.score),(lives+1,score))
        self.assertFalse(g.finish_secret_zeus());self.assertFalse(g.enter_secret_zeus())
        data=document(g);restore(g,data);self.assertEqual(document(g),data)
        self.assertFalse(g.enter_secret_zeus());validate(data)

    def test_death_keeps_zeus_hp_and_returns_to_arena(self):
        from support import finish_respawn
        g=self.g;self.enter();g.sobek.hp=9;g.sobek.state='idle';lives=g.lives
        g.kill_hero(lightning=(300,620));finish_respawn(g)
        self.assertEqual(g.lives,lives-1);self.assertEqual(g.sobek.hp,9)
        self.assertTrue(g.in_secret_zeus);self.assertEqual((g.hero.x,g.hero.y),(300,650))
        validate(document(g))

    def test_bolt_and_body_contact_use_electrocution(self):
        g=self.g;self.enter();g.sobek.state='idle';g.invuln=0
        with patch.object(g.sobek,'hits',return_value=True):g.update(STEP,0,False,False)
        self.assertTrue(g.hero_death.electrical)
        self.assertEqual(g.hero_death.kind,'lightning')
        g.update(STEP,0,False,False)
        sprites=g.beetle_death_sprites
        with patch.object(g.native_canvas,'blit',wraps=g.native_canvas.blit) as draw:
            g.draw(1,present=False)
        self.assertTrue(any(c.args[0] is sprites.golden_arcs for c in draw.call_args_list))
        self.assertTrue(any(c.args[0] is sprites.golden_poses[0] for c in draw.call_args_list))
        g.new_game();g.start_level(8);g.state='play';g.enter_secret_olympus();self.enter()
        g.sobek.state='idle';g.invuln=0
        g.sobek.bolts=[LightningBolt(g.hero.x+18,g.hero.y-30,-340,0)]
        g.update(STEP,0,False,False);self.assertEqual(g.hero_death.kind,'lightning')
        self.assertEqual((g.hero.vx,g.hero.vy),(0.,0.))
        saved=document(g);validate(saved);restore(g,saved)
        self.assertEqual(g.hero_death.kind,'lightning')

    def test_hotseat_and_rewind_preserve_nested_boss_state(self):
        g=self.g;g.new_game(2);g.start_level(8);g.state='play';g.enter_secret_olympus();self.enter()
        g.sobek.hp=8;data=document(g);restore(g,data);self.assertEqual(document(g),data)
        g.hotseat.next_turn(g);self.assertIsNone(g.secret_zeus)
        g.hotseat.next_turn(g);self.assertEqual(g.sobek.hp,8);self.assertTrue(g.in_secret_zeus)
        g.state='play';g.timeline.clear(g);g.timeline.record(g,.04);g.sobek.hp=7;g.timeline.record(g,.04)
        g.timeline.rewind(g,.04);self.assertEqual(g.sobek.hp,8)
        g.restart_level();self.assertEqual(g.sobek.hp,15);self.assertTrue(g.in_secret_zeus)

    def test_malformed_nested_parent_is_rejected(self):
        self.enter();data=document(self.g)
        bad=copy.deepcopy(data);bad['secret_zeus']['parent']['level']=3
        with self.assertRaises(ValueError):validate(bad)
        bad=copy.deepcopy(data);bad['secret_zeus']['active']=False
        with self.assertRaises(ValueError):validate(bad)
        bad=copy.deepcopy(data);bad['secret_olympus']=None
        with self.assertRaises(ValueError):validate(bad)

    def test_final_game_over_stays_final_inside_zeus(self):
        from support import finish_respawn
        g=self.g;self.enter();g.lives=1;g.sobek.hp=3;g.sobek.state='idle'
        g.kill_hero(lightning=(300,620));finish_respawn(g)
        self.assertEqual((g.state,g.lives),('game_over',0));self.assertTrue(g.in_secret_zeus)
        self.assertFalse(g.finish_secret_zeus())
        with self.assertRaises(ValueError):validate(document(g))


if __name__=='__main__':unittest.main()
