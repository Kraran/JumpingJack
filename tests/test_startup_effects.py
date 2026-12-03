import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import math
from pathlib import Path
import unittest
import pygame as pg
from jumpingjack.fire_death import flame_patterns,flame_field
from jumpingjack.hero_death import smooth
from jumpingjack.solar_gauge import SolarGauge,FRAMES
from jumpingjack.castle_approach_art import CastleApproach


class StartupEffectEquivalenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
    @classmethod
    def tearDownClass(cls):pg.quit()

    def test_optimized_bank_keeps_original_rgba_pixels(self):
        art=CastleApproach.__new__(CastleApproach)
        art.backing=pg.Surface((720,180)).convert();art.backing.fill((89,112,74))
        for soft in (False,True):
            expected=pg.Surface((101,90),pg.SRCALPHA).convert_alpha();expected.blit(art.backing,(0,0))
            mask=pg.Surface((101,90),pg.SRCALPHA);mask.fill((255,255,255,255))
            for x in range(101):
                phase=(x+123)*math.tau/8640
                top=16+8*math.sin(phase*5)+6*math.sin(phase*11)+3*math.sin(phase*23)
                for y in range(math.ceil(top)+16):
                    mask.set_at((x,y),(255,255,255,round(255*max(0.,min(1.,(y-top)/16)))))
                if soft:
                    pg.draw.line(mask,(255,255,255,round(255*min(1.,x/32,(100-x)/32))),
                                 (x,math.ceil(top)+16),(x,89))
            expected.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
            self.assertEqual(pg.image.tobytes(art.bank(101,90,123,soft),'RGBA'),pg.image.tobytes(expected,'RGBA'))

    def test_optimized_rock_footing_keeps_original_rgba_pixels(self):
        art=CastleApproach.__new__(CastleApproach)
        art.backing=pg.Surface((720,180)).convert()
        for y in range(180):pg.draw.line(art.backing,(y,71,133),(0,y),(719,y))
        prop=pg.Surface((80,100),pg.SRCALPHA)
        pg.draw.polygon(prop,(100,100,100,255),[(10,30),(60,10),(79,75),(40,99),(0,80)])
        expected=pg.Surface((80,130),pg.SRCALPHA).convert_alpha();bounds=pg.mask.from_surface(prop,180)
        for x in range(80):
            bottom=next((y for y in range(99,65,-1) if bounds.get_at((x,y))),None)
            if bottom is None:continue
            for y in range(max(0,bottom-10),130):
                c=art.backing.get_at((x%720,y%180))
                expected.set_at((x,y),(c.r,c.g,c.b,round(255*min(1.,(y-bottom+10)/8))))
        self.assertEqual(pg.image.tobytes(art.rock_footing(prop,130),'RGBA'),pg.image.tobytes(expected,'RGBA'))

    def test_prepared_flame_field_is_pixel_identical_to_original_calculation(self):
        density=[[(math.sin(x*.35+y*.21)+1)/2 if 18<x<39 and 17<y<43 else 0. for y in range(48)] for x in range(56)]
        for phase,pattern in enumerate(flame_patterns()):
            expected=pg.Surface((56,48),pg.SRCALPHA);time=phase/8*math.tau
            for x in range(56):
                for y in range(48):
                    heat=density[x][y]
                    for rise in range(1,15):
                        sx=x+round(math.sin(y*.5+time*2+rise*.4)*rise*.22);sy=y+rise
                        if 0<=sx<56 and sy<48:
                            height=10+4*math.sin(x*.53+time*2)
                            heat=max(heat,density[sx][sy]*max(0.,1-rise/height))
                    if heat<.015:continue
                    noise=(math.sin(x*.67-y*.34+time*2)+math.sin(x*.27+y*.61-time*3)+math.sin(x*1.13+y*.18+time))/3
                    core=max(0.,min(1.,.52+noise*.48))
                    expected.set_at((x,y),(255,round(65+175*core),round(10+95*core**3),round(smooth((heat-(.20+noise*.18))*2.5)*(115+80*core))))
            self.assertEqual(pg.image.tobytes(flame_field(density,pattern),'RGBA'),pg.image.tobytes(expected,'RGBA'))

    def test_gauge_palette_matches_original_colours_within_one_channel_step(self):
        gauge=SolarGauge.load(Path(__file__).resolve().parents[1]/'assets');w,h=gauge.window.size
        for frame in (0,7,31,65,95):
            phase=math.tau*frame/FRAMES
            for x in range(0,w,11):
                centers=[h*(.5+.25*math.sin(x/w*math.tau*(1.5+j*.6)-phase*(j+1)+j*1.8)) for j in range(3)]
                for y in range(h):
                    power=min(1.,.12+sum(.48*math.exp(-abs(y-center)/1.4) for center in centers))
                    for low in (False,True):
                        expected=((205+round(50*power),36+round(110*power),5+round(28*power)) if low else (170+round(85*power),74+round(158*power),10+round(111*power)))
                        actual=gauge.plasma[int(low)].get_at((frame%8*w+x,frame//8*h+y))
                        self.assertTrue(all(abs(a-b)<=1 for a,b in zip(actual[:3],expected)),(frame,x,y,low,actual,expected))
