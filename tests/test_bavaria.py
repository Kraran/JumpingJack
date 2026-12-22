import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
import tempfile
from pathlib import Path
import unittest
from unittest.mock import Mock,patch
from jumpingjack.main import Game,Hero,STEP
from jumpingjack.campaign import CONFIGS,TOWERS,LAST_LEVEL
from jumpingjack.bavaria_levels import LEVELS,HUD_LABELS
from jumpingjack.balance import PROFILES,RESERVED_WORLD_ENDS
from jumpingjack.savegame import capture,restore,validate
from jumpingjack.localization import CODES,translate
from tools.audit_balance import audit_level,audit_balconies
import tools.verify_tower as tower_verifier


class BavarianGeometryTests(unittest.TestCase):
    def test_all_new_balconies_including_acropolis_are_accessible(self):
        reports=audit_balconies((8,9,10,11))
        # Level 8 counts the two ACROPOLIS_SKY_LEDGES added in v1.2.0 (secret ascent).
        self.assertEqual([r['balconies'] for r in reports],[32,25,30,37])

    def test_castle_climb_has_galleries_and_a_growing_jump_height(self):
        tower=TOWERS[12]
        gaps=[(tower.BASE_Y if i==0 else tower.LEDGES[i-1][1])-y
              for i,(x,y,w) in enumerate(tower.LEDGES)]
        self.assertEqual(sum(gap==0 for gap in gaps),4)
        positive=lambda group:[gap for gap in group if gap]
        lower=positive(gaps[:32]);middle=positive(gaps[32:64]);upper=positive(gaps[64:])
        self.assertLess(sum(lower)/len(lower),sum(middle)/len(middle))
        self.assertLess(sum(middle)/len(middle),sum(upper)/len(upper))
        self.assertLessEqual(max(gaps),180)

    def test_horizontal_routes_checkpoints_and_all_medals_without_energy(self):
        for level in LEVELS:
            with self.subTest(level=level):
                row=audit_level(level)
                self.assertTrue(all(gap['valid'] for gap in row['gaps']),row['gaps'])
                self.assertTrue(all(spawn['supported'] and spawn['edge_margin']>=60 for spawn in row['respawns']))
                self.assertTrue(row['medallion_vertical_jump'])

    def test_castle_tower_complete_ascent_without_glide_teleports_or_blades(self):
        with patch.object(tower_verifier,'tower',TOWERS[12]):report=tower_verifier.verify(inspect_spikes=True)
        self.assertEqual(report['platforms_reached'],96)
        self.assertFalse(report['glide_used']);self.assertFalse(report['teleports_used'])
        self.assertEqual(report['unsafe_spike_rows'],[])

    def test_encounter_progression_reaches_reserved_world_three_target(self):
        self.assertEqual(PROFILES[12],RESERVED_WORLD_ENDS[12])
        for a,b in zip(range(8,12),range(9,13)):
            self.assertLess(PROFILES[a].beetle_speed,PROFILES[b].beetle_speed)
            self.assertGreater(PROFILES[a].scorpion_charge,PROFILES[b].scorpion_charge)
        self.assertLess(PROFILES[12].hoplite_speed,RESERVED_WORLD_ENDS[16].hoplite_speed)

    def test_labels_translate_in_every_supported_language(self):
        for language in CODES:
            for level,label in HUD_LABELS.items():
                result=translate(label,language)
                self.assertIn(f'{level:02}',result)
                if language!='fr':self.assertNotEqual(result,label,(language,label))


class BavarianGameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary=tempfile.TemporaryDirectory(prefix='jj-bavaria-tests-')
        root=Path(cls.temporary.name)
        cls.g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
    @classmethod
    def tearDownClass(cls):cls.g.close();cls.temporary.cleanup()
    def setUp(self):self.g.new_game();self.g.settings.language='fr'

    def test_castle_roof_landing_shows_results_across_the_crown_without_a_door(self):
        g=self.g;tower=TOWERS[12]
        for x in (200,640,800):
            g.start_level(12);g.state='play';g.invuln=100
            roof=next(p for p in g.platforms if p.kind=='bavarian_roof')
            self.assertEqual((roof.x,roof.x+roof.w,roof.y),
                             (tower.ROOF_LEFT,tower.ROOF_RIGHT,tower.SUMMIT[1]))
            g.hero=Hero(x,tower.SUMMIT[1]-100)
            self.assertFalse(tower.completed(g.hero))
            with patch.object(g,'enter_sobek') as enter:
                for _ in range(120):
                    g.update(STEP,0,False,False)
                    if g.state=='win':break
                enter.assert_not_called()
            self.assertEqual(g.state,'win',x)
            self.assertTrue(g.level_bonus_awarded)
            self.assertTrue(g.hero.grounded)
            self.assertAlmostEqual(g.hero.y,tower.SUMMIT[1])
            self.assertFalse(g.temple_exit.active)

    def test_castle_roof_is_reached_by_the_last_real_jump(self):
        g=self.g;tower=TOWERS[12]
        g.start_level(12);g.state='play';g.invuln=100
        x,y,w=tower.LEDGES[-1]
        g.hero=Hero(x+w/2,y);g.hero.grounded=True
        with patch.object(g,'enter_sobek') as enter:
            for tick in range(240):
                error=tower.ROOF_RIGHT-80-(g.hero.x+g.hero.vx*abs(g.hero.vx)/3500)
                axis=1 if error>2 else -1 if error<-2 else 0
                g.update(STEP,axis,False,tick==0)
                if g.state=='win':break
            enter.assert_not_called()
        self.assertEqual(g.state,'win')
        self.assertAlmostEqual(g.hero.y,tower.SUMMIT[1])

    def test_atlas_eight_to_nine_keeps_run_and_banks_stats_once(self):
        g=self.g;g.start_level(8);g.lives=2;g.energy.value=17;g.score=1234;g.elapsed=45
        g.medallions.collect(8);g.enter_sobek();g.state='win';g.continue_or_restart()
        self.assertEqual((g.state,g.level_id),('travel',8))
        self.assertEqual((g.world_journey.source,g.world_journey.target),(1,2))
        before=capture(g);g.continue_or_restart();self.assertEqual(capture(g),before)
        g.finish_world_journey();g.finish_world_journey()
        self.assertEqual((g.level_id,g.lives,g.score,g.energy.value),(9,2,1234,17))
        self.assertEqual(g.run_totals['elapsed'],45);self.assertEqual(g.medallions.claimed_levels,{8})

    def test_save_roundtrips_each_level_checkpoint_and_defeated_enemies(self):
        g=self.g
        for level in LEVELS:
            g.start_level(level);g.state='play';g.score=1230;g.level_score=20;g.taken={0}
            g.medallions.claimed_levels=set(range(1,level+1));g.medallions.count=2
            point=g.obelisks[-1];point.active=True;g.check_index=2;g.checkpoint=(point.x-60,point.y)
            g.respawn_hero()
            if g.hoplites:g.hoplites[0].ignite()
            if g.gyrospheres:g.gyrospheres[0].destroy()
            expected=json.loads(json.dumps(capture(g)))
            g.new_game();restore(g,expected)
            self.assertEqual(json.loads(json.dumps(capture(g))),expected,level)
            self.assertEqual((g.hero.x,g.hero.y),g.checkpoint)
            for name in ('beetle_motions','vultures','scorpions','hoplites'):
                for enemy in getattr(g,name):self.assertIs(enemy.difficulty,PROFILES[level])

    def test_every_entrance_and_checkpoint_survives_first_second(self):
        g=self.g
        for level,config in LEVELS.items():
            for point in (config.START,*((x-60,y) for x,y in config.CHECKPOINTS)):
                g.start_level(level);g.state='play';g.checkpoint=point;g.respawn_hero()
                for _ in range(120):g.update(STEP,0,False,False)
                self.assertEqual(g.lives,3,(level,point));self.assertFalse(g.hero_death.active,(level,point))

    def test_vertical_checkpoint_and_no_checkpoint_death_resume_current_level(self):
        g=self.g
        for level in LEVELS:
            g.start_level(level);g.state='play';g.lives=2
            g.hero=Hero(700,800 if level!=12 else 14450)
            g.kill_hero(pit=True)
            for _ in range(900):
                g.update(STEP,0,False,False)
                if not g.hero_death.active and not g.resurrection.active:break
            self.assertEqual((g.level_id,g.lives),(level,1))
            self.assertEqual((g.hero.x,g.hero.y),LEVELS[level].START)
            g.kill_hero(pit=True)
            for _ in range(900):
                g.update(STEP,0,False,False)
                if g.state=='game_over':break
            self.assertEqual((g.state,g.lives),('game_over',0))
            before=(g.hero.x,g.hero.y);g.update(STEP,0,False,False)
            self.assertEqual((g.hero.x,g.hero.y),before)

    def test_each_bavarian_level_can_finish_and_twelve_leads_to_new_york(self):
        g=self.g
        for level,config in LEVELS.items():
            g.new_game();g.start_level(level);g.state='play'
            g.hero=Hero(*(config.SUMMIT if level==12 else (config.LENGTH+96,config.FLOORS[-1][2])))
            g.hero.grounded=True;g.invuln=10;g.update(STEP,0,False,False)
            if level==10:
                self.assertTrue(g.temple_exit.active)
                for _ in range(400):
                    if g.state=='win':break
                    g.update(STEP,0,False,False)
            if level==12:
                from jumpingjack.lohengrin import Lohengrin
                self.assertEqual(g.state,'win');self.assertIsNone(g.sobek);g.continue_or_restart()
                self.assertIsInstance(g.sobek,Lohengrin);self.assertTrue(g.level_bonus_awarded)
                g.sobek.hp=0;g.sobek.state='done';g.sobek.timer=3.
                g.update(STEP,0,False,False)
            self.assertEqual(g.state,'win',level)
            expected=level*1000+300;self.assertEqual(g.score,expected)
            g.complete_level();self.assertEqual(g.score,expected)
            g.run_score_handled=True;g.continue_or_restart()
            if level<12:self.assertEqual((g.level_id,g.state),(level+1,'play'))
            else:
                self.assertEqual((g.level_id,g.state,g.world_journey.target),(12,'travel',3))
                g.finish_world_journey();self.assertEqual((g.level_id,g.state),(13,'play'))

    def test_hotseat_atlas_and_new_level_saves_keep_both_runs(self):
        g=self.g;g.start_players(2);g.start_level(8);g.enter_sobek();g.state='win';g.continue_or_restart();g.finish_world_journey()
        self.assertEqual((g.level_id,g.hotseat.active),(9,0))
        document=json.loads(json.dumps(capture(g)));restore(g,document)
        self.assertEqual(json.loads(json.dumps(capture(g))),document)
        g.lives=2;g.finish_death()
        self.assertEqual((g.hotseat.active,g.level_id,g.state),(1,1,'handoff'))

    def test_codes_scores_and_invalid_future_level(self):
        g=self.g
        for level in LEVELS:
            g.menu.code='';self.assertTrue(g.menu.feed_code(f'LV{level:02}',g.time));self.assertEqual(g.menu.code_level,level)
            g.high_scores.submit('ABC',level*100,level,'game_over',f'{level:032x}')
        g.start_level(12);data=capture(g);data['level']=LAST_LEVEL+1
        with self.assertRaises(ValueError):validate(data)
        data=capture(g);data['medallions']['claimed']=[LAST_LEVEL+1]
        with self.assertRaises(ValueError):validate(data)

    def test_parallax_variants_are_resident_and_follow_absolute_camera(self):
        art=self.g.bavaria_art
        for level in (9,10):
            # The non-repeating castle panorama covers the final camera crop as well as the start.
            end=(CONFIGS[level].LENGTH-1280)*1.5*.08+400+1920
            self.assertGreaterEqual(art.far[level].get_width(),end)
        for _level,layers in art.layers.items():
            if _level in (9,10,11):continue  # Authored, non-repeating scenery.
            for layer in layers:
                self.assertEqual(len(layer.images),3)
                for tile in (0,1,2,3,2,1,0,-1):
                    target=Mock();target.get_width.return_value=1920
                    layer.draw(target,tile*layer.image.get_width()*25/layer.numerator)
                    self.assertIs(target.blit.call_args_list[0].args[0],layer.images[tile%3])
                for image in layer.images:self.assertTrue(any(image is resident for resident in art.images))

    def test_castle_approach_is_unique_supported_resident_and_reversible(self):
        art=self.g.bavaria_art;route=art.castle_route
        self.assertEqual([row[0] for row in route.landmarks],
            ['retained-firs','retained-oak','retaining-wall','terrace-garden','service-courtyard'])
        self.assertEqual([layer.ratio for layer in route.layers],[.24,.48])
        for image in route.images:self.assertTrue(any(image is resident for resident in art.images))
        for layer,base in zip(route.layers,(875,905)):
            for image,_x,top in route.terrain[layer.numerator]:
                for x in range(0,image.get_width(),47):
                    self.assertGreaterEqual(image.get_at((x,base-top)).a,240)
            target=Mock();layer.draw(target,1000000);target.blit.assert_not_called()
            target=Mock();layer.draw(target,7500.375);before=target.blit.call_args_list
            layer.draw(Mock(),0);layer.draw(Mock(),19680)
            target=Mock();layer.draw(target,7500.375)
            self.assertEqual(before,target.blit.call_args_list)

    def test_castle_approach_aprons_have_no_gaps_and_gate_wall_tracks_both_axes(self):
        import pygame as pg
        from jumpingjack.castle_route_scenery import ApproachLayer
        route=self.g.bavaria_art.castle_route
        target=pg.Surface((1920,1080),pg.SRCALPHA)
        for layer in route.layers:
            bank=ApproachLayer(route.terrain[layer.numerator],layer.numerator)
            for camera in (0,1000,3500,4400,7000,8800,11300,13120):
                target.fill((0,0,0,0));bank.draw(target,camera*1.5)
                for x in range(0,1920,47):
                    for y in (925,940,1079):self.assertEqual(target.get_at((x,y)).a,255)
        a,b=Mock(),Mock();left=self.g.bavaria_art.gate_left
        route.draw_entrance(a,12000,-120,left);route.draw_entrance(b,12040,-100,left)
        ax,ay=a.blit.call_args.args[1];bx,by=b.blit.call_args.args[1]
        self.assertEqual((bx-ax,by-ay),(-60,-30))

    def test_castle_approach_render_never_builds_resources_or_changes_progress(self):
        g=self.g;g.start_level(10);g.state='play'
        geometry=[vars(p).copy() for p in g.platforms]
        progress=(g.score,g.lives,g.energy.value)
        with patch('pygame.image.load',side_effect=AssertionError('runtime load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')),\
             patch('pygame.transform.flip',side_effect=AssertionError('runtime flip')),\
             patch('pygame.Surface',side_effect=AssertionError('runtime surface')):
            for camera in (0,1200,4400,8800,11300,13120,4400,0):
                g.native_canvas.begin()
                g.bavaria_art.background(g.canvas,camera,10,CONFIGS[10].floor_height(camera+480)-620)
        self.assertEqual(geometry,[vars(p).copy() for p in g.platforms])
        self.assertEqual(progress,(g.score,g.lives,g.energy.value))

    def test_castle_route_checkpoint_plinths_reach_both_terraces(self):
        g=self.g;g.start_level(10);g.state='play'
        for x,y in LEVELS[10].CHECKPOINTS:
            g.cam=g.prev_cam=x-600
            g.cam_y=g.prev_cam_y=y-620
            with patch.object(g.obelisk_sprites,'draw',wraps=g.obelisk_sprites.draw) as draw:
                g.draw(1,present=False)
            draw.assert_called_once()
            _,obelisk,_,base_y,_=draw.call_args.args
            self.assertEqual((obelisk.x,obelisk.y),(x,y))
            self.assertEqual(base_y,y+2)

    def test_building_corners_and_gate_have_opaque_terrain_on_their_own_plane(self):
        import pygame as pg
        route=self.g.bavaria_art.castle_route
        self.assertEqual(set(route.supports),
            {'retaining-wall','terrace-garden','service-courtyard','entrance'})
        for name,(image,profile,walkline,margin) in route.supports.items():
            with self.subTest(building=name):
                # The distant moving landscape cannot appear between any
                # raised source corner and the local ground beneath it.
                for x in range(0,len(profile),31):
                    for y in range(profile[x]+1,min(image.get_height(),walkline+80),7):
                        self.assertEqual(image.get_at((x+margin,y)).a,255,(name,x,y))
        # The projecting rocks lie outside the source profile, in its left margin.
        image,_,walkline,margin=route.supports['entrance']
        masonry=image.subsurface((margin+300,walkline-400,route.gate_offset-300,300))
        self.assertEqual(pg.mask.from_surface(masonry,254).count(),masonry.get_width()*masonry.get_height())
        for x in range(45,margin+120):
            top=next(y for y in range(walkline-200,walkline) if image.get_at((x,y)).a>=245)
            self.assertTrue(all(image.get_at((x,y)).a==255 for y in range(top,image.get_height())),x)
        target=Mock();route.draw_entrance(target,13120,-180,self.g.bavaria_art.gate_left)
        self.assertIs(target.blit.call_args_list[0].args[0],route.entrance)

    def test_drain_water_moves_only_at_the_two_outlets_and_replays_exactly(self):
        import pygame as pg
        g=self.g;water=g.bavaria_art.castle_route.drain_water
        self.assertEqual(len(water.outlets),2)
        for atlas in water.images:self.assertTrue(any(atlas is image for image in g.bavaria_art.images))
        areas=[pg.Rect(x,y,w,h) for _atlas,x,y,w,h,_delay in water.outlets]
        def render(time):
            g.native_canvas.begin();water.draw(g.canvas.native,0,time)
            return g.capture()
        with patch('pygame.Surface',side_effect=AssertionError('runtime surface')),\
             patch('pygame.image.load',side_effect=AssertionError('runtime image')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime transform')):
            a,b=render(0),render(.4)
            changed=[0,0]
            for x in range(0,1920,5):
                for y in range(0,1080,5):
                    index=next((i for i,area in enumerate(areas) if area.collidepoint(x,y)),None)
                    if index is None:self.assertEqual(a.get_at((x,y)),b.get_at((x,y)))
                    else:changed[index]+=a.get_at((x,y))!=b.get_at((x,y))
            self.assertTrue(all(count>5 for count in changed),changed)
            self.assertEqual(pg.image.tobytes(a,'RGBA'),pg.image.tobytes(render(0),'RGBA'))

    def test_drain_water_uses_interpolated_level_time_and_stops_in_pause(self):
        g=self.g;g.start_level(10);g.state='play'
        water=g.bavaria_art.castle_route.drain_water
        g.previous_elapsed=.5;g.elapsed=.75;g.render_alpha=.5
        route=g.bavaria_art.castle_route
        with patch.object(water,'draw',wraps=water.draw) as draw,\
             patch.object(route.leaves,'draw',wraps=route.leaves.draw) as plants,\
             patch.object(route.birds,'draw',wraps=route.birds.draw) as birds:
            g.background(0)
            self.assertAlmostEqual(draw.call_args.args[-1],.625)
            self.assertAlmostEqual(plants.call_args.args[2],.625)
            self.assertAlmostEqual(birds.call_args.args[-1],.625)
            draw.reset_mock();plants.reset_mock();birds.reset_mock();g.state='pause';before=g.elapsed
            with patch.object(g,'close'),patch.object(g.pacer,'wait'):g.run(frames=2)
            self.assertEqual(g.elapsed,before)
            self.assertTrue(draw.call_args_list)
            self.assertTrue(all(call.args[-1]==before for call in draw.call_args_list))
            self.assertTrue(all(call.args[2]==before for call in plants.call_args_list))
            self.assertTrue(all(call.args[-1]==before for call in birds.call_args_list))

    def test_all_vegetation_is_static_when_loose_leaves_and_water_are_hidden(self):
        import pygame as pg
        route=self.g.bavaria_art.castle_route
        def render(camera,time):
            self.g.native_canvas.begin()
            self.g.bavaria_art.background(self.g.canvas,camera,10,-180 if camera>11000 else 0,time)
            return pg.image.tobytes(self.g.capture(),'RGBA')
        with patch.object(route.leaves,'draw'),patch.object(route.drain_water,'draw'),\
             patch.object(route.lights,'draw'),patch.object(route.birds,'draw'):
            for camera in (0,4400,8800,12600):
                self.assertEqual(render(camera,0),render(camera,4.2),camera)

    def test_loose_leaves_are_sparse_camera_locked_and_deterministic(self):
        from jumpingjack.castle_foliage_wind import CELL
        leaves=self.g.bavaria_art.castle_route.leaves
        for image in leaves.images:self.assertTrue(any(image is resident for resident in self.g.bavaria_art.images))
        for camera in (0,4400,6200,8800,13120):
            for step in range(192):
                time=step/8;visible=0
                for plane in (6,12):
                    points=leaves.sample(camera*1.5,time,plane)
                    visible+=sum(-CELL<x<1920 and -CELL<y<1080 and opacity>0
                                 for x,y,_pose,_row,opacity in points)
                    self.assertEqual(points,leaves.sample(camera*1.5,time,plane))
                self.assertLessEqual(visible,2)
        for plane in (6,12):
            a=leaves.sample(0,1.3,plane);b=leaves.sample(600,1.3,plane)
            self.assertTrue(a)
            for before,after in zip(a,b):
                self.assertEqual(before[0]-after[0],600*plane//25)
                self.assertEqual(before[1:],after[1:])

    def test_loose_leaves_need_no_runtime_preparation_and_rewind_exactly(self):
        import pygame as pg
        leaves=self.g.bavaria_art.castle_route.leaves
        def render(time):
            self.g.native_canvas.begin()
            for plane in (6,12):leaves.draw(self.g.native_canvas,0,time,plane)
            return pg.image.tobytes(self.g.capture(),'RGBA')
        with patch('pygame.Surface',side_effect=AssertionError('runtime surface')),\
             patch('pygame.image.load',side_effect=AssertionError('runtime image')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')):
            before=render(1.3)
            self.assertNotEqual(before,render(3.1))
            self.assertEqual(before,render(1.3))

    def test_gate_lamps_change_only_their_local_glow_and_replay_exactly(self):
        import pygame as pg
        from jumpingjack.rendering import pixel
        g=self.g;art=g.bavaria_art;lights=art.castle_route.lights
        self.assertEqual(len(lights.lamps),4)
        for image in lights.images:self.assertTrue(any(image is resident for resident in art.images))
        left=pixel((art.gate_left-13120)*1.5)
        top=pixel(620*1.5)-art.gateway.get_height()+8
        areas=[area.move(left,top) for area in lights.areas]
        def render(time):
            g.native_canvas.begin();art.background(g.canvas,13120,10,-180,time)
            return g.capture()
        with patch('pygame.Surface',side_effect=AssertionError('runtime surface')),\
             patch('pygame.image.load',side_effect=AssertionError('runtime load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime transform')),\
             patch.object(art.castle_route.birds,'draw'):
            a,b=render(0),render(1.2);changed=0
            for x in range(0,1920,5):
                for y in range(0,1080,5):
                    if any(area.collidepoint(x,y) for area in areas):changed+=a.get_at((x,y))!=b.get_at((x,y))
                    else:self.assertEqual(a.get_at((x,y)),b.get_at((x,y)),(x,y))
            self.assertGreater(changed,20)
            self.assertEqual(pg.image.tobytes(a,'RGBA'),pg.image.tobytes(render(0),'RGBA'))

    def test_gate_lamps_stop_in_pause_and_use_interpolated_level_time(self):
        g=self.g;g.start_level(10);g.state='play'
        g.cam=g.prev_cam=13120;g.cam_y=g.prev_cam_y=-180
        g.previous_elapsed=.5;g.elapsed=.75;g.render_alpha=.5
        lights=g.bavaria_art.castle_route.lights
        with patch.object(lights,'draw',wraps=lights.draw) as draw:
            g.background(g.cam)
            self.assertAlmostEqual(draw.call_args.args[-1],.625)
            draw.reset_mock();g.state='pause';before=g.elapsed
            with patch.object(g,'close'),patch.object(g.pacer,'wait'):g.run(frames=2)
            self.assertEqual(g.elapsed,before)
            self.assertTrue(draw.call_args_list)
            self.assertTrue(all(call.args[-1]==before for call in draw.call_args_list))

    def test_forest_flights_show_through_clearings_and_move_behind_the_trees(self):
        import pygame as pg
        art=self.g.bavaria_art
        birds=art.sky_birds[9]
        self.assertIn(birds.atlas,art.images)
        def sky(camera,time):
            self.g.native_canvas.begin()
            art.background(self.g.canvas,camera,9,time=time)
            return self.g.capture().subsurface((0,160,1920,220)).copy()
        for camera,time in ((0,0),(4200,20),(6940,30)):
            before=sky(camera,time)
            with patch.object(birds,'draw'):
                still=sky(camera,time)
            self.assertNotEqual(pg.image.tobytes(before,'RGB'),pg.image.tobytes(still,'RGB'))
            self.assertNotEqual(pg.image.tobytes(before,'RGB'),pg.image.tobytes(sky(camera,time+.5),'RGB'))

    def test_sky_birds_are_sparse_and_have_their_own_distant_plane(self):
        from jumpingjack.castle_sky_birds import CELL_W,POSES
        birds=self.g.bavaria_art.castle_route.birds
        self.assertEqual(birds.ratio,.12)
        self.assertGreater(birds.ratio,.08)
        self.assertLess(birds.ratio,.24)
        for image in birds.images:self.assertTrue(any(image is resident for resident in self.g.bavaria_art.images))
        for time in (0,1.3,17,70,600):
            a,b=birds.sample(0,time),birds.sample(600,time)
            self.assertEqual(len(a),5)
            for before,after in zip(a,b):
                self.assertEqual(before[0]-after[0],72)
                self.assertEqual(before[1:],after[1:])
                self.assertTrue(180<before[1]<290)
                self.assertTrue(0<=before[2]<POSES)
            self.assertLessEqual(sum(-CELL_W<x<1920 for x,_y,_pose,_row in a),5)
            self.assertEqual(a,birds.sample(0,time))
        for before,after in zip(birds.sample(0,0),birds.sample(0,4)):
            self.assertGreaterEqual(abs(before[0]-after[0]),60,'Flight must remain visible with a stationary camera')

    def test_sky_birds_move_during_real_forward_scrolling(self):
        g=self.g;g.start_level(10);g.state='play';g.invuln=100
        birds=g.bavaria_art.castle_route.birds
        before=birds.sample(g.cam*1.5,g.elapsed)
        # A protected walk on the first solid floor tests camera/time plumbing,
        # not combat balance or a route through the level's pits.
        for _ in range(360):g.update(STEP,1,False,False)
        self.assertGreater(g.cam,0)
        self.assertGreater(g.elapsed,2.9)
        after=birds.sample(g.cam*1.5,g.elapsed)
        self.assertLess(after[0][0],before[0][0]-60)
        with patch.object(birds,'draw',wraps=birds.draw) as draw:
            g.draw(1,present=False)
            self.assertAlmostEqual(draw.call_args.args[-1],g.elapsed)

    def test_sky_birds_animate_only_in_the_sky_without_runtime_preparation(self):
        import pygame as pg
        birds=self.g.bavaria_art.castle_route.birds
        def render(time):
            self.g.native_canvas.begin();birds.draw(self.g.native_canvas,0,time)
            return self.g.capture()
        with patch('pygame.Surface',side_effect=AssertionError('runtime surface')),\
             patch('pygame.image.load',side_effect=AssertionError('runtime image')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')):
            a,b=render(1.3),render(2.7)
            self.assertNotEqual(pg.image.tobytes(a,'RGBA'),pg.image.tobytes(b,'RGBA'))
            for area in ((0,0,1920,180),(0,310,1920,770)):
                self.assertEqual(pg.image.tobytes(a.subsurface(area),'RGBA'),pg.image.tobytes(b.subsurface(area),'RGBA'))
            self.assertEqual(pg.image.tobytes(a,'RGBA'),pg.image.tobytes(render(1.3),'RGBA'))

    def test_royal_rooms_are_unique_resident_and_non_repeating(self):
        art=self.g.bavaria_art;hall=art.hall_scenery
        self.assertEqual([name for name,_ in hall.rooms],['knights','music','swan','royal'])
        self.assertEqual(len(hall.landmarks),4)
        self.assertGreaterEqual(art.far[11].get_width(),(CONFIGS[11].LENGTH-1280)*1.5*.08+1920)
        self.assertTrue(any(art.far[11] is resident for resident in art.images))
        for layer in art.layers[11]:
            for image,_x,y in layer.objects:
                self.assertTrue(any(image is resident for resident in art.images))
                self.assertGreaterEqual(y,880,'Near planes contain only discreet pavement')
                self.assertLessEqual(y+image.get_height(),944)
                self.assertEqual(image.get_at((100,0)).a,0)
                self.assertEqual(image.get_at((100,image.get_height()-1)).a,0)
            target=Mock();layer.draw(target,1000000);target.blit.assert_not_called()
            target=Mock();layer.draw(target,7500.375);before=target.blit.call_args_list
            layer.draw(Mock(),0);target=Mock();layer.draw(target,7500.375)
            self.assertEqual(before,target.blit.call_args_list)

    def test_forest_landmarks_are_unique_rooted_and_resident(self):
        art=self.g.bavaria_art;forest=art.forest
        self.assertEqual([row[0] for row in forest.landmarks],
            ['deep-grove','retained-firs','old-oak','clearing-beech','alpine-outcrop','retained-oak'])
        self.assertEqual([layer.ratio for layer in forest.layers],[.24,.48])
        for image in forest.images:self.assertTrue(any(image is resident for resident in art.images))
        for layer,base in zip(forest.layers,(908,925)):
            ground=forest.terrain[layer.numerator][0]
            image,_x,top=ground
            self.assertEqual(image.get_width(),1440)
            for x in range(0,image.get_width(),47):
                self.assertGreaterEqual(image.get_at((x,base-top)).a,240,
                                        'Every root baseline must have solid support')
            target=Mock();layer.draw(target,1000000);target.blit.assert_not_called()
            target=Mock();layer.draw(target,7500.375);before=target.blit.call_args_list
            layer.draw(Mock(),0);layer.draw(Mock(),16080)
            target=Mock();layer.draw(target,7500.375)
            self.assertEqual(before,target.blit.call_args_list)

    def test_large_tree_roots_hide_the_moving_background(self):
        import pygame as pg
        forest=self.g.bavaria_art.forest
        layer=forest.layers[1]
        for name,x,y,w,h,_ in forest.landmarks:
            if name not in ('old-oak','clearing-beech'):continue
            image=next(im for im,ox,oy in layer.objects if (ox,oy)==(x,y))
            self.assertEqual(y+h,930)
            # Include both sloping ends and the last row of soil. A fade to
            # transparent at either side exposes the more distant forest.
            base=image.subsurface((0,h-46,w,46))
            opaque=pg.mask.from_surface(base,254)
            self.assertEqual(opaque.count(),pg.mask.from_surface(base,0).count())
            span=base.get_bounding_rect()
            self.assertGreater(span.width,w*.75)
            for u in range(span.left,span.right):
                self.assertEqual(opaque.get_at((u,45)),1)
                column=base.subsurface((u,0,1,46)).get_bounding_rect()
                self.assertEqual(opaque.get_at((u,column.top)),1)
                self.assertTrue(all(opaque.get_at((u,j)) for j in range(column.top,46)))
            target=pg.Surface((1920,1080),pg.SRCALPHA)
            camera=max(0,x/layer.ratio)
            layer.draw(target,camera)
            for u in range(max(0,x),x+w,5):
                self.assertEqual(target.get_at((u-layer.offset(camera),924)).a,255)

    def test_forest_banks_are_continuous_and_the_real_river_stays_clear(self):
        import pygame as pg
        from jumpingjack.alpine_forest import ForestLayer
        from jumpingjack.rendering import pixel
        forest=self.g.bavaria_art.forest
        target=pg.Surface((1920,1080),pg.SRCALPHA)
        for layer in forest.layers:
            bank=ForestLayer(forest.terrain[layer.numerator],layer.numerator,layer.river)
            for camera in (0,2500,3500,4155,5000,6000,10720):
                native_camera=camera*1.5;target.fill((0,0,0,0));bank.draw(target,native_camera)
                left=pixel(layer.river[0]-native_camera);right=pixel(layer.river[1]-native_camera)
                for x in range(0,1920,47):
                    self.assertEqual(target.get_at((x,925)).a,255,'Back bank must carry the scenery above the bridge')
                    for y in (940,1000,1079):
                        self.assertEqual(target.get_at((x,y)).a,0 if left<=x<right else 255,
                                         'The river cut follows the actual bridge, independently of scenery parallax')

    def test_forest_draw_never_prepares_images_or_changes_gameplay(self):
        g=self.g;g.start_level(9);g.state='play'
        geometry=[vars(p).copy() for p in g.platforms]
        progress=(g.score,g.lives,g.energy.value)
        with patch('pygame.image.load',side_effect=AssertionError('runtime load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')),\
             patch('pygame.transform.flip',side_effect=AssertionError('runtime flip')),\
             patch('pygame.Surface',side_effect=AssertionError('runtime surface')):
            for camera in (0,3300,4155,5000,10720,4155,0):g.background(camera)
        self.assertEqual(geometry,[vars(p).copy() for p in g.platforms])
        self.assertEqual(progress,(g.score,g.lives,g.energy.value))

    def test_royal_window_landscape_moves_only_behind_glass(self):
        import pygame as pg
        g=self.g;hall=g.bavaria_art.hall_scenery
        self.assertGreater(len(hall.panes),8)
        for image in hall.images:self.assertTrue(any(image is resident for resident in g.bavaria_art.images))
        def render(offset):
            g.native_canvas.begin();g.native_canvas.blit(hall.exterior,(-offset,0))
            g.native_canvas.blit(hall.far,(0,0));return g.native_canvas.capture()
        with patch('pygame.image.load',side_effect=AssertionError('late load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')):
            a,b=render(0),render(180)
            changed=0
            for x in range(0,1920,23):
                for y in range(0,1080,23):
                    alpha=hall.far.get_at((x,y)).a
                    if alpha==255:self.assertEqual(a.get_at((x,y)),b.get_at((x,y)))
                    elif alpha==0:changed+=a.get_at((x,y))!=b.get_at((x,y))
            self.assertGreater(changed,50)
            self.assertEqual(pg.image.tobytes(a,'RGB'),pg.image.tobytes(render(0),'RGB'))
        target=Mock();hall.draw(target,1000)
        self.assertEqual([call.args[1] for call in target.blit.call_args_list],[(-25,0),(-80,0)])
        for x in range(0,hall.far.get_width(),47):
            for y in (0,100,850,930,1079):self.assertEqual(hall.far.get_at((x,y)).a,255)

    def test_horizontal_blade_hazards_render_their_visible_warning(self):
        g=self.g
        for level in (9,10,11):
            g.start_level(level);support=next(p for p in g.platforms if p.spiked)
            with patch.object(g.bavaria_art,'platform'),patch.object(g.spike_sprites,'draw') as blades:
                g.platform(support,support.x)
                blades.assert_called_once_with(g.canvas,support,support.x)

    def test_royal_lights_stay_on_the_wall_and_use_resident_art(self):
        import pygame as pg
        from jumpingjack.royal_hall_lights import SCONCES,WINDOWS
        g=self.g;hall=g.bavaria_art.hall_scenery
        def render(camera,time):
            g.native_canvas.begin()
            hall.lights.draw(g.native_canvas,camera,time)
            return g.native_canvas.capture()
        def pixels(frame,area):return pg.image.tobytes(frame.subsurface(area),'RGB')
        with (patch('pygame.Surface',side_effect=AssertionError('runtime allocation')),
              patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scaling'))):
            for offset in (0,1574):
                a,b=render(offset,0),render(offset,.43)
                for x,y in SCONCES:
                    if 35<x-offset<1885:
                        area=(x-offset-35,y-42,70,50)
                        self.assertNotEqual(pixels(a,area),pixels(b,area))
                for x,_,_ in WINDOWS:
                    if 200<x-offset<1900:
                        area=(x-offset-190,540,160,360)
                        self.assertNotEqual(pixels(a,area),pixels(b,area))
                self.assertEqual(pixels(a,(20,0,1900,1080)),pixels(render(offset+20,0),(0,0,1900,1080)))
                self.assertEqual(pixels(a,(0,930,1920,150)),pixels(b,(0,930,1920,150)))

    def test_royal_lights_follow_interpolation_and_freeze_during_pause(self):
        g=self.g;g.start_level(11);g.state='play'
        g.previous_elapsed=.7;g.elapsed=.75
        lights=g.bavaria_art.hall_scenery.lights
        with patch.object(lights,'draw',wraps=lights.draw) as draw:
            g.draw(.5,present=False)
            self.assertAlmostEqual(draw.call_args.args[-1],.725)
            g.state='pause'
            with patch.object(g,'close'),patch.object(g.pacer,'wait'):g.run(frames=2)
            self.assertEqual(draw.call_args.args[-1],.75)

    def test_bavarian_tower_light_time_follows_interpolation_and_pause(self):
        g=self.g;g.start_level(12);g.state='play'
        g.previous_elapsed=.7;g.elapsed=.75
        windows=g.bavaria_art.tower_windows
        with patch.object(windows,'draw_wall',wraps=windows.draw_wall) as draw:
            g.draw(.5,present=False)
            self.assertAlmostEqual(draw.call_args.args[-1],.725)
            g.state='pause'
            with patch.object(g,'close'),patch.object(g.pacer,'wait'):g.run(frames=2)
            self.assertEqual(draw.call_args.args[-1],.75)

    def test_bridge_water_uses_interpolated_level_time_and_freezes_during_pause(self):
        g=self.g;g.start_level(9);g.state='play'
        g.hero=Hero(4600,620);g.hero.grounded=True;g.cam=g.prev_cam=4000
        g.previous_elapsed=.7;g.elapsed=.75
        with patch.object(g.bavaria_art,'water',wraps=g.bavaria_art.water) as water:
            g.draw(.5,present=False)
            self.assertAlmostEqual(water.call_args.args[-1],.725)
            g.state='pause';before=g.elapsed
            # The real frame loop owns pause scheduling; update() is a physics step.
            with patch.object(g,'close'),patch.object(g.pacer,'wait'):
                g.run(frames=2)
            self.assertEqual(g.elapsed,before)
            self.assertEqual(water.call_args.args[-1],before)

    def test_knight_has_all_motion_phases_and_separate_resident_art(self):
        g=self.g
        self.assertIsNot(g.knight_sprites.atlas,g.hoplite_sprites.atlas)
        self.assertEqual({name:len(poses) for name,poses in g.knight_sprites.clips.items()},
                         dict(walk=16,run=16,turn=8,attack=8,death=12))
        for poses in g.knight_sprites.clips.values():
            for pose in poses:
                self.assertTrue(pose.atlas.subsurface(pose.areas[0]).get_bounding_rect(min_alpha=64).w)
