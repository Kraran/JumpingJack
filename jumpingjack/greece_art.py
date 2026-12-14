"""Greek world visual study: preloaded scenery, independent of campaign state."""
from jumpingjack.image_loading import load_image
import pygame as pg

from jumpingjack.gpu_render import SCALE
from jumpingjack.platform_sprites import SacredPlatforms
from jumpingjack.rendering import ParallaxLayer, pixel


class GreekNearLayer(ParallaxLayer):
    """Independent olive/deity cycles, rooted in the same parallax plane."""
    def __init__(self,images,statues):
        super().__init__('near',images[0],12,25,True)
        object.__setattr__(self,'images',tuple(images))
        object.__setattr__(self,'variant_bounds',tuple(image.get_bounding_rect() for image in images))
        object.__setattr__(self,'statues',tuple(statues))
        object.__setattr__(self,'resident_images',tuple(images)+tuple(image for image,_ in statues))

    def draw(self,target,camera,statue_phase=0):
        offset=self.offset(camera);width=self.image.get_width()
        tile=offset//width;x=-(offset%width)
        while x<target.get_width():
            index=tile%len(self.images);bounds=self.variant_bounds[index]
            target.blit(self.images[index],(x+bounds.x,bounds.y),bounds)
            statue,position=self.statues[(tile+statue_phase)%len(self.statues)]
            if x+position[0]<target.get_width() and x+position[0]+statue.get_width()>0:
                target.blit(statue,(x+position[0],position[1]))
            x+=width;tile+=1


class GreeceArt:
    def __init__(self, assets):
        self.layers = []
        soil = load_image(str(assets / 'greece-ground-v1.png')).convert_alpha()
        for name, width, numerator, rise in (
            ('far', 2520, 2, 0), ('middle', 3240, 6, 175),
            ('near', 3240, 12, 40),
        ):
            source = load_image(str(assets / f'greece-{name}-v1.png'))
            source = source.convert() if name == 'far' else source.convert_alpha()
            if name != 'far' and source.get_at((0, 0)).a > 8:
                raise ValueError(f'Greek {name}: transparent background required')
            image = pg.transform.smoothscale(source, (width, 950 if name == 'near' else 1080))
            if rise:
                plane = pg.Surface((width, 1080), pg.SRCALPHA).convert_alpha()
                plane.blit(image, (0, -rise))
                image = plane
            if name != 'far':
                # Each depth plane owns its ground. Compositing at load time
                # guarantees identical scrolling and pixel rounding for both.
                terrain_height, terrain_y = (360, 710) if name == 'middle' else (220, 825)
                landscape = pg.Surface((width, 1080), pg.SRCALPHA).convert_alpha()
                landscape.blit(pg.transform.smoothscale(soil, (width, terrain_height)), (0, terrain_y))
                landscape.blit(image, (0, 0))
                image = landscape
            if name=='near':
                variants=[image]
                # Replace only the left tree cluster, keeping its own terrain.
                cut=round(620/source.get_width()*width)
                terrain=pg.transform.smoothscale(soil,(width,220))
                for filename,limits in (('greece-olive-broad-v1.png',(880,720)),
                                         ('greece-olive-wind-v1.png',(830,800))):
                    tree=load_image(str(assets/filename)).convert_alpha()
                    tree=tree.subsurface(tree.get_bounding_rect(min_alpha=32))
                    factor=min(limits[0]/tree.get_width(),limits[1]/tree.get_height())
                    tree=pg.transform.smoothscale(tree,(round(tree.get_width()*factor),round(tree.get_height()*factor)))
                    variant=image.copy();variant.fill((0,0,0,0),(0,0,cut,1080))
                    variant.blit(terrain,(0,825),(0,0,cut,220))
                    variant.blit(tree,tree.get_rect(midbottom=(445,910)))
                    variants.append(variant)
                # Deities are separate resident props so three trees and four
                # gods do not require twelve full-size background textures.
                statue_left,statue_width=1580,760
                statues=[(image.subsurface((statue_left,0,statue_width,1080)).copy(),(statue_left,0))]
                for variant in variants:
                    variant.fill((0,0,0,0),(statue_left,0,statue_width,1080))
                    variant.blit(terrain,(statue_left,825),(statue_left,0,statue_width,220))
                for god in ('zeus','poseidon','apollo'):
                    statue=load_image(str(assets/f'greece-statue-{god}-v1.png')).convert_alpha()
                    statue=statue.subsurface(statue.get_bounding_rect(min_alpha=32))
                    factor=min(700/statue.get_width(),720/statue.get_height())
                    statue=pg.transform.smoothscale(statue,(round(statue.get_width()*factor),round(statue.get_height()*factor)))
                    statues.append((statue,statue.get_rect(midbottom=(1960,910)).topleft))
                self.layers.append(GreekNearLayer(variants,statues))
            else:self.layers.append(ParallaxLayer(name, image, numerator, 25, name != 'far'))
        self.platforms = SacredPlatforms(assets / 'greece-platforms-v1.png', (120, 180, 240, 300, 360))
        # A quiet masonry foundation below the richly carved playable lip.
        self.foundation = pg.Surface((540, 150)).convert()
        self.foundation.fill((194, 185, 163))
        for row in range(3):
            for column in range(-1, 4):
                x = column * 180 + (90 if row % 2 else 0)
                rectangle = pg.Rect(x, row * 50, 180, 50)
                shade = (row * 7 + column * 3) % 13
                pg.draw.rect(self.foundation, (218-shade, 211-shade, 190-shade), rectangle.inflate(-2, -2))
                pg.draw.line(self.foundation, (236, 229, 207), rectangle.topleft, rectangle.topright)

    @property
    def images(self):
        return [image for layer in self.layers for image in getattr(layer,'resident_images',(layer.image,))] + self.platforms.images + [self.foundation]

    def background(self, native, camera):
        # The opaque coastal panorama covers this 4,800-unit study without wrapping.
        # Raise the distant horizon so a band of sea remains beyond the dry land.
        native.blit(self.layers[0].image, (-150-self.layers[0].offset(camera*SCALE), -100))
        for layer in self.layers[1:]:
            layer.draw(native, camera*SCALE)

    def platform(self, canvas, platform, camera):
        left = pixel((platform.x-camera)*SCALE)
        right = pixel((platform.x+platform.w-camera)*SCALE)
        if right < 0 or left > 1920:
            return
        if not platform.ground:
            self.platforms.draw(canvas, platform, camera)
            return
        top = pixel(platform.y*SCALE)
        start = max(0, (-left)//540)
        end = min((right-left+539)//540, (1920-left+539)//540)
        for index in range(start, end):
            x = left+index*540
            width = min(540, right-x)
            bottom=min(1080,pixel((platform.y+platform.h)*SCALE))
            for y in range(max(0,top)//150*150,bottom,150):
                a=max(top,y,0);height=min(bottom,y+150)-a
                if height>0:canvas.native.blit(self.foundation,(x,a),(0,a-y,width,height))
            if platform.kind!='greek_ceiling':
                canvas.native.blit(self.platforms.atlas, (x, top, width, 48),
                                   self.platforms.areas[360])


class GreekWorldArt:
    """Campaign variants share platforms while keeping ground in each scenery plane."""
    def __init__(self, assets):
        self.coast=GreeceArt(assets)
        self.variants={}
        # Cover the complete camera range without a visible panorama wrap.
        far=pg.Surface((3840,1080)).convert()
        far.fill((187,177,149))
        far.blit(pg.transform.smoothscale(self.coast.layers[0].image,(3840,1080)),(0,-100))
        outside=[ParallaxLayer('greek-far',far,2,25,False)] + self.coast.layers[1:]
        self.variants[5]=outside
        self.variants[6]=outside
        gallery=pg.transform.smoothscale(load_image(str(assets/'greece-gallery-v1.png')).convert(),(3840,1080))
        props=load_image(str(assets/'greece-gallery-props-v1.png')).convert_alpha()
        middle=pg.Surface((3240,1080),pg.SRCALPHA).convert_alpha()
        middle.blit(pg.transform.smoothscale(props,(2000,670)),(300,260))
        near=pg.Surface((3240,1080),pg.SRCALPHA).convert_alpha()
        cell=props.subsurface((0,0,round(props.get_width()*.19),props.get_height()))
        column=cell.subsurface(cell.get_bounding_rect(min_alpha=64))
        near.blit(pg.transform.smoothscale(column,(180,850)),(2600,80))
        # Both architectural planes need their own continuous marble foundation.
        # Keep it in the same texture as the columns, including across gameplay
        # pits, so their feet cannot hang over a differently scrolling backdrop.
        stone=gallery.subsurface((0,1000,gallery.get_width(),80))
        coping=gallery.subsurface((0,980,gallery.get_width(),20))
        def supported_plane(plane):
            top=plane.get_bounding_rect(min_alpha=64).bottom-12
            grounded=pg.Surface(plane.get_size(),pg.SRCALPHA).convert_alpha()
            grounded.blit(pg.transform.smoothscale(stone,(plane.get_width(),1080-top)),(0,top))
            grounded.blit(pg.transform.smoothscale(coping,(plane.get_width(),16)),(0,top))
            grounded.blit(plane,(0,0))
            return grounded
        middle=supported_plane(middle)
        near=supported_plane(near)
        self.variants[7]=[ParallaxLayer(name,image,n,25,name!='gallery-far') for name,image,n in
                          (('gallery-far',gallery,2),('gallery-middle',middle,6),('gallery-near',near,12))]
        acropolis=pg.transform.smoothscale(load_image(str(assets/'greece-acropolis-v1.png')).convert(),(3840,1080))
        self.variants[8]=[ParallaxLayer('acropolis-far',acropolis,2,25,False)] + self.coast.layers[1:]
        temple=load_image(str(assets/'greece-outdoors/athena-sanctuary-v1.png')).convert_alpha()
        if temple.get_at((0,0)).a>8:raise ValueError('Athena sanctuary: transparent background required')
        bounds=temple.get_bounding_rect(min_alpha=32)
        # Match approved concept C without stretching the six-column facade.
        ratio=500/bounds.h
        self.sanctuary=pg.transform.smoothscale(temple.subsurface(bounds),(pixel(bounds.w*ratio),500))
        self.sanctuary_baseline=self.sanctuary.get_bounding_rect(min_alpha=96).bottom
        self.images=self.coast.images
        self.images += [layer.image for layers in self.variants.values() for layer in layers]
        from jumpingjack.greek_gallery import GreekGalleryScenery
        self.gallery_scenery=GreekGalleryScenery(assets,gallery,near)
        self.variants[7]=self.gallery_scenery.layers
        self.images+=self.gallery_scenery.images
        from jumpingjack.greek_scenery import GreekOutdoorScenery
        self.scenery=GreekOutdoorScenery(assets,far,acropolis,self.coast,self.sanctuary)
        self.variants.update(self.scenery.layers)
        self.images+=self.scenery.images
        from jumpingjack.greek_sea import GreekSea
        self.sea=GreekSea(far)
        self.images+=self.sea.images
        from jumpingjack.world_sky_birds import make_birds
        self.sky_birds=make_birds((5,6,8))
        self.images+=[image for birds in self.sky_birds.values() for image in birds.images]

    def background(self,canvas,camera,level_id,camera_y=0,time=0):
        for index,layer in enumerate(self.variants[level_id]):
            layer.draw(canvas.native,camera*SCALE)
            if level_id==5 and index==0:self.sea.draw(canvas.native,layer.offset(camera*SCALE),time)
            if index==0 and level_id in self.sky_birds:self.sky_birds[level_id].draw(canvas.native,camera*SCALE,time)
            if level_id==7 and index==1:self.gallery_scenery.sunlight.draw(canvas.native,layer.offset(camera*SCALE),time)

    def platform(self,canvas,platform,camera):
        if platform.kind=='greek_ceiling':
            # The panorama already contains the roof, in the same depth plane
            # as its walls. This support supplies collision only; a second
            # cropped roof at gameplay speed breaks the architecture in two.
            return
        self.coast.platform(canvas,platform,camera)
