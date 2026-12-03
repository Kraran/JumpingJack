import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import Mock,patch
import pygame as pg
from jumpingjack.main import Hero,Platform,ROOT
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas
from jumpingjack.solar import SolarRay
from jumpingjack.plasma_fx import PlasmaEffect
from jumpingjack.solar_impact import SolarImpact,FRAMES,FPS,SIZE,ORIGIN,COLUMNS
from jumpingjack.tower_art import VerticalCanvas


class SolarImpactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.fx=PlasmaEffect.load(ROOT/'assets');cls.impact=SolarImpact.load()
    @classmethod
    def tearDownClass(cls):pg.quit()

    def test_surface_point_follows_both_faces_and_grazing_edges(self):
        ray=SolarRay(self.fx);hero=Hero(500,620)
        for facing,p,expected in ((1,Platform(800,550,80,100),(800,566)),
                                  (-1,Platform(200,550,80,100),(280,566)),
                                  (1,Platform(800,574,80,32),(800,574))):
            ray.facing=facing;geometry=ray.geometry(hero,[p])
            self.assertEqual(ray.impact_point([p],*geometry),expected)
        self.assertIsNone(ray.impact_point([],*ray.geometry(hero,[])))

    def test_impact_begins_only_when_front_arrives_and_free_shots_never_spark(self):
        ray=SolarRay(self.fx);hero=Hero(500,620);wall=Platform(1100,500,60,120)
        ray.powered=True;ray.impact=Mock();canvas=DesignCanvas(Mock())
        for time in (.14,.17):
            ray.visual_elapsed=ray.previous_visual_elapsed=time
            ray.draw(canvas,hero,[wall]);ray.impact.draw.assert_not_called()
        ray.visual_elapsed=ray.previous_visual_elapsed=.23
        ray.draw(canvas,hero,[wall]);self.assertEqual(ray.impact.draw.call_count,1)
        ray.impact.reset_mock();ray.draw(canvas,hero,[]);ray.impact.draw.assert_not_called()

    def test_contact_pixel_is_bright_and_sparks_rebound_on_both_sides(self):
        for face in (1,-1):
            native=NativeCanvas();native.surface.fill((0,0,0));canvas=DesignCanvas(native)
            self.impact.draw(canvas,640,360,.10,face)
            image=native.capture();point=image.get_at((960,540))
            self.assertGreater(point.r,180);self.assertGreater(point.g,120)
            # Keep the main rebound and a smaller foreground shower over the solid.
            incoming=pg.Rect(720 if face>0 else 1020,380,180,320)
            outgoing=pg.Rect(1020 if face>0 else 720,380,180,320)
            def bright(rect,image=image):return sum(image.get_at((x,y)).r>80 for x in range(rect.left,rect.right) for y in range(rect.top,rect.bottom))
            self.assertGreater(bright(incoming),20)
            foreground=pg.Rect(990 if face>0 else 900,380,30,320)
            self.assertGreater(bright(foreground),10)
            # Surface arcs extend farther over the stone than the young sparks.
            self.assertGreater(bright(outgoing),20)

    def test_all_frames_use_preloaded_images_and_vertical_camera_translation(self):
        native=Mock();canvas=DesignCanvas(native)
        with patch('pygame.Surface',side_effect=AssertionError('runtime surface')),\
             patch('pygame.image.load',side_effect=AssertionError('runtime image')),\
             patch('pygame.transform.flip',side_effect=AssertionError('runtime mirror')):
            for i in range(FRAMES):self.impact.draw(canvas,640,360,i/FPS,1)
            self.assertEqual(native.blit.call_count,FRAMES)
            native.reset_mock();self.impact.draw(VerticalCanvas(native,100),640,360,.05,-1)
            self.assertEqual(native.blit.call_args.args[1][1],540-ORIGIN[1]-150)
        self.assertTrue(all(max(image.get_size())<=4096 for image in self.impact.images))
        # A transparent margin on every frame prevents another straight cut
        # at the texture boundary, including the new foreground projection.
        for frame in range(FRAMES):
            area=pg.Rect(frame%COLUMNS*SIZE[0],frame//COLUMNS*SIZE[1],*SIZE)
            bounds=self.impact.images[0].subsurface(area).get_bounding_rect(min_alpha=2)
            if bounds.w:
                self.assertGreater(bounds.left,0);self.assertLess(bounds.right,SIZE[0])
                self.assertGreater(bounds.top,0);self.assertLess(bounds.bottom,SIZE[1])

    def test_no_damage_extension_or_changes_to_afterglow_geometry(self):
        ray=SolarRay(self.fx);hero=Hero(500,620);wall=Platform(800,500,80,120)
        before=ray.bounds(hero,[wall]);ray.update(.23,hero,True)
        ray.draw(DesignCanvas(Mock()),hero,[wall])
        self.assertEqual(ray.bounds(hero,[wall]),before)
        self.assertEqual(before.right,800)
        ray.reset();self.assertIsNone(ray.visual_elapsed)
