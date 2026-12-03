import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import json,hashlib,unittest
from pathlib import Path
import pygame as pg
from jumpingjack.ares import Ares,sword_fire_frame
from jumpingjack.ares_art import AresArt
from jumpingjack.ares_animation import head_target,head_index
from jumpingjack.sobek_shield import frame_key
from jumpingjack.main import Hero
from tools.export_ares_approved_reference import reference_geometry,reference_pixels

ROOT=Path(__file__).resolve().parents[1]

class ApprovedAresAnimation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.init();pg.display.set_mode((1,1))
        cls.art=AresArt(ROOT/'assets')
        cls.reference=json.loads((ROOT/'assets/ares-animation/approved-reference.json').read_text(encoding='utf-8'))
        cls.gap=json.loads((ROOT/'assets/ares-animation/shield-gap-fix.json').read_text(encoding='utf-8'))

    def test_906_approved_poses_match_outside_the_repaired_strip(self):
        surface=pg.Surface((520,500),pg.SRCALPHA)
        class Native:
            def blit(self,image,dest,area=None):return surface.blit(image,pg.Rect(dest).move(-1090,-345),area)
        class Canvas:native=Native()
        for expected in self.reference['poses']:
            with self.subTest(pose=expected['setup']):
                boss=Ares();vars(boss).update(expected['setup'])
                key=frame_key(boss);self.assertEqual(key,expected['key'])
                self.assertEqual(sword_fire_frame(boss),expected['fire'])
                frame=boss.geometry()['frames'][key]
                repaired=key in self.gap['changed_frames']
                digest=reference_geometry(frame,repaired)
                self.assertEqual(digest,expected['geometry_without_gap' if repaired else 'geometry'])
                surface.fill((0,0,0,0));self.art.draw(Canvas(),boss,1)
                self.assertEqual(reference_pixels(surface,repaired),expected['pixels_without_gap' if repaired else 'pixels'])

    def test_resources_match_the_approved_inputs_and_recorded_repair(self):
        root=ROOT/'assets/ares-animation';report=json.loads((root/'import-report.json').read_text())
        for name,expected in report['files'].items():
            digest=self.gap['after'].get(name,expected['sha256'])
            self.assertEqual(hashlib.sha256((root/name).read_bytes()).hexdigest(),digest)

    def test_gap_repair_changes_only_the_armour_strip_and_keeps_metal_geometry(self):
        import numpy as np
        from PIL import Image
        root=ROOT/'assets/ares-animation'
        after=Image.open(root/'guard-atlas.png').convert('RGBA')
        new=json.loads((root/'guard-geometry.json').read_text())
        rx,ry,rw,rh=self.gap['roi']
        for key,f in new['frames'].items():
            x,y,w,h=f['area'];cell=after.crop((x,y,x+w,y+h));b=np.asarray(cell)
            masked=cell.copy();masked.paste((0,0,0,0),(rx,ry,rx+rw,ry+rh))
            expected=self.gap['baseline'][key]
            self.assertEqual(hashlib.sha256(masked.tobytes()).hexdigest(),expected['pixels_without_gap'])
            self.assertEqual(reference_geometry(f,True),expected['geometry_without_gap'])
            if key.endswith('-36'):
                # The actual seam below the rim must be opaque in every posture.
                self.assertGreaterEqual(int(b[271:275,183:207,3].min()),245)

    def test_current_save_schema_is_unchanged_and_head_is_cosmetic(self):
        saved=self.reference['save_document'];boss=Ares.from_document(saved)
        self.assertEqual(boss.document(),saved)
        boss._head_pitch=8.;boss._head_previous=7.
        self.assertEqual(boss.document(),saved)
        restored=Ares.from_document(boss.document())
        self.assertEqual(restored._head_pitch,0.)

    def test_floor_platforms_and_behind_have_the_approved_targets(self):
        boss=Ares();boss.state='idle'
        targets=[head_target(boss,Hero(150,y)) for y in (245,385,525,650)]
        self.assertEqual((targets[0],targets[-1]),(0,8))
        self.assertTrue(all(a<b for a,b in zip(targets,targets[1:])))
        self.assertEqual(head_target(boss,Hero(1100,650)),0)
        hero=Hero(150,650)
        for _ in range(120):
            old=boss._head_pitch;boss.update_head(1/120,hero)
            self.assertLessEqual(abs(old-boss._head_pitch),18/120+1e-8)
        self.assertGreater(boss._head_pitch,7.8)
        hero.x=1100
        for _ in range(120):boss.update_head(1/120,hero)
        self.assertEqual(head_index(boss),0)

    def test_tracking_changes_neither_the_parry_nor_the_projectile_origin(self):
        for guard in ('low','high'):
            boss=Ares();boss.guard=boss.guard_next=guard;boss.state='volley'
            origin=boss.projectile_origin();shield=boss.shield.frame['rows']
            boss._head_pitch=8.;boss._head_previous=8.
            self.assertEqual(boss.projectile_origin(),origin)
            self.assertEqual(boss.shield.frame['rows'],shield)
            self.assertIs(boss.body.frame,boss.shield.frame)
