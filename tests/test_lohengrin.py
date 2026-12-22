import os
os.environ['SDL_VIDEODRIVER']='dummy';os.environ['SDL_AUDIODRIVER']='dummy'
import copy,json,math,unittest
from unittest.mock import Mock,patch
from jumpingjack.main import Game,Hero,Platform,STEP
from jumpingjack.lohengrin import Lohengrin,SUMMON_WARNING,SUMMON_INTERVAL,geometry
from jumpingjack.sobek import Sobek,platforms
from jumpingjack.solar import SolarRay
from jumpingjack.savegame import capture,restore,validate
from support import finish_respawn

class SwanKnightRules(unittest.TestCase):
    def test_guards_cover_standing_and_crouching_beams_and_allow_one_damage(self):
        for guard in ('low','high'):
            for state in ('idle','summon','recover'):
                for y,lane in ((525,'low'),(385,'high'),(650,None),(245,None)):
                    for down in (0,1):
                        with self.subTest(guard=guard,state=state,y=y,down=down):
                            boss=Lohengrin();boss.state=state;boss.guard=boss.guard_next=guard
                            hero=Hero(260 if y==385 else 210 if y==245 else 330,y);hero.grounded=True;hero.crouch=down
                            ray=SolarRay();ray.update(.16,hero,True)
                            for _ in range(5):boss.ray(ray,hero,platforms(Platform))
                            self.assertEqual(boss.hp,11 if lane is not None and lane!=guard else 12)

    def test_shield_is_rigid_and_both_guard_directions_use_matching_masks(self):
        meta=geometry();sizes={tuple(meta['frames'][f'move-{i}']['bounds'][2:]) for i in range(37)}
        self.assertEqual(len(sizes),1)
        for start,end in (('low','high'),('high','low')):
            boss=Lohengrin();boss.guard=start;boss.guard_next=end
            for step in range(1,36):
                boss.guard_warning=.3-step/36*.3
                self.assertEqual(boss.animation_frame_key(),f'move-{step if start=="low" else 36-step}')
                self.assertIs(boss.body.frame,boss.shield.frame)

    def test_bounded_alternating_summons_and_no_projectiles_at_any_cycle(self):
        for cycle in (1,2,100):
            boss=Lohengrin();hero=Hero(300,650);born=[]
            for _ in range(120*45):
                boss.update(STEP,hero,cycle)
                born.extend(e for e in boss.events if e in ('spawn','spawn_air'));boss.events.clear()
                self.assertEqual(boss.bolts,[])
                self.assertNotIn(boss.state,('aim','volley'))
            self.assertEqual(born,['spawn','spawn_air'])
            self.assertIsNotNone(boss.minion);self.assertIsNotNone(boss.vulture)
            self.assertEqual(boss.minion.difficulty.hoplite_alert,.35)
            self.assertEqual(boss.vulture.difficulty.vulture_warning,.70)

    def test_summons_wait_when_the_hero_occupies_the_arrival_zone(self):
        for kind,x,y in (('knight',1120,650),('vulture',800,187)):
            boss=Lohengrin();boss.state='summon';boss.pending_kind=kind;boss.spawn_x=x;boss.timer=SUMMON_WARNING-.001
            boss.update(.01,Hero(x,y),1)
            self.assertIsNone(boss.minion);self.assertIsNone(boss.vulture)
            self.assertLess(boss.timer,SUMMON_WARNING)
            boss.timer=SUMMON_WARNING;boss.update(STEP,Hero(200,650),1)
            self.assertIsNotNone(boss.minion if kind=='knight' else boss.vulture)
            self.assertEqual(boss.invocation,SUMMON_INTERVAL[0])
            if boss.vulture is not None:self.assertGreaterEqual(boss.vulture.cooldown,1.2)

    def test_air_minion_can_be_burned_by_current_ray_without_points_or_new_resource(self):
        boss=Lohengrin();boss.state='idle';boss.vulture=boss.create_vulture()
        boss.vulture.x=boss.vulture.px=500;boss.vulture.y=boss.vulture.py=350
        hero=Hero(260,385);hero.grounded=True;ray=SolarRay();ray.update(.16,hero,True)
        boss.ray(ray,hero,platforms(Platform))
        self.assertFalse(boss.vulture.alive);self.assertIn('air_burn',boss.events)

    def test_summoned_vulture_keeps_the_normal_committed_dive_speed(self):
        from jumpingjack.vulture import DIVE_SPEED
        boss=Lohengrin();bird=boss.create_vulture();hero=Hero(400,650)
        bird.change('warning');bird.timer=.70-STEP;bird.target=(400.,623.)
        bird.update(STEP,hero,[],can_attack=True)
        self.assertEqual(bird.state,'dive')
        self.assertAlmostEqual(math.hypot(bird.vx,bird.vy),DIVE_SPEED)

    def test_roundtrip_preserves_both_creatures_and_the_invocation_clocks(self):
        boss=Lohengrin();boss.state='summon';boss.pending_kind='vulture';boss.timer=1.1;boss.air_home_x=800
        boss.minion=boss.create_minion(1120);boss.vulture=boss.create_vulture();boss.vulture.cooldown=.7
        document=json.loads(json.dumps(boss.document()));restored=Lohengrin.from_document(document)
        self.assertEqual(restored.document(),document)
        self.assertEqual(restored.vulture.difficulty.vulture_rearm,4.5)
        self.assertEqual(restored.minion.difficulty,boss.minion.difficulty)
        bad=copy.deepcopy(document);bad['bolts']=[{}]
        with self.assertRaises(ValueError):Lohengrin.from_document(bad)

    def test_labels_cover_every_existing_language(self):
        from jumpingjack.localization import CODES,translate
        from jumpingjack.lohengrin_catalog import TEXTS,ROWS
        self.assertEqual(set(ROWS),set(CODES)-{'fr'})
        for language in ROWS:
            for text in TEXTS:self.assertTrue(translate(text,language))

    def test_head_follows_height_gently_and_returns_to_neutral_behind(self):
        from jumpingjack.lohengrin_animation import head_target,head_index
        boss=Lohengrin();boss.state='idle'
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

    def test_head_is_cosmetic_for_saves_and_guard_geometry_is_unchanged(self):
        boss=Lohengrin();boss.state='idle';saved=boss.document()
        boss._head_pitch=boss._head_previous=8.
        self.assertEqual(boss.document(),saved)
        self.assertEqual(Lohengrin.from_document(saved)._head_pitch,0.)
        from jumpingjack.lohengrin_animation import head_data,posed_geometry
        x,y,w,h=head_data()['roi']
        for step in range(37):
            key=f'move-{step}';original=geometry()['frames'][key]
            for index in (1,12,24):
                frame=posed_geometry(key,index)['frames'][key]
                self.assertEqual(frame['rows'],original['rows'])
                self.assertEqual(frame['body_rows'][:y],original['body_rows'][:y])
                self.assertEqual(frame['body_rows'][y+h:],original['body_rows'][y+h:])

    def test_head_tiles_keep_original_guard_and_neck_at_neutral(self):
        import pygame as pg
        from pathlib import Path
        from jumpingjack.lohengrin_animation import head_data
        root=Path(__file__).resolve().parents[1]/'assets/lohengrin'
        bank=pg.image.load(str(root/'atlas.png'));heads=pg.image.load(str(root/'head-atlas.png'))
        data=head_data();x,y,w,h=data['roi'];cols=data['columns']
        for step in range(37):
            key=f'move-{step}';sx,sy,_,_=geometry()['frames'][key]['area'];tile=data['frames'][key][0]
            self.assertEqual(pg.image.tobytes(bank.subsurface((sx+x,sy+y,w,h)),'RGBA'),
                             pg.image.tobytes(heads.subsurface((tile%cols*w,tile//cols*h,w,h)),'RGBA'))

class SwanKnightGame(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()
    def setUp(self):
        g=self.g;g.hotseat=None;g.new_game();g.start_level(12);g.state='play';g.sound_on=False;g.enter_sobek();g.sobek.state='idle'

    def test_bos3_direct_entry_and_current_nonboss_saves_remain_nonboss(self):
        import pygame as pg
        g=self.g;g.start_level(12);data=capture(g);self.assertNotIn('lohengrin',data)
        restore(g,data);self.assertIsNone(g.sobek)
        g.enter_menu('title')
        for c in 'BOS3':g.menu_key(pg.key.key_code(c.lower()),c)
        self.assertIsInstance(g.sobek,Lohengrin);self.assertEqual(g.cheats,['BOS3']);self.assertEqual(g.state,'play')

    def test_crypt_round_trip_preserves_fight_and_never_replenishes_treasure(self):
        g=self.g;g.sobek.hp=7;g.sobek.minion=g.sobek.create_minion(1120)
        g.sobek.vulture=g.sobek.create_vulture();g.level_bonus_awarded=True
        lives=g.lives
        for visit in range(3):
            for _ in range(500):
                g.update(STEP,1,False,False)
                if g.in_crypt:break
            self.assertTrue(g.in_crypt);self.assertFalse(g.can_save())
            self.assertIsNone(g.tower_config);self.assertEqual(len(g.hoplites),3)
            self.assertEqual(len(g.gems),3)
            parent=json.loads(json.dumps(g.secret_crypt['parent']))
            self.assertNotIn('secret_crypt',parent)
            if visit==0:
                g.hoplites[1].ignite();g.taken={0,2}
            else:
                self.assertFalse(g.hoplites[1].alive);self.assertEqual(g.taken,{0,2})
            for x,y in g.secret_config.MEDALLIONS:
                g.hero=Hero(x,y+30);g.collect_secret_medallions()
            self.assertEqual((g.lives,g.score),(lives+1,1500))
            saved=json.loads(json.dumps(capture(g)));validate(saved);restore(g,saved);g.state='play'
            g.hero=Hero(36,620);g.hero.grounded=True
            for _ in range(60):
                g.update(STEP,-1,False,False)
                if not g.in_crypt:break
            self.assertFalse(g.in_crypt);self.assertEqual(json.loads(json.dumps(g.sobek.document())),parent['lohengrin'])
            self.assertGreater(g.hero.x,g.sobek.x);self.assertEqual(g.cam,0)
            self.assertEqual(g.level_stats['medallions'],3);validate(capture(g))

    def test_crypt_reverb_stays_inside_the_treasure_room(self):
        from jumpingjack.cave_audio import ReverbSource
        g=self.g;g.sound_on=True
        with patch.object(g.spatial_audio,'play') as play:
            g.sound('knight_destruction',760)
            self.assertIs(play.call_args.args[0],g.sounds['knight_destruction'])
            self.assertTrue(g.enter_crypt())
            self.assertIs(play.call_args.args[0],g.sounds['secret_discovery'])
            g.sound('checkpoint',760)
            self.assertIs(play.call_args.args[0],g.cave_sounds['checkpoint'])
            for name in ('jump','gem','medallion','life','knight_destruction','sword_death'):
                g.sound(name,760)
                self.assertIs(play.call_args.args[0],g.cave_sounds[name])
                self.assertEqual(play.call_args.args[1],760)
            self.assertGreater(g.cave_sounds['knight_destruction'].get_length(),
                               g.sounds['knight_destruction'].get_length()+.65)
            g.sound('solar')
            self.assertIsInstance(play.call_args.args[1],ReverbSource)
            g.state='pause';g.sound('gem')
            self.assertIs(play.call_args.args[0],g.sounds['gem'])
            g.state='play';self.assertTrue(g.leave_secret_excursion())
            g.sound('jump')
            self.assertIs(play.call_args.args[0],g.sounds['jump'])

    def test_crypt_restart_death_and_hotseat(self):
        g=self.g;g.new_game(2);g.start_level(12);g.enter_sobek();g.state='play'
        self.assertTrue(g.enter_crypt())
        g.hoplites[0].ignite();g.taken={1};g.secret_crypt['collected']=[2]
        g.restart_level()
        self.assertFalse(g.hoplites[0].alive);self.assertEqual(g.taken,{1})
        g.kill_hero(hoplite=g.hoplites[1]);finish_respawn(g)
        self.assertEqual(g.state,'handoff');self.assertIsNone(g.secret_crypt)
        g.hotseat.next_turn(g);g.state='play';finish_respawn(g)
        self.assertTrue(g.in_crypt);self.assertEqual(g.secret_crypt['collected'],[2])
        self.assertFalse(g.hoplites[0].alive)
        self.assertTrue(g.leave_secret_excursion());self.assertEqual(g.sobek.save_key,'lohengrin')
        validate(capture(g))

    def test_death_keeps_hp_and_phase_and_clears_summons_and_refills_energy(self):
        g=self.g;g.sobek.hp=5;g.sobek.phase=2;g.sobek.minion=g.sobek.create_minion(1120);g.sobek.vulture=g.sobek.create_vulture()
        g.kill_hero(fire=(900,500));finish_respawn(g)
        self.assertIsInstance(g.sobek,Lohengrin);self.assertEqual((g.sobek.hp,g.sobek.phase,g.energy.value),(5,2,60))
        self.assertIsNone(g.sobek.minion);self.assertIsNone(g.sobek.vulture)

    def test_summoned_vulture_death_can_be_saved_and_resumed_without_world_actor(self):
        g=self.g;g.vultures=[];g.sobek.hp=9;g.sobek.vulture=g.sobek.create_vulture()
        g.kill_hero(vulture=g.sobek.vulture)
        g.update(STEP,0,False,False)
        # Restore the level's ordinary actor collection before capturing: the
        # encounter attacker is independent of it and its index must stay local.
        from jumpingjack.campaign import CONFIGS
        from jumpingjack.vulture import Vulture
        g.vultures=[Vulture(i,CONFIGS[12].VULTURES) for i in range(len(CONFIGS[12].VULTURES))]
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data)
        self.assertEqual(g.hero_death.kind,'vulture');self.assertEqual(g.sobek.hp,9)
        finish_respawn(g);self.assertEqual(g.sobek.hp,9);self.assertIsNone(g.sobek.vulture)

    def test_contact_is_fatal_with_fire_death_and_invi_still_protects(self):
        g=self.g;g.hero=Hero(900,550);g.hero.grounded=True;g.invuln=0
        g.update(STEP,0,False,False)
        self.assertTrue(g.hero_death.active);self.assertEqual(g.hero_death.kind,'fire')
        finish_respawn(g);g.cheats=['INVI'];g.invuln=0;g.hero=Hero(900,550);g.hero.grounded=True
        g.update(STEP,0,False,False);self.assertFalse(g.hero_death.active)

    def test_both_minions_and_damage_are_saved_independently_per_player(self):
        g=self.g;g.new_game(2);g.start_level(12);g.enter_sobek();g.state='play';g.sobek.hp=7
        g.sobek.minion=g.sobek.create_minion(1120);g.sobek.vulture=g.sobek.create_vulture()
        first=g.sobek.document();g.hotseat.next_turn(g);g.start_level(4);g.enter_sobek();g.state='play';g.sobek.hp=4
        data=json.loads(json.dumps(capture(g)));validate(data);restore(g,data);g.hotseat.next_turn(g)
        self.assertIsInstance(g.sobek,Lohengrin);self.assertEqual(g.sobek.document(),first)
        g.hotseat.next_turn(g);self.assertIs(type(g.sobek),Sobek);self.assertEqual(g.sobek.hp,4)

    def test_victory_rewards_once_then_travels_to_new_york(self):
        g=self.g;g.sobek.hp=0;g.sobek.state='done';g.sobek.timer=3.
        g.update(STEP,0,False,False);self.assertEqual(g.state,'win');score=g.score
        g.state='play';g.update(STEP,0,False,False);self.assertEqual(g.score,score)
        g.continue_or_restart();self.assertEqual(g.state,'travel');g.finish_world_journey();self.assertEqual(g.level_id,13)

    def test_blade_lights_during_invocation_and_no_new_textures_are_created_by_draw(self):
        g=self.g;g.sobek.state='idle';canvas=Mock();g.lohengrin_art.draw(canvas,g.sobek,1)
        self.assertEqual(canvas.native.blit.call_count,1)
        g.sobek.state='summon';g.sobek.timer=1.5;canvas=Mock();g.lohengrin_art.draw(canvas,g.sobek,1)
        self.assertEqual(canvas.native.blit.call_count,2)
        self.assertIs(canvas.native.blit.call_args_list[-1].args[0],g.lohengrin_art.invocation)
