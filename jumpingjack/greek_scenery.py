"""Unique coastal, civic and Acropolis landmarks, prepared during loading."""
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.rendering import ParallaxLayer,SceneryLayer,pixel


# Native-pixel positions in the original .24 and .48 depth planes.
LAYOUTS={
    5:(('coast-ruins',250,1700,650),('coast-pavilion',3650,1700,760)),
    6:(('procession-stoa',100,1850,700),('votive-exedra',3600,1850,650)),
    8:(('propylaea',300,1750,780),('victory-terrace',2850,1850,780)),
}
PROPS={5:(('olive-wind',750,680,720),('poseidon',4600,600,700)),
       6:(('athena',1600,600,700),('olive-broad',4800,760,640),('zeus',8900,600,700)),
       8:(('apollo',3500,600,700),)}
SOIL_LEVELS=(5,6,8)


class GreekOutdoorScenery:
    """Absolute placements never repeat or change when the player turns back."""
    def __init__(self,assets,coastal_far,acropolis_far,coast,sanctuary):
        from jumpingjack.hollywood_art import supported_sprite
        self.images=[];self.landmarks={};self.layers={}
        material=coast.foundation.copy()
        material.fill((170,168,158),special_flags=pg.BLEND_RGB_MULT)

        def prepare(source,width,height,terrain=False):
            bounds=source.get_bounding_rect(min_alpha=32)
            if not bounds.w or not bounds.h:raise ValueError('Empty Greek scenery')
            factor=min(width/bounds.w,height/bounds.h)
            image=pg.transform.smoothscale(source.subsurface(bounds),(pixel(bounds.w*factor),pixel(bounds.h*factor)))
            if terrain:return image,image.get_bounding_rect(min_alpha=96).bottom
            return supported_sprite(image,material,190)

        soil=load_image(assets/'greece-ground-v1.png').convert_alpha()
        self.terrain={}
        for numerator,y,height,extent in ((6,760,400,7680),(12,860,300,12288)):
            # Mirrored neighbours share their edge pixels. Each continuous
            # ground belongs to the objects' own absolute parallax plane.
            tile=pg.transform.smoothscale(soil,(1536,height))
            # Both source alpha and filtering leave the earth translucent.
            # Restore its solid interior after sizing, keeping faint edge pixels.
            opaque=pg.mask.from_surface(tile,128).to_surface(setcolor=(0,0,0,255),unsetcolor=(0,0,0,0))
            tile.blit(opaque,(0,0),special_flags=pg.BLEND_RGBA_MAX)
            tiles=(tile,pg.transform.flip(tile,True,False))
            self.images.extend(tiles)
            self.terrain[numerator]=tuple((tiles[(x//1536)%2],x,y) for x in range(0,extent,1536))

        for level,layout in LAYOUTS.items():
            objects=list(self.terrain[6]) if level in SOIL_LEVELS else []
            self.landmarks[level]=[]
            for name,x,width,height in layout:
                source=load_image(assets/f'greece-outdoors/{name}-v1.png').convert_alpha()
                if source.get_at((0,0)).a>8:raise ValueError(f'{name}: transparent scenery required')
                image,baseline=prepare(source,width,height,terrain=level in SOIL_LEVELS)
                objects.append((image,x,950-baseline));self.images.append(image)
                self.landmarks[level].append((name,x,image.get_width(),6))
            if level==8:
                terrace=load_image(assets/'greece-outdoors/athena-terrace-v1.png').convert_alpha()
                bounds=terrace.get_bounding_rect(min_alpha=32)
                factor=1180/bounds.w
                terrace=pg.transform.smoothscale(terrace.subsurface(bounds),(1180,pixel(bounds.h*factor)))
                baseline=sanctuary.get_bounding_rect(min_alpha=96).bottom
                # The temple sits inside the paved deck, behind its front lip.
                # Bake building and retaining wall together so camera height
                # and parallax can never separate them from their own terrain.
                deck=22;top=baseline-deck
                ensemble=pg.Surface((1180,top+terrace.get_height()),pg.SRCALPHA).convert_alpha()
                ensemble.blit(terrace,(0,top))
                ensemble.blit(sanctuary,((1180-sanctuary.get_width())//2,0))
                self.sanctuary_image=ensemble
                self.sanctuary_position=(5400,810-baseline)
                objects.append((ensemble,*self.sanctuary_position));self.images.append(ensemble)
                self.landmarks[level].append(('athena-sanctuary',5400,1180,6))
            middle=SceneryLayer(f'greek-{level}-middle',tuple(objects),6)
            objects=list(self.terrain[12]) if level in SOIL_LEVELS else []
            for name,x,width,height in PROPS[level]:
                if name=='athena':
                    # Extract the complete original plinth before the legacy
                    # study composites its continuous soil over this asset.
                    source=load_image(assets/'greece-near-v1.png').convert_alpha()
                    left=round(source.get_width()*1580/3240)
                    right=round(source.get_width()*2340/3240)
                    source=source.subsurface((left,0,right-left,source.get_height())).copy()
                else:
                    filename=f'greece-{name}-v1.png' if name.startswith('olive-') else f'greece-statue-{name}-v1.png'
                    source=load_image(assets/filename).convert_alpha()
                image,baseline=prepare(source,width,height,terrain=level in SOIL_LEVELS)
                objects.append((image,x,950-baseline));self.images.append(image)
                self.landmarks[level].append((name,x,image.get_width(),12))
            self.layers[level]=[None,middle,SceneryLayer(f'greek-{level}-near',tuple(objects),12)]
        source=load_image(assets/'greece-outdoors/civic-far-v1.png').convert()
        # Uniform scaling and a bottom-aligned crop keep distant buildings in
        # perspective, rather than stretching them to the panoramic viewport.
        factor=max(3840/source.get_width(),1080/source.get_height())
        source=pg.transform.smoothscale(source,(round(source.get_width()*factor),round(source.get_height()*factor)))
        civic=source.subsurface((0,source.get_height()-1080,3840,1080)).copy()
        for level,far in ((5,coastal_far),(6,civic),(8,acropolis_far)):
            self.layers[level][0]=ParallaxLayer(f'greek-{level}-far',far,2,25,False)
        self.images.append(civic)
