import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
from unittest.mock import patch, MagicMock
import pygame as pg
from jumpingjack.gpu_render import NativeCanvas, DesignCanvas, draw, FULL_HD


class GpuCompositionTests(unittest.TestCase):
    def test_preload_warms_textures_without_presenting_or_reading_back(self):
        renderer=MagicMock();renderer.target=None
        with patch('pygame._sdl2.video.Renderer') as renderer_type, patch('pygame._sdl2.video.Texture') as texture_type:
            renderer_type.from_window.return_value=renderer
            canvas=NativeCanvas(window=object())
            images=[pg.Surface((24,24)),pg.Surface((48,24))]
            canvas.preload(images)
            self.assertEqual(texture_type.from_surface.call_count,2)
            self.assertEqual(texture_type.from_surface.return_value.draw.call_count,2)
            self.assertIsNone(renderer.target)
            renderer.present.assert_not_called();renderer.to_surface.assert_not_called()
            canvas.release()

    def test_static_texture_is_uploaded_once_and_frames_stay_on_gpu(self):
        renderer=MagicMock()
        renderer.get_viewport.return_value=pg.Rect(0,0,*FULL_HD)
        with patch('pygame._sdl2.video.Renderer') as renderer_type, patch('pygame._sdl2.video.Texture') as texture_type:
            renderer_type.from_window.return_value=renderer
            canvas=NativeCanvas(window=object())
            image=pg.Surface((24,24),pg.SRCALPHA)
            with patch('pygame.display.flip',side_effect=AssertionError('CPU frame upload')):
                for _ in range(3):
                    canvas.begin()
                    canvas.blit(image,(10,20))
                    canvas.blit(image,(40,20))
                    canvas.present(None)
            texture_type.assert_called_once_with(renderer,FULL_HD,target=True)
            texture_type.from_surface.assert_called_once_with(renderer,image)
            self.assertEqual(renderer.present.call_count,3)
            renderer.to_surface.assert_not_called()
            texture_type.from_surface.return_value.update.assert_not_called()
            self.assertEqual(canvas.uploads,1)
            canvas.release()
            self.assertFalse(canvas.gpu)
            self.assertEqual(len(canvas.textures),0)

    def test_bezel_present_reuses_gpu_texture_outside_game_and_restores_mouse_mapping(self):
        renderer=MagicMock();renderer.get_viewport.return_value=pg.Rect(0,0,3840,1080)
        with patch('pygame._sdl2.video.Renderer') as renderer_type,patch('pygame._sdl2.video.Texture') as texture_type:
            renderer_type.from_window.return_value=renderer
            canvas=NativeCanvas(window=object());image=pg.Surface((1774,887))
            art=MagicMock();art.pieces.return_value=[
                (image,pg.Rect(0,0,887,887),pg.Rect(0,0,960,1080)),
                (image,pg.Rect(887,0,887,887),pg.Rect(2880,0,960,1080))]
            canvas.bezel_art=art;canvas.bezel_theme='solar'
            for _ in range(3):canvas.begin();canvas.present(None)
            art.pieces.assert_called_with('solar',(3840,1080),pg.Rect(960,0,1920,1080))
            texture_type.from_surface.assert_called_once_with(renderer,image)
            texture_type.return_value.draw.assert_called_with(dstrect=pg.Rect(960,0,1920,1080))
            self.assertEqual(renderer.logical_size,FULL_HD)
            renderer.to_surface.assert_not_called();self.assertEqual(canvas.uploads,1)
            canvas.release()

    def test_small_output_shrinks_smoothly_and_maps_the_mouse_to_the_reduced_image(self):
        renderer=MagicMock();renderer.get_viewport.return_value=pg.Rect(0,0,1280,800)
        with patch('pygame._sdl2.video.Renderer') as renderer_type,patch('pygame._sdl2.video.Texture') as texture_type:
            renderer_type.from_window.return_value=renderer
            os.environ['SDL_RENDER_SCALE_QUALITY']='0'
            filters=[];texture=texture_type.return_value
            def create(*args,**kwargs):filters.append(os.environ['SDL_RENDER_SCALE_QUALITY']);return texture
            texture_type.side_effect=create
            canvas=NativeCanvas(window=object())
            for _ in range(3):canvas.begin();canvas.present(None)
            texture_type.return_value.draw.assert_called_with(dstrect=pg.Rect(0,40,1280,720))
            self.assertEqual((canvas.pointer_size,renderer.logical_size),((1280,720),(1280,720)))
            # One new framebuffer, bilinear, then reused.
            self.assertEqual(filters,['0','1'])
            renderer.get_viewport.return_value=pg.Rect(0,0,3840,2160)
            for _ in range(2):canvas.begin();canvas.present(None)
            self.assertEqual(filters,['0','1','0'])
            self.assertEqual(os.environ['SDL_RENDER_SCALE_QUALITY'],'0')
            self.assertEqual((canvas.pointer_size,renderer.logical_size),(FULL_HD,FULL_HD))
            canvas.release()

    def test_native_text_and_sprites_keep_native_sizes(self):
        native=MagicMock()
        canvas=DesignCanvas(native)
        image=pg.Surface((80,114))
        canvas.blit_native(image,(400,620),'midbottom')
        rect=native.blit.call_args.args[1]
        self.assertEqual(rect.size,(80,114))
        self.assertEqual(rect.midbottom,(600,930))

    def test_additive_light_reuses_texture_and_restores_blend_mode(self):
        renderer=MagicMock()
        with patch('pygame._sdl2.video.Renderer') as renderer_type, patch('pygame._sdl2.video.Texture') as texture_type:
            renderer_type.from_window.return_value=renderer
            texture=texture_type.from_surface.return_value
            texture.blend_mode=pg.BLENDMODE_BLEND
            canvas=NativeCanvas(window=object());atlas=pg.Surface((80,40))
            for _ in range(3):canvas.blit_additive(atlas,(20,30),(10,0,30,40))
            texture_type.from_surface.assert_called_once_with(renderer,atlas)
            self.assertEqual(texture.draw.call_count,3)
            self.assertEqual(texture.blend_mode,pg.BLENDMODE_BLEND)
            texture.update.assert_not_called();renderer.to_surface.assert_not_called()
            canvas.release()

    def test_gpu_rectangles_use_native_integer_edges(self):
        native=MagicMock()
        canvas=DesignCanvas(native)
        draw.rect(canvas,(255,0,0),(2/3,4/3,128,32))
        rect=native.rect.call_args.args[1]
        self.assertEqual(tuple(rect),(1,2,192,48))

    def test_repeated_curved_shapes_reuse_their_raster(self):
        renderer=MagicMock()
        with patch('pygame._sdl2.video.Renderer') as renderer_type, patch('pygame._sdl2.video.Texture'):
            renderer_type.from_window.return_value=renderer
            native=NativeCanvas(window=object())
            canvas=DesignCanvas(native)
            for x in (10,11,12,13):draw.circle(canvas,(255,0,0),(x,30),7)
            self.assertEqual(len(native.primitives),1)
            self.assertEqual(native.uploads,1)
            native.release()


if __name__=='__main__':unittest.main()
