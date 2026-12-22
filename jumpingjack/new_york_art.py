"""Preloaded New York layers, street doorway and native platform atlas."""
from jumpingjack.image_loading import load_image
from functools import lru_cache
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.bavaria_art import cells,fitted
from jumpingjack.new_york_levels import PORTAL_X
from jumpingjack.east_river_water import EastRiverWater
from jumpingjack.bridge_flag import BridgeFlag
from jumpingjack.street_ground import load_ground as load_street_ground
from jumpingjack.quay_granite import load_ground as load_quay_ground
from jumpingjack.art_deco_ground import load_ground as load_art_deco_ground
from jumpingjack.art_deco_hall import ArtDecoHall
from jumpingjack.hall_windows import HallWindowView
from jumpingjack.tower_edges import TowerEdges
from jumpingjack.tower_windows import TowerWindowView
from jumpingjack.tower_lights import TowerLights
from jumpingjack.tower_terrace import TowerTerrace
from jumpingjack.chimney_smoke import ChimneySmoke,QuaySteam
from jumpingjack.spikes import SPIKE_DEPTH,tooth_spans,prepare_blade_profile,prepare_city_profile

STREET_FOUNDATION_Y=922


def region_blit(native,image,x,y=0,left=0,right=1920):
    """Clip an existing texture without allocating a surface or a texture."""
    x=pixel(x);y=pixel(y)
    start=max(0,left-x);end=min(image.get_width(),right-x)
    if end>start:native.blit(image,(x+start,y),(start,0,end-start,image.get_height()))


class CityPlatforms:
    def __init__(self,source,spike_source,styles=('city_steel','city_stone','city_maintenance')):
        self.atlas=pg.Surface((1620,240),pg.SRCALPHA)
        height=48+pixel(SPIKE_DEPTH*SCALE)
        self.spiked_atlas=pg.Surface((1620,height*5),pg.SRCALPHA)
        self.areas={};self.spiked_areas={};self.attachments={}
        tooth=spike_source.subsurface(spike_source.get_bounding_rect(min_alpha=32))
        sprites=cells(source,3,5)
        for column,style in enumerate(styles):
            for row,width in enumerate((120,180,240,300,360)):
                sprite=sprites[row*3+column]
                # Large neighbours bleed into the last stone cell at both sides.
                # Crop the connected platform, excluding those detached slivers.
                components=pg.mask.from_surface(sprite,31).get_bounding_rects()
                if not components:raise ValueError('Empty New York platform')
                bounds=max(components,key=lambda r:r.w*r.h)
                image=pg.transform.smoothscale(sprite.subsurface(bounds),(pixel(width*SCALE),48))
                area=pg.Rect(column*540,row*48,image.get_width(),48)
                self.atlas.blit(image,area);self.areas[style,width]=area
                # Consoles and diagonal braces extend below the horizontal beam.
                # Find that beam, rather than attaching teeth to the sprite box.
                beam=max(y for y in range(48) if sum(image.get_at((x,y)).a>=160
                         for x in range(image.get_width()))>=image.get_width()*.8)
                attachment=max(0,beam-1);self.attachments[style,width]=attachment
                combined=pg.Surface((image.get_width(),height),pg.SRCALPHA)
                for begin,end in tooth_spans(width,missing=2):
                    left=round(begin*SCALE);right=round(end*SCALE)
                    blade=pg.transform.smoothscale(tooth,(right-left,height-48))
                    prepare_blade_profile(blade)
                    # Extend only the mounting cap. The dangerous triangular
                    # lower section and its tip stay at their original pixels.
                    cap=8
                    mount=pg.transform.smoothscale(blade.subsurface((0,0,right-left,cap)),
                                                  (right-left,48+cap-attachment))
                    combined.blit(mount,(left,attachment))
                    combined.blit(blade,(left,48+cap),(0,cap,right-left,height-48-cap))
                combined.blit(image,(0,0))  # Braces occlude the embedded fixings.
                prepare_city_profile(style,width,combined)
                spike_area=pg.Rect(column*540,row*height,image.get_width(),height)
                self.spiked_atlas.blit(combined,spike_area)
                self.spiked_areas[style,width]=spike_area

    def draw(self,canvas,platform,camera):
        if platform.spiked:
            canvas.native.blit(self.spiked_atlas,
                canvas.rect((platform.x-camera,platform.y,platform.w,32+SPIKE_DEPTH)),
                self.spiked_areas[platform.kind,platform.w]);return
        canvas.native.blit(self.atlas,canvas.rect((platform.x-camera,platform.y,platform.w,32)),
                           self.areas[platform.kind,platform.w])


class CityLayer:
    def __init__(self,images,ratio):self.images=tuple(images);self.ratio=ratio
    def draw(self,native,camera,left=0,right=1920,*,lights=None,time=0):
        width=self.images[0].get_width();offset=pixel(camera*SCALE*self.ratio)
        tile=offset//width;x=-(offset%width)
        while x<right:
            image=self.images[tile%len(self.images)]
            region_blit(native,image,x,left=left,right=right)
            if lights is not None:lights.draw(native,image,x,0,time)
            x+=width;tile+=1


class NewYorkArt:
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        def opaque(name):return load_image(str(assets/name)).convert()
        def alpha(name):
            image=load_image(str(assets/name)).convert_alpha()
            if image.get_at((0,0)).a>8:raise ValueError(f'{name}: expected transparency')
            return image
        self.far={13:pg.transform.smoothscale(opaque('new-york-east-river-v1.png'),(4160,1080)),
                  14:pg.transform.smoothscale(opaque('new-york-street-v2.png'),(4160,1080))}
        self.hall_ground=load_art_deco_ground(assets)
        self.hall_scenery=ArtDecoHall(assets,self.hall_ground)
        self.far[15]=self.hall_scenery.far
        self.river=EastRiverWater(self.far[13])
        self.flag=BridgeFlag(self.far[13])
        self.materials=[pg.transform.smoothscale(im,(360,180)) for im in cells(opaque('new-york-materials-v1.png'),3,1)]
        self.materials[1]=load_street_ground(assets)
        quay=opaque('new-york-quay-wall-v1.png')
        split=round(quay.get_height()*.16)
        wall=pg.Surface((720,192)).convert()
        wall.blit(pg.transform.smoothscale(quay.subsurface((0,0,quay.get_width(),split)),(720,24)),(0,0))
        wall.blit(pg.transform.smoothscale(quay.subsurface((0,split,quay.get_width(),quay.get_height()-split)),(720,168)),(0,24))
        # Join material columns before play, keeping the coping one straight band.
        band=48;period=wall.get_width()-band
        self.quay_wall=wall.subsurface((0,0,period,192)).copy()
        for x in range(band):
            column=wall.subsurface((period+x,0,1,192)).copy()
            column.set_alpha(round(255*(1-x/(band-1))))
            self.quay_wall.blit(column,(x,0))
        backing=pg.transform.smoothscale(wall.subsurface((0,24,720,168)),(672,180))
        wash=pg.Surface(backing.get_size()).convert();wash.fill((88,99,104));wash.set_alpha(190)
        backing.blit(wash,(0,0))
        self.platforms=CityPlatforms(alpha('new-york-platforms-v2.png'),alpha('platform-spike-v1.png'))
        props=cells(alpha('new-york-props-v2.png'),3,2)
        facade_source=alpha('new-york-facades-v1.png')
        # The production sheet packs three unequal buildings, not equal cells.
        bounds=sorted(pg.mask.from_surface(facade_source,32).get_bounding_rects(),key=lambda r:r.w*r.h,reverse=True)[:3]
        self.facades=[facade_source.subsurface(r).copy() for r in sorted(bounds,key=lambda r:r.x)]
        viaduct=props[2].subsurface(props[2].get_bounding_rect(min_alpha=32))
        split=round(viaduct.get_height()*.22)
        # Overlap the end plates so transparent source padding cannot open a seam.
        rail=pg.transform.smoothscale(viaduct.subsurface((0,split,viaduct.get_width(),viaduct.get_height()-split)),(980,560))
        train=fitted(viaduct.subsurface((0,0,viaduct.get_width(),split)),(960,220))
        self.gateway=fitted(alpha('new-york-gateway-v1.png'),(900,1060))
        self.gateway_threshold=pixel(self.gateway.get_height()*.94)
        self.rooftop=pg.transform.smoothscale(opaque('new-york-rooftop-v1.png'),(1920,1080))
        self.hall_windows=HallWindowView(self.rooftop,self.hall_scenery.panes)
        self.tower_edges=TowerEdges(assets)
        self.tower_windows=TowerWindowView(opaque('new-york-tower-view-v1.png'))
        self.terrace=TowerTerrace(assets)
        self.layers={15:[]}
        # Every architectural prop shares its foundation strip and pixel rounding.
        for level in (13,):
            self.layers[level]=[]
            for ratio,base,height in ((.24,860,680),(.48,915,850)):
                if level==13:base=900 if ratio==.24 else 938
                variants=[]
                for variant in range(3):
                    image=pg.Surface((2880,1080),pg.SRCALPHA).convert_alpha()
                    if level==13:
                        choices=(((0,),(0,),(0,)) if ratio==.24 else ((4,),(5,),(0,)))[variant]
                    for slot,index in enumerate(choices):
                        size=(1100,height) if index!=4 else (500,300)
                        source=self.facades[variant] if level==13 and index==0 and variant==2 else props[index]
                        prop=fitted(source,size)
                        image.blit(prop,(130+slot*1440+variant*70,base-prop.get_height()+8))
                    material=backing
                    for x in range(0,2880,material.get_width()):
                        for y in range(base,1080,180):image.blit(material,(x,y))
                    variants.append(image)
                self.layers[level].append(CityLayer(variants,ratio))
        wall=pg.transform.smoothscale(opaque('new-york-tower-wall-v1.png'),(1920,1280))
        # Each register overlaps its predecessor: no cut windows at vertical joins.
        sections=[pg.transform.smoothscale(im,(1920,1280)) for im in cells(opaque('new-york-tower-variants-v1.png'),3,1)]
        sources=[sections[2],pg.transform.flip(sections[2],True,False),sections[1],wall,
                 sections[0],pg.transform.flip(sections[0],True,False)]
        band=160;period=wall.get_height()-band;self.walls=[]
        for i,source in enumerate(sources):
            image=source.subsurface((0,0,1920,period)).copy()
            previous=sources[i-1]
            for y in range(band):
                row=previous.subsurface((0,period+y,1920,1)).copy()
                row.set_alpha(round(255*(1-y/(band-1))))
                image.blit(row,(0,y))
            self.walls.append(image)
        self.images=[*self.far.values(),*self.materials,self.quay_wall,self.platforms.atlas,
                     self.platforms.spiked_atlas,self.gateway,self.rooftop,*self.walls]
        self.images += [image for layers in self.layers.values() for layer in layers for image in layer.images]
        self.images += self.river.images
        self.images += self.flag.images
        self.images += self.hall_windows.images
        self.images.extend(self.hall_scenery.images[1:])
        self.images += self.tower_edges.images
        self.images += self.tower_windows.images
        self.images += self.terrace.images
        self.tower_lights=TowerLights(self.walls,self.terrace.image)
        self.images+=self.tower_lights.images
        from jumpingjack.quay_scenery import QuayScenery
        self.quay_wall=load_quay_ground(assets)
        self.images.append(self.quay_wall)
        self.quay_scenery=QuayScenery(assets,props,fitted)
        self.layers[13]=self.quay_scenery.layers
        self.images+=self.quay_scenery.images
        from jumpingjack.new_york_levels import LEVELS
        near,far=LEVELS[13].FLOORS[-2:]
        source_x=pixel((near[1]+far[0])*.5*SCALE)
        source_y=pixel((near[2]+28)*SCALE)
        self.quay_steam=QuaySteam(((source_x,source_y),),repeat=False)
        self.images+=self.quay_steam.images
        from jumpingjack.street_scenery import StreetScenery
        self.street_scenery=StreetScenery(assets,self.materials[1],rail,train,self.facades,fitted,
                                          self.gateway,self.gateway_threshold)
        self.layers[14]=self.street_scenery.layers
        self.chimney_smoke=ChimneySmoke(self.street_scenery.smoke_emitters,repeat=False)
        self.images+=self.street_scenery.images+self.chimney_smoke.images

    def horizontal(self,native,camera,level,left=0,right=1920,animation_time=0):
        far_offset=(400 if level==13 else 0)+pixel(camera*SCALE*.08)
        if level==15:self.hall_windows.draw(native,camera,far_offset,left,right)
        region_blit(native,self.far[level],-far_offset,
                    STREET_FOUNDATION_Y-self.far[level].get_height() if level==14 else 0,left=left,right=right)
        if level==15:
            self.hall_scenery.clock.draw(native,far_offset,left,right)
            self.hall_scenery.lights.draw(native,far_offset,left,right,animation_time)
        if level==13:
            self.river.draw(native,camera,animation_time)
            self.flag.draw(native,camera,animation_time)
            self.quay_scenery.lights.draw(native,'bridge',far_offset,left,right,animation_time)
        for layer in self.layers[level]:
            if level==14 and layer.ratio==ChimneySmoke.RATIO:
                # Draw behind the facade so chimney rims naturally hide the roots.
                self.chimney_smoke.draw(native,camera,animation_time,left,right)
            layer.draw(native,camera,left,right)
            if level==13:
                self.quay_scenery.lights.draw(native,layer.ratio,layer.offset(camera),left,right,animation_time)
            if level==14 and layer.ratio==.48:
                self.street_scenery.draw_lights(native,camera,animation_time,left,right)

    def background(self,canvas,camera,level_id,camera_y=0,animation_time=0):
        if level_id==16:
            offset=pixel(camera_y*SCALE*self.tower_windows.WALL_RATIO);period=self.walls[0].get_height()
            tile=offset//period;y=-(offset%period)
            while y<1080:
                index=tile%len(self.walls)
                canvas.native.blit(self.walls[index],(0,y))
                self.tower_lights.draw(canvas.native,self.tower_lights.registers[index],0,y,animation_time)
                y+=period;tile+=1
            self.tower_windows.draw(canvas.native,camera_y,animation_time)
            # The open roof begins at a fixed world height below the last ledge.
            # Its skyline is clipped by that structural edge, never by a timer.
            if camera_y<400:
                from jumpingjack.new_york_tower import SUMMIT
                height=max(0,min(1080,pixel((SUMMIT[1]+32-camera_y)*SCALE)))
                if height:canvas.native.blit(self.rooftop,(0,0),(0,400,1920,height))
                if height:self.tower_lights.skyline(canvas.native,height,animation_time)
            self.terrace.background(canvas.native,camera_y)
            return
        self.horizontal(canvas.native,camera,level_id,animation_time=animation_time)
        if level_id==13:self.quay_steam.draw(canvas.native,camera,animation_time)
        if level_id==14:
            self.street_scenery.draw_entrance(canvas.native,camera,PORTAL_X,
                                               self.gateway,self.gateway_threshold,animation_time)

    def material(self,level,kind):
        if level==13:return self.quay_wall
        if level==15 and kind=='city_floor':return self.hall_ground
        return self.materials[2 if kind=='city_stone' or level>=15 else 1]

    def platform(self,canvas,platform,camera,level_id,animation_time=0):
        if platform.kind=='city_roof':
            self.terrace.draw(canvas)
            self.tower_lights.draw(canvas.native,self.tower_lights.roof,*self.terrace.position,animation_time)
            return
        if not platform.ground:
            self.platforms.draw(canvas,platform,camera);return
        if platform.kind=='city_ceiling':return
        material=self.material(level_id,platform.kind)
        left=pixel((platform.x-camera)*SCALE);right=pixel((platform.x+platform.w-camera)*SCALE)
        top=pixel(platform.y*SCALE);bottom=min(1080,pixel((platform.y+platform.h)*SCALE))
        if right<=0 or left>=1920:return
        tw,th=material.get_size()
        first=left+max(0,(-left)//tw)*tw
        for x in range(first,min(1920,right),tw):
            for y in range(max(0,top),bottom,th):
                canvas.native.blit(material,(x,y),(0,0,min(tw,right-x),min(th,bottom-y)))

    def structure(self,canvas,platform,camera):
        if platform.kind=='city_ceiling':return
        if platform.kind=='city_wall':
            from jumpingjack.new_york_tower import SUMMIT
            self.tower_edges.draw(canvas,platform,camera,top=SUMMIT[1]+32);return
        material=self.material(16,platform.kind)
        left=pixel(platform.x*SCALE);right=pixel((platform.x+platform.w)*SCALE)
        # Texture phase follows world coordinates even when the camera clips it.
        world_top=pixel(platform.y*SCALE);visible=pixel(camera*SCALE)
        top=world_top+max(0,(visible-world_top)//180)*180
        bottom=min(pixel((platform.y+platform.h)*SCALE),visible+1080)
        for x in range(left,right,360):
            for y in range(top,bottom,180):
                canvas.native.blit(material,(x,y),(0,0,min(360,right-x),min(180,bottom-y)))
