import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from pathlib import Path
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.main import Platform,level
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas
from jumpingjack.tower_art import VerticalCanvas
from jumpingjack.new_york_art import NewYorkArt
from jumpingjack.spikes import teeth,tooth_spans,SPIKE_PITCH,upward_contact,COLLISION_ALPHA


class CitySpikeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        assets=Path(__file__).resolve().parents[1]/'assets'
        cls.art=NewYorkArt.load(assets)
        source=pg.image.load(str(assets/'platform-spike-v1.png')).convert_alpha()
        cls.tooth=source.subsurface(source.get_bounding_rect(min_alpha=32)).copy()
    @classmethod
    def tearDownClass(cls):pg.quit()

    def test_actual_hazards_have_centered_fewer_blades_matching_collisions(self):
        city=self.art.platforms;count=0
        for number in range(13,17):
            for p in level(number)[0]:
                if not p.spiked:continue
                count+=1
                composite=city.spiked_atlas.subsurface(city.spiked_areas[p.kind,p.w])
                spans=list(teeth(p))
                self.assertEqual(len(spans),max(1,int(p.w/SPIKE_PITCH)-2))
                self.assertEqual(len(spans),len(list(tooth_spans(p.w)))-1)
                self.assertAlmostEqual(spans[0][0]-p.x,p.x+p.w-spans[-1][1])
                for left,right in spans:
                    a=round((left-p.x)*1.5);b=round((right-p.x)*1.5)
                    original=pg.transform.smoothscale(self.tooth,(b-a,39))
                    self.assertEqual(pg.image.tobytes(composite.subsurface((a,56,b-a,31)),'RGBA'),
                                     pg.image.tobytes(original.subsurface((0,8,b-a,31)),'RGBA'))
                    center=(a+b)//2
                    for y in range(city.attachments[p.kind,p.w]+3,57):
                        self.assertGreaterEqual(composite.get_at((center,y)).a,32,(number,p.kind,p.w,center,y))
                    edge=upward_contact(p,(left+right)/2,p.y+p.h+30,p.y+p.h+24)
                    self.assertIsNotNone(edge)
                    self.assertTrue(p.y+p.h+24<=edge<=p.y+p.h+26)
        self.assertGreater(count,10)

    def test_collision_matches_the_visible_opaque_contour_and_empty_margins(self):
        city=self.art.platforms
        for kind in ('city_steel','city_stone','city_maintenance'):
            for width in (120,180,240,300,360):
                p=Platform(200,300,width,32,spiked=True,kind=kind)
                image=city.spiked_atlas.subsurface(city.spiked_areas[kind,width])
                for offset in range(-20,width+21,11):
                    hx=p.x+offset;pixels=[]
                    for x in range(image.get_width()):
                        if p.x+x/1.5>=hx+15 or p.x+(x+1)/1.5<=hx-15:continue
                        pixels.extend(y+1 for y in range(48,87) if image.get_at((x,y)).a>=COLLISION_ALPHA)
                    edge=upward_contact(p,hx,p.y+62,p.y+32)
                    expected=p.y+max(pixels)/1.5 if pixels else None
                    self.assertEqual(edge,expected,(kind,width,offset))

    def test_hazard_density_increases_across_new_york_and_preserves_balconies(self):
        counts=[sum(p.spiked for p in level(i)[0]) for i in range(13,17)]
        self.assertEqual(counts,[5,7,9,18])
        from jumpingjack.new_york_tower import BRANCHES
        for x,y,w,row in BRANCHES:
            p=next(p for p in level(16)[0] if p.x==x and p.y==y and p.w==w)
            if row in (21,53,81):self.assertFalse(p.spiked)

    def test_stone_platform_has_no_detached_slivers_beside_the_main_body(self):
        city=self.art.platforms
        image=city.atlas.subsurface(city.areas['city_stone',360])
        components=pg.mask.from_surface(image,100).get_bounding_rects()
        body=max(components,key=lambda r:r.w*r.h)
        self.assertLessEqual(body.left,1)
        self.assertGreaterEqual(body.right,image.get_width()-1)
        for component in components:
            if component.w>=2 and component.h>=6:self.assertTrue(body.contains(component),component)

    def test_drawing_in_both_scrolling_directions_uses_resident_composite(self):
        city=self.art.platforms
        self.assertTrue(any(image is city.spiked_atlas for image in self.art.images))
        native=NativeCanvas();native.begin()
        p=Platform(200,300,240,32,spiked=True,kind='city_maintenance')
        with patch('pygame.image.load',side_effect=AssertionError('runtime load')),\
             patch('pygame.transform.smoothscale',side_effect=AssertionError('runtime scale')),\
             patch('pygame.Surface',side_effect=AssertionError('runtime surface')),\
             patch.object(native,'blit',wraps=native.blit) as blit:
            city.draw(DesignCanvas(native),p,100)
            city.draw(VerticalCanvas(native,100),p,0)
            upward_contact(p,p.x+p.w/2,p.y+62,p.y+32)
            self.assertEqual(blit.call_count,2)
            self.assertTrue(all(call.args[0] is city.spiked_atlas for call in blit.call_args_list))
        self.assertEqual((p.y,p.h),(300,32))
