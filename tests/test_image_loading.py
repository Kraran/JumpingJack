import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
from io import BytesIO
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
import pygame as pg
from jumpingjack.image_loading import ImagePrefetch,load_image,start_image_prefetch,close_image_prefetch,startup_images,_current


class ImagePrefetchTests(unittest.TestCase):
    def setUp(self):
        self.temporary=tempfile.TemporaryDirectory();self.root=Path(self.temporary.name)
        self.paths=[]
        for i in range(8):
            path=self.root/f'{i}.png';image=pg.Surface((16,16),pg.SRCALPHA)
            image.fill((20+i*10,70,100,80+i));image.set_at((i,i),(255,255,255,255));pg.image.save(image,path);self.paths.append(path)
        self.manifest=self.root/'startup-images.json';self.plan([p.name for p in self.paths])
        self.prefetch=None
    def tearDown(self):
        if self.prefetch is not None:self.prefetch.close()
        self.temporary.cleanup()
    def plan(self,names):self.manifest.write_text(json.dumps(names),encoding='utf-8')
    def create(self,**kwargs):
        self.prefetch=ImagePrefetch(self.root,**kwargs);self.prefetch.start();return self.prefetch

    def test_decoded_pixels_format_alpha_and_subsequent_reads_match_pygame(self):
        cache=self.create(workers=2)
        for path in self.paths:
            expected=pg.image.load(path);actual=cache.load(path)
            self.assertEqual(pg.image.tobytes(actual,'RGBA'),pg.image.tobytes(expected,'RGBA'))
            self.assertEqual(actual.get_masks(),expected.get_masks());self.assertEqual(actual.get_alpha(),expected.get_alpha())
        again=cache.load(self.paths[0]);again.fill('red')
        self.assertNotEqual(pg.image.tobytes(again,'RGBA'),pg.image.tobytes(pg.image.load(self.paths[0]),'RGBA'))
        cache.close();self.assertFalse(cache.pending)

    def test_reads_happen_on_workers_with_count_and_byte_bounds(self):
        threads=[];original=pg.image.load
        def decode(path):threads.append(threading.current_thread().name);return original(path)
        cache=self.create(workers=2,lookahead=6,max_bytes=16*16*4*2,decoder=decode)
        for path in self.paths:
            self.assertLessEqual(len(cache.pending),2);self.assertLessEqual(sum(cache.sizes.values()),2048)
            cache.load(path)
        cache.close()
        self.assertTrue(threads);self.assertTrue(all(name.startswith('jj-png') for name in threads))

    def test_file_objects_name_hints_and_unlisted_files_use_normal_api(self):
        self.plan([self.paths[0].name]);cache=self.create()
        stream=BytesIO(self.paths[1].read_bytes())
        image=cache.load(stream,'image.png');self.assertEqual(image.get_size(),(16,16))
        image=cache.load(self.paths[2]);self.assertEqual(image.get_at((2,2)),(255,255,255,255))

    def test_invalid_missing_disabled_plan_falls_back_without_disk_cache(self):
        for contents in ('not json','{}'):
            self.manifest.write_text(contents,encoding='utf-8');cache=self.create()
            self.assertIsNone(cache.pool);self.assertEqual(cache.load(self.paths[0]).get_size(),(16,16));cache.close()
        self.manifest.unlink();cache=self.create();self.assertIsNone(cache.pool);cache.close()
        self.plan([self.paths[0].name])
        with patch.dict(os.environ,{'JJ_IMAGE_PREFETCH':'0'}):cache=self.create()
        self.assertIsNone(cache.pool);cache.close()
        self.assertEqual(set(p.name for p in self.root.iterdir()),{'startup-images.json',*(p.name for p in self.paths)})

    def test_unsafe_plan_entries_never_prefetch_outside_assets(self):
        self.plan(['../private.png',str(self.root.parent/'private.png'),self.paths[0].name])
        cache=self.create();self.assertEqual(set(cache.pending),{self.paths[0].resolve()})

    def test_decode_failure_propagates_only_when_the_image_is_requested(self):
        def failure(path):raise pg.error('bad image')
        cache=self.create(decoder=failure)
        with self.assertRaisesRegex(pg.error,'bad image'):cache.load(self.paths[0])
        cache.close();cache.close()

    def test_shutdown_joins_workers_before_pygame_can_close(self):
        begun=threading.Event();release=threading.Event();finished=threading.Event()
        def decode(path):
            begun.set();release.wait(2);finished.set();return pg.Surface((16,16))
        cache=self.create(workers=1,lookahead=1,decoder=decode)
        self.assertTrue(begun.wait(1))
        closer=threading.Thread(target=cache.close);closer.start()
        self.assertFalse(finished.is_set());release.set();closer.join(2)
        self.assertFalse(closer.is_alive());self.assertTrue(finished.is_set());self.assertFalse(cache.pending)

    def test_context_is_restored_on_success_cancellation_and_failure(self):
        previous=_current.get()
        for fail in (False,True):
            cache=ImagePrefetch(self.root)
            @startup_images
            def initialization(cache=cache,fail=fail):
                start_image_prefetch();self.assertIs(_current.get(),cache)
                self.assertEqual(load_image(self.paths[0]).get_size(),(16,16))
                close_image_prefetch()
                if fail:raise RuntimeError('cancel')
            with patch('jumpingjack.image_loading.ImagePrefetch',return_value=cache):
                if fail:
                    with self.assertRaisesRegex(RuntimeError,'cancel'):initialization()
                else:initialization()
            self.assertIs(_current.get(),previous);self.assertTrue(cache.closed);self.assertFalse(cache.pending)


class SobekStartupTests(unittest.TestCase):
    def test_six_defeat_frames_are_pixel_identical_to_original_preparation(self):
        from jumpingjack.sobek_art import SobekArt,CELL
        pg.init();pg.display.set_mode((1,1))
        try:
            root=Path(__file__).resolve().parents[1]/'assets';reads=[];decode=pg.image.load
            def load(path):reads.append(Path(path).name);return decode(path)
            with patch('jumpingjack.sobek_art.load_image',side_effect=load):art=SobekArt(root)
            original=decode(root/'sobek-atlas-left-v1.png').convert_alpha()
            for frame in range(6):
                expected=pg.Surface(art.cell,pg.SRCALPHA).convert_alpha()
                expected.blit(pg.transform.smoothscale(original.subsurface((frame*CELL[0],5*CELL[1],*CELL)),art.cell),(0,0))
                actual=art.death_atlas.subsurface((frame*art.cell[0],0,*art.cell))
                self.assertEqual(pg.image.tobytes(expected,'RGBA'),pg.image.tobytes(actual,'RGBA'))
            self.assertNotIn('sobek-atlas-right-v1.png',reads)
            self.assertEqual(art.death_atlas.get_size(),(6*art.cell[0],art.cell[1]))
        finally:pg.quit()
