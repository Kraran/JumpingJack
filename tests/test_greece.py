import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json
import unittest
from unittest.mock import patch
from unittest.mock import Mock
import pygame as pg

from jumpingjack.main import Game, Hero, STEP
from jumpingjack.greece_levels import LEVELS, HUD_LABELS
from jumpingjack.savegame import capture, restore, validate
from jumpingjack.localization import CODES, translate
from jumpingjack.campaign import LAST_LEVEL
from jumpingjack.scorpion import LaserBolt


class GreeceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=Game(True)
    @classmethod
    def tearDownClass(cls):cls.g.close()

    def setUp(self):self.g.new_game();self.g.settings.language='fr'

    def test_acropolis_sky_route_is_reachable_without_glide_and_clears_screen(self):
        from jumpingjack.main import Platform
        from tools.audit_balance import jump_windows
        from jumpingjack.greece_levels import ACROPOLIS_SKY_LEDGES
        config=LEVELS[8];platforms,gems=config.build(Platform)
        self.assertEqual(len(gems),84)
        source=next(p for p in platforms if p.x==9760 and p.y==150)
        for x,y,width in ACROPOLIS_SKY_LEDGES:
            target=next(p for p in platforms if (p.x,p.y,p.w)==(x,y,width))
            self.assertTrue(jump_windows(platforms,source,target,8)['valid'])
            source=target
        hero=Hero(source.x+source.w/2,source.y);hero.grounded=True;minimum=hero.y
        for tick in range(150):
            hero.update(STEP,0,False,tick==0,platforms,allow_glide=False)
            minimum=min(minimum,hero.y)
        screen_top=config.floor_height(source.x+source.w/2)-620
        self.assertLess(minimum,screen_top-10)
        a=next(p for p in platforms if p.x==10100 and p.y==295)
        b=next(p for p in platforms if p.x==10560 and p.y==295)
        self.assertGreater(jump_windows(platforms,a,b,8)['window'],80)

    def test_acropolis_sky_platform_support_roundtrips_in_current_saves(self):
        g=self.g;g.start_level(8);g.state='play';g.invuln=99
        g.hero=Hero(10560,0);g.hero.grounded=True;g.taken={0,42,83}
        g.update(STEP,0,False,False)
        self.assertEqual(g.hero.y,0);self.assertTrue(g.hero.grounded)
        data=capture(g);validate(data);restore(g,data)
        self.assertEqual(g.taken,{0,42,83});self.assertTrue(g.hero.grounded)
        self.assertEqual(g.hero.y,0)

    def test_olive_variants_cycle_by_world_position_and_are_preloaded(self):
        art=self.g.greece_art;layer=art.coast.layers[-1]
        self.assertEqual(len(layer.images),3)
        for image in layer.images:self.assertTrue(any(image is resident for resident in art.images))
        for tile in (0,1,2,3,2,1,0,-1):
            target=Mock();target.get_width.return_value=1920
            layer.draw(target,tile*layer.image.get_width()*25/12)
            self.assertIs(target.blit.call_args_list[0].args[0],layer.images[tile%3])
        self.assertTrue(all(art.variants[i][-1] is not layer for i in (5,6,8)))
        self.assertIsNot(art.variants[7][-1],layer)

    def test_olive_variants_preserve_ground_statues_and_ruins(self):
        layer=self.g.greece_art.coast.layers[-1];original=layer.images[0]
        for image in layer.images[1:]:
            for area in ((925,0,2315,1080),(0,950,925,130)):
                self.assertEqual(pg.image.tobytes(image.subsurface(area),'RGBA'),
                                 pg.image.tobytes(original.subsurface(area),'RGBA'))
            self.assertNotEqual(pg.image.tobytes(image.subsurface((0,200,925,700)),'RGBA'),
                                pg.image.tobytes(original.subsurface((0,200,925,700)),'RGBA'))

    def test_four_deities_are_preloaded_and_combine_with_all_three_trees(self):
        art=self.g.greece_art;layer=art.coast.layers[-1]
        self.assertEqual(len(layer.statues),4);pairs=set()
        for image,_ in layer.statues:self.assertTrue(any(image is resident for resident in art.images))
        for tile in range(12):
            target=Mock();target.get_width.return_value=3240
            layer.draw(target,tile*3240*25/12)
            calls=target.blit.call_args_list
            self.assertIs(calls[0].args[0],layer.images[tile%3])
            self.assertIs(calls[1].args[0],layer.statues[tile%4][0])
            pairs.add((id(calls[0].args[0]),id(calls[1].args[0])))
        self.assertEqual(len(pairs),12)
        for statue,position in layer.statues[1:]:
            self.assertEqual(position[1]+statue.get_height(),910)
            self.assertGreaterEqual(position[0],1580)
            self.assertLessEqual(position[0]+statue.get_width(),2340)

    def test_greek_landmarks_are_unique_and_resident(self):
        art=self.g.greece_art
        expected={5:{'coast-ruins','coast-pavilion','olive-wind','poseidon'},
                  6:{'procession-stoa','votive-exedra','athena','olive-broad','zeus'},
                  8:{'propylaea','victory-terrace','apollo','athena-sanctuary'}}
        for level,names in expected.items():
            landmarks=art.scenery.landmarks[level]
            self.assertEqual({name for name,*_ in landmarks},names)
            self.assertEqual(len(landmarks),len(names))
            for layer in art.variants[level][1:]:
                for image,_x,y in layer.objects:
                    self.assertTrue(any(image is resident for resident in art.images))
                    self.assertGreaterEqual(y,0)
                    self.assertGreaterEqual(y+image.get_height(),950)

    def test_soil_covers_all_outdoor_greek_pits_on_each_depth_plane(self):
        art=self.g.greece_art
        for level in (5,6,8):
            end=round((LEVELS[level].LENGTH-1280)*1.5)
            for layer in art.variants[level][1:]:
                ground=pg.Surface((1920,1080),pg.SRCALPHA)
                for camera in (*range(0,end,311),end):
                    ground.fill((0,0,0,0))
                    offset=layer.offset(camera)
                    for image,x,y in art.scenery.terrain[layer.numerator]:
                        ground.blit(image,(x-offset,y))
                    # Check the whole pit depth, tile joins and exact final camera.
                    for x in range(0,1920,31):
                        for y in (950,1000,1079):self.assertEqual(ground.get_at((x,y)).a,255)

    def test_outdoor_pan_is_reversible_and_never_repeats_landmarks(self):
        art=self.g.greece_art
        for level in (5,6,8):
            for layer in art.variants[level][1:]:
                target=Mock();layer.draw(target,3000.375)
                first=target.blit.call_args_list
                layer.draw(Mock(),0);layer.draw(Mock(),17000)
                target=Mock();layer.draw(target,3000.375)
                self.assertEqual(first,target.blit.call_args_list)
                target=Mock();layer.draw(target,1000000)
                target.blit.assert_not_called()

    def test_gallery_rooms_are_unique_resident_and_cover_every_camera(self):
        art=self.g.greece_art;gallery=art.gallery_scenery
        self.assertEqual([name for name,_ in gallery.rooms],['vestibule','offerings','muses','helios'])
        rooms=art.variants[7][1]
        self.assertEqual(len({id(image) for image,_,_ in rooms.objects}),4)
        for layer in art.variants[7][1:]:
            for image,_,_ in layer.objects:self.assertTrue(any(image is resident for resident in art.images))
        target=pg.Surface((1920,1080),pg.SRCALPHA)
        for camera in (*range(0,19680,317),19680):
            target.fill((0,0,0,0));rooms.draw(target,camera)
            for x in range(0,1920,41):
                for y in (0,450,929,1079):self.assertEqual(target.get_at((x,y)).a,255)
        target=Mock();rooms.draw(target,1000000);target.blit.assert_not_called()
        target=Mock();rooms.draw(target,6200.375);before=target.blit.call_args_list
        rooms.draw(Mock(),0);target=Mock();rooms.draw(target,6200.375)
        self.assertEqual(before,target.blit.call_args_list)

    def test_gallery_near_foundation_remains_solid_through_pits(self):
        gallery=self.g.greece_art.gallery_scenery
        target=pg.Surface((1920,1080),pg.SRCALPHA)
        layer=self.g.greece_art.variants[7][-1]
        self.assertEqual(len(layer.objects),len(gallery.foundation)+1,'Only one entrance column')
        for camera in (0,4900,9800,14700,19680):
            target.fill((0,0,0,0));layer.draw(target,camera)
            for x in range(0,1920,31):
                for y in (930,980,1079):self.assertEqual(target.get_at((x,y)).a,255)

    def test_sea_moves_only_water_and_loops_without_changing_terrain(self):
        from jumpingjack.greek_sea import TOP,HEIGHT,PERIOD
        g=self.g;art=g.greece_art
        def render(time,level=5):
            g.native_canvas.begin()
            # Isolate water motion from the independently animated sky birds.
            with patch.object(art.sky_birds[level],'draw'):art.background(g.canvas,4300,level,time=time)
            return g.native_canvas.capture()
        before=render(0);after=render(1.17)
        self.assertNotEqual(pg.image.tobytes(before,'RGB'),pg.image.tobytes(after,'RGB'))
        for area in ((0,0,1920,TOP),(0,TOP+HEIGHT,1920,1080-TOP-HEIGHT)):
            self.assertEqual(pg.image.tobytes(before.subsurface(area),'RGB'),
                             pg.image.tobytes(after.subsurface(area),'RGB'))
        self.assertEqual(pg.image.tobytes(before,'RGB'),pg.image.tobytes(render(PERIOD),'RGB'))
        for level in (6,8):
            self.assertEqual(pg.image.tobytes(render(0,level),'RGB'),pg.image.tobytes(render(1.17,level),'RGB'))
        self.assertTrue(any(art.sea.atlas is image for image in art.images))
        self.assertTrue(art.sea.atlas.get_flags()&pg.SRCALPHA,'GPU crossfade needs an alpha-format atlas')

    def test_athena_sanctuary_preserves_proportions_and_terrace_contact(self):
        from jumpingjack.main import ROOT
        art=self.g.greece_art
        source=pg.image.load(ROOT/'assets/greece-outdoors/athena-sanctuary-v1.png')
        bounds=source.get_bounding_rect(min_alpha=32)
        width,height=art.sanctuary.get_size()
        self.assertEqual(height,500)
        self.assertAlmostEqual(width/height,bounds.w/bounds.h,delta=1/height)
        ensemble=art.scenery.sanctuary_image
        self.assertTrue(any(ensemble is image for image in art.images))
        # A continuous opaque deck must support the complete temple footprint.
        left=(ensemble.get_width()-width)//2
        for x in range(left,left+width,17):
            self.assertGreaterEqual(ensemble.get_at((x,art.sanctuary_baseline)).a,240)
        positions=[]
        for camera,camera_y in ((13120,0),(13120,-120),(13120,-240),(13120,-400),(13020,-240)):
            canvas=Mock();art.background(canvas,camera,8,camera_y)
            positions.append(next(call.args[1] for call in canvas.native.blit.call_args_list if call.args[0] is ensemble))
        self.assertEqual(positions[:4],[positions[0]]*4,'Jumping must not detach the temple from its terrace')
        self.assertEqual(positions[-1][0]-positions[0][0],36,'Sanctuary belongs to the .24 scenery plane')

    def test_gallery_sunlight_loops_and_uses_gameplay_time_without_late_preparation(self):
        from jumpingjack.gallery_sunlight import PERIOD
        g=self.g;sun=g.greece_art.gallery_scenery.sunlight
        for image in sun.images:self.assertTrue(any(image is resident for resident in g.greece_art.images))
        def render(time):
            g.native_canvas.begin();g.greece_art.background(g.canvas,13120,7,time=time)
            return pg.image.tobytes(g.native_canvas.capture(),'RGB')
        with patch('pygame.image.load',side_effect=AssertionError('late image load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('late transform')):
            before=render(0)
            self.assertNotEqual(before,render(2))
            self.assertEqual(before,render(PERIOD))
            g.start_level(7);g.previous_elapsed=3.;g.elapsed=3.25;g.render_alpha=.5
            with patch.object(sun,'draw',wraps=sun.draw) as draw:
                for state in ('play','pause'):
                    g.state=state;g.background(13120)
                    self.assertEqual(draw.call_args.args[-1],3.125)

    def test_sea_uses_interpolated_gameplay_time_without_late_preparation(self):
        g=self.g;g.start_level(5);g.state='play';g.previous_elapsed=3.;g.elapsed=3.25
        g.render_alpha=.5;g.time=999.
        with patch.object(g.greece_art.sea,'draw',wraps=g.greece_art.sea.draw) as draw,\
             patch('pygame.image.load',side_effect=AssertionError('late image load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('late smoothscale')),\
             patch('pygame.transform.scale',side_effect=AssertionError('late scale')):
            for state in ('play','pause'):
                g.state=state;g.background(4300)
                self.assertEqual(draw.call_args.args[-1],3.125)

    def test_campaign_preserves_energy_lives_score_and_medals_through_world_boundary(self):
        g=self.g;g.start_level(4);g.enter_sobek();g.lives=2;g.energy.value=17;g.score=1234
        g.medallions.collect(4)
        for target in range(5,9):
            g.state='win';g.continue_or_restart()
            if target==5:
                self.assertEqual(g.state,'travel');g.finish_world_journey()
            self.assertEqual((g.level_id,g.state,g.lives,g.energy.value,g.score),(target,'play',2,17,1234))
            self.assertEqual(g.medallions.claimed_levels,{4})
        g.enter_sobek();g.state='win';g.continue_or_restart()
        self.assertEqual(g.state,'travel');g.finish_world_journey()
        self.assertEqual((g.level_id,g.lives,g.score),(9,2,1234))

    def test_all_greek_saves_round_trip_state_enemies_and_drop_references(self):
        g=self.g
        for level_id in LEVELS:
            with self.subTest(level=level_id):
                g.start_level(level_id);g.state='play';g.score=1230;g.level_score=20
                g.energy.value=41;g.taken={0,2};g.dead_beetles={0}
                g.medallions.claimed_levels=set(range(1,level_id+1));g.medallions.count=2
                g.obelisks[0].active=True;g.check_index=1
                g.checkpoint=(g.obelisks[0].x-60,g.obelisks[0].y)
                support=next(p for p in g.platforms if not p.ground)
                g.hero=Hero(support.x+support.w/2,support.y);g.hero.grounded=True
                g.hero.update(STEP,0,True,True,g.platforms,drop=True)
                if g.scorpions:
                    g.laser_bolts=[LaserBolt(1000.,500.,660.,-10.)]
                    g.scorpions[0].ignite()
                expected=json.loads(json.dumps(capture(g)))
                g.new_game();restore(g,expected)
                self.assertEqual(json.loads(json.dumps(capture(g))),expected)
                self.assertIsNot(g.hero.drop_support,support)
                self.assertIn(g.hero.drop_support,g.platforms)
                g.state='play';g.draw(.5,present=False)
                g.update(STEP,0,False,False)
                self.assertIn(0,g.dead_beetles)

    def test_codes_and_actual_greek_victory_bonus(self):
        g=self.g
        for level_id in LEVELS:
            g.enter_menu('title')
            self.assertTrue(g.menu.feed_code(f'LV{level_id:02}',g.time))
            self.assertEqual(g.menu.code_level,level_id)
            g.start_level(level_id);g.state='play'
            g.hero=Hero(g.world_length+96,LEVELS[level_id].FLOORS[-1][2]);g.hero.grounded=True
            g.update(STEP,0,False,False)
            if level_id==8:
                self.assertEqual(g.state,'win');self.assertIsNone(g.sobek)
                g.continue_or_restart();self.assertEqual(g.state,'play')
                self.assertEqual(g.sobek.save_key,'ares')
                g.sobek.hp=0;g.sobek.state='done';g.sobek.timer=3.
                g.update(STEP,0,False,False)
            self.assertEqual(g.state,'win')
            self.assertEqual(g.score,level_id*1000+300)
            g.complete_level();self.assertEqual(g.score,level_id*1000+300)
            with patch.object(g,'text',wraps=g.text) as text:g.draw(1,present=False)
            calls=[call.args[0] for call in text.call_args_list]
            self.assertIn('Continuer',calls);self.assertIn('Sauvegarder',calls)
            g.new_game()

    def test_new_titles_translate_and_keep_the_level_numbers(self):
        for language in CODES:
            for level_id,label in HUD_LABELS.items():
                result=translate(label,language)
                self.assertIn(f'{level_id:02}',result)
                if language!='fr':self.assertNotEqual(result,label)

    def test_last_terrace_checkpoint_respawn_and_invalid_inventory(self):
        g=self.g;g.start_level(8);g.state='play'
        point=g.obelisks[-1];g.hero=Hero(point.x,point.y);g.hero.grounded=True
        g.invuln=100;g.update(STEP,0,False,False)
        self.assertEqual(g.checkpoint,(point.x-60,point.y))
        g.respawn_hero();self.assertEqual((g.hero.x,g.hero.y),g.checkpoint)
        self.assertEqual(g.cam_y,point.y-620)
        snapshot=json.loads(json.dumps(capture(g)));restore(g,snapshot)
        self.assertEqual(json.loads(json.dumps(capture(g))),snapshot)
        g.state='play';g.draw(.5,present=False)
        data=capture(g);data['medallions']['claimed']=[LAST_LEVEL+1]
        with self.assertRaises(ValueError):validate(data)
        data=capture(g);data['level']=LAST_LEVEL+1
        with self.assertRaises(ValueError):validate(data)


if __name__=='__main__':unittest.main()
