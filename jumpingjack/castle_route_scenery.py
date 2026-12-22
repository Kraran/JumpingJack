"""Four authored stages of the castle approach, rooted in continuous terrain.

All material blends, silhouettes and supporting aprons are prepared at loading.
The render path only crops and blits resident images at absolute camera offsets.
"""
import math
import pygame as pg
from jumpingjack import baked_art
from jumpingjack.image_loading import load_image
from jumpingjack.rendering import pixel
from jumpingjack.gpu_render import SCALE
from jumpingjack.quay_granite import joined

SUPPORT_MARGIN=512


class ApproachLayer:
    def __init__(self,objects,numerator):
        self.objects=tuple(objects);self.numerator=numerator;self.ratio=numerator/25
        self.images=tuple(dict.fromkeys(image for image,_x,_y in objects))

    def offset(self,camera):return pixel(camera*self.ratio)

    def draw(self,native,camera):
        offset=self.offset(camera)
        for image,x,y in self.objects:
            left=x-offset;begin=max(0,-left);end=min(image.get_width(),1920-left)
            if end>begin:native.blit(image,(left+begin,y),(begin,0,end-begin,image.get_height()))


def material_strip(source,height,sample_width=768):
    """Project a top-down material into a shallow, horizontal ground apron."""
    factor=sample_width/source.get_width()
    sample=pg.transform.smoothscale(source,(sample_width,round(source.get_height()*factor)))
    # Depth foreshortening is intentional for a horizontal surface. Cropping
    # a few unprojected rows would read as a vertical brick wall behind Jack.
    sample=pg.transform.smoothscale(sample,(sample_width,height))
    strip=pg.Surface((1536,height)).convert()
    for x in range(0,1536,sample_width):
        strip.blit(sample if (x//sample_width)%2==0 else pg.transform.flip(sample,True,False),(x,0))
    return joined(strip)


def supported_structure(image,ground,paving,walkline,height,origin,banks,margin=SUPPORT_MARGIN,bake=None,wall_width=0):
    """Bake solid terrain under the complete lower contour, including corners.

    The source illustration, its rock foundation and its forecourt become a
    single image. No slower layer can show through beneath a raised corner.
    The low outer slopes meet the continuous ground beyond the building.
    bake: name under which tools/bake_art.py saves the result.
    """
    inputs=[list(image.get_size()),walkline,height,origin,margin]
    if wall_width:inputs.append(wall_width)
    baked=baked_art.load(bake,inputs) if bake else None
    if baked is not None and len(baked[0])==1:return baked[0][0],tuple(baked[1])
    result,profile=compute_supported_structure(image,ground,paving,walkline,height,origin,banks,margin,wall_width)
    if bake:baked_art.record(bake,(result,),list(profile),inputs)
    return result,profile


def compute_supported_structure(image,ground,paving,walkline,height,origin,banks,margin,wall_width=0):
    source_width,source_height=image.get_size();width=source_width+2*margin
    art=pg.Surface((width,height),pg.SRCALPHA).convert_alpha()
    # Real illustrated slopes bridge each imported lower corner to the common
    # ground. Their complete tapered tips fit inside the supporting apron.
    for bank,anchor in zip(banks,(margin-25,margin+source_width+25)):
        art.blit(bank,(anchor-bank.get_width()//2,walkline-14-bank.get_height()))
    corner=image.copy()
    corner_mask=pg.Surface(corner.get_size(),pg.SRCALPHA);corner_mask.fill((255,255,255,255))
    for y in range(max(0,walkline-190),source_height):
        depth=max(0,min(1,(y-(walkline-190))/150))
        reach=round(120*depth)
        for x in range(reach):
            alpha=round(255*(x/max(1,reach))**.65)
            corner_mask.set_at((x,y),(255,255,255,alpha))
            corner_mask.set_at((source_width-1-x,y),(255,255,255,alpha))
    corner.blit(corner_mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    art.blit(corner,(margin,0))
    body=ground.subsurface((0,32,ground.get_width(),ground.get_height()-32))
    result=pg.Surface((width,height),pg.SRCALPHA).convert_alpha()
    for x in range(-((origin-margin)%body.get_width()),width,body.get_width()):
        for y in range(walkline%body.get_height()-body.get_height(),height,body.get_height()):
            result.blit(body,(x,y))
    # This paving belongs to the structure's own plane, not to the view behind.
    apron=material_strip(paving,65).convert_alpha()
    fade=pg.Surface(apron.get_size(),pg.SRCALPHA);fade.fill((255,255,255,255))
    for row in range(24):pg.draw.line(fade,(255,255,255,round(255*row/23)),(0,row),(1439,row))
    apron.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    for x in range(-((origin-margin)%1440),width,1440):result.blit(apron,(x,walkline-65))
    solid=pg.mask.from_surface(art,180)
    profile=[]
    for x in range(width):
        bottom=next((y for y in range(min(height-1,walkline+8),source_height//2,-1)
                     if solid.get_at((x,y))),walkline-8)
        profile.append(min(walkline-8,bottom))
    mask=pg.Surface(result.get_size(),pg.SRCALPHA)
    for x,bottom in enumerate(profile):
        edge=min(1.,x/160,(width-1-x)/160)
        pg.draw.line(mask,(255,255,255,round(255*edge)),(x,bottom),(x,height-1))
        for row in range(1,9):
            y=bottom-row
            if y>=0:mask.set_at((x,y),(255,255,255,round(255*edge*(1-row/9))))
    # Irregular side fades avoid a straight vertical termination even where
    # the low forecourt continues beyond the illustrated rocks and grasses.
    for y in range(height):
        bend=12*math.sin(y/31)+7*math.sin(y/13)
        for x in range(160):
            alpha=round(255*max(0,min(1,(x-bend)/160)))
            for column in (x,width-1-x):
                previous=mask.get_at((column,y)).a
                if previous:mask.set_at((column,y),(255,255,255,min(previous,alpha)))
    if wall_width:
        # The gate moves with the playable ground. Carry the paving and
        # masonry under its projecting rocks, including the outer margin.
        for x in range(margin+120):
            for y in range(walkline-200,walkline):
                if solid.get_at((x,y)):
                    pg.draw.line(mask,'white',(x,y),(x,height-1))
                    break
    result.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    result.blit(art,(0,0))
    if wall_width:
        # Filtering the fitted wall leaves even solid masonry at alpha
        # 248–254. Restore its interior without filling sky between leaves.
        stone=pg.mask.from_surface(result.subsurface((0,0,margin+wall_width,walkline)),240)
        opacity=stone.to_surface(setcolor=(0,0,0,255),unsetcolor=(0,0,0,0))
        result.blit(opacity,(0,0),special_flags=pg.BLEND_RGBA_MAX)
    return result,tuple(profile[margin:margin+source_width])


class CastleRouteScenery:
    def __init__(self,assets,ground,outdoor,fit,gateway,mounds):
        directory=assets/'bavaria-approach-10'
        self.panorama=pg.transform.smoothscale(
            load_image(directory/'distant-castle-v1.png').convert(),(4160,1080))
        soil=load_image(assets/'bavaria-forest-09/forest-floor-v1.png').convert()
        paving=load_image(directory/'courtyard-paving-v1.png').convert()
        banks=tuple(fit(mound,(900,200)) for mound in mounds)
        pairs={'retaining-wall':(0,2),'terrace-garden':(2,1),'service-courtyard':(1,0)}
        self.support_margin=SUPPORT_MARGIN
        self.images=[self.panorama];self.layers=[];self.landmarks=[];self.terrain={};self.supports={}
        from jumpingjack.castle_foliage_wind import DriftingLeaves
        self.leaves=DriftingLeaves()
        self.images+=self.leaves.images
        from jumpingjack.castle_sky_birds import CastleSkyBirds
        self.birds=CastleSkyBirds()
        self.images+=self.birds.images
        layouts=(
            (6,790,875,7200,(('retained-firs',-100,1000,790,outdoor[2]),
                             ('retained-oak',3500,650,650,outdoor[1]))),
            (12,825,905,11520,(('retaining-wall',100,2200,600,None),
                               ('terrace-garden',3000,2550,760,None),
                               ('service-courtyard',6100,2700,780,None))))
        for numerator,top,base,extent,layout in layouts:
            apron_top=835 if numerator==6 else 865
            height=930-apron_top
            natural=material_strip(soil,height)
            maintained=material_strip(paving,height)
            objects=[];terrain=[]
            for x in range(0,extent,1440):
                image=pg.Surface((1440,1080-top),pg.SRCALPHA).convert_alpha()
                # The rock face begins below the real walk line; it never
                # becomes a second coping across the decorative apron.
                image.blit(ground,(0,930-top),(0,32,1440,150))
                surface=natural.copy().convert_alpha()
                dressed=maintained.copy().convert_alpha()
                transition=pg.Surface(dressed.get_size(),pg.SRCALPHA)
                begin,end=(900,3500) if numerator==6 else (1800,6000)
                for column in range(1440):
                    alpha=round(255*max(0,min(1,(x+column-begin)/(end-begin))))
                    pg.draw.line(transition,(255,255,255,alpha),(column,0),(column,height-1))
                dressed.blit(transition,(0,0),special_flags=pg.BLEND_RGBA_MULT)
                surface.blit(dressed,(0,0))
                fade=pg.Surface(surface.get_size(),pg.SRCALPHA);fade.fill((255,255,255,255))
                for column in range(1440):
                    phase=x+column
                    edge=max(0,round(4+3*math.sin(phase*math.tau/1600)+2*math.sin(phase*math.tau/570)))
                    pg.draw.line(fade,(255,255,255,0),(column,0),(column,edge))
                    for row in range(1,25):
                        fade.set_at((column,edge+row),(255,255,255,round(255*row/24)))
                surface.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
                image.blit(surface,(0,apron_top-top))
                if numerator==6:image.fill((220,230,224),special_flags=pg.BLEND_RGB_MULT)
                objects.append((image,x,top));terrain.append((image,x,top));self.images.append(image)
            for name,x,width,height,source in layout:
                if source is None:
                    source=load_image(directory/f'{name}-v1.png').convert_alpha()
                    if source.get_at((0,0)).a>8:raise ValueError(f'{name}: transparent scenery required')
                image=fit(source,(width,height))
                y=base-image.get_bounding_rect(min_alpha=96).bottom
                original_width,original_height=image.get_size()
                if name=='retaining-wall':
                    from jumpingjack.castle_drain_water import CastleDrainWater
                    self.drain_water=CastleDrainWater(source,image,x,y)
                    self.images+=self.drain_water.images
                if numerator==12:
                    sides=tuple(banks[index] for index in pairs[name])
                    image,profile=supported_structure(image,ground,paving,930-y,1080-y,x,sides,bake=f'bavaria-support-{name}')
                    self.supports[name]=(image,profile,930-y,SUPPORT_MARGIN)
                    objects.append((image,x-SUPPORT_MARGIN,y))
                else:objects.append((image,x,y))
                self.images.append(image)
                self.landmarks.append((name,x,y,original_width,original_height,numerator))
            self.terrain[numerator]=tuple(terrain)
            self.layers.append(ApproachLayer(objects,numerator))
        wall=load_image(directory/'curtain-wall-v1.png').convert_alpha()
        self.curtain=fit(wall,(2400,680))
        self.gate_offset=self.curtain.get_width()-130
        shell=pg.Surface((self.gate_offset+gateway.get_width(),gateway.get_height()),pg.SRCALPHA).convert_alpha()
        shell.blit(self.curtain,(0,gateway.get_height()-self.curtain.get_height()))
        shell.blit(gateway,(self.gate_offset,0))
        self.entrance,profile=supported_structure(shell,ground,paving,
            gateway.get_height()-8,gateway.get_height()+150,0,(banks[1],banks[2]),
            bake='bavaria-support-entrance',wall_width=self.gate_offset)
        self.entrance_top=gateway.get_height()-8
        self.supports['entrance']=(self.entrance,profile,self.entrance_top,SUPPORT_MARGIN)
        self.images.append(self.entrance)
        from jumpingjack.castle_gate_lights import CastleGateLights
        self.lights=CastleGateLights(lambda:load_image(assets/'bavaria-gateway-v1.png').convert_alpha(),gateway)
        self.images+=self.lights.images

    def draw_entrance(self,native,camera,camera_y,gate_left,time=0):
        # Architecture, rock and paved forecourt share both camera axes at 1:1.
        x=pixel((gate_left-camera)*SCALE)-self.gate_offset-SUPPORT_MARGIN
        y=pixel((440-camera_y)*SCALE)-self.entrance_top
        if x<1920 and x+self.entrance.get_width()>0:
            native.blit(self.entrance,(x,y))
            self.lights.draw(native,x+SUPPORT_MARGIN+self.gate_offset,y,time)
