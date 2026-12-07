"""Preloaded Bavarian scenery; absolute parallax and supported deterministic variants."""
from jumpingjack.image_loading import load_image
import pygame as pg
from functools import lru_cache
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel,ParallaxLayer
from jumpingjack.platform_sprites import SacredPlatforms
from jumpingjack.bridge_water import BridgeWater
from jumpingjack.alpine_ground import load_ground
from jumpingjack.bridge_abutments import load_abutments
from jumpingjack.castle_approach_art import CastleApproach
from jumpingjack.royal_hall_stone import RoyalHallStone
from jumpingjack.bavaria_tower_edges import BavariaTowerEdges
from jumpingjack.bavaria_tower_windows import BavariaTowerWindows
from jumpingjack.bavaria_tower_roof import BavariaTowerRoof
from jumpingjack.castle_exit import CENTER_X as CASTLE_DOOR_X

OAK_STYLE_BY_LEVEL={9:'alpine',10:'alpine',11:'royal',12:'leaf'}


def fitted(image,size):
    bounds=image.get_bounding_rect(min_alpha=32)
    if not bounds.w:raise ValueError('Empty Bavarian scenery cell')
    image=image.subsurface(bounds)
    factor=min(size[0]/image.get_width(),size[1]/image.get_height())
    return pg.transform.smoothscale(image,(max(1,round(image.get_width()*factor)),max(1,round(image.get_height()*factor))))


def cells(source,columns,rows):
    return [source.subsurface((round(c*source.get_width()/columns),round(r*source.get_height()/rows),
                round((c+1)*source.get_width()/columns)-round(c*source.get_width()/columns),
                round((r+1)*source.get_height()/rows)-round(r*source.get_height()/rows))).copy()
            for r in range(rows) for c in range(columns)]


class VariantLayer(ParallaxLayer):
    def __init__(self,name,images,numerator):
        super().__init__(name,images[0],numerator,25,True)
        object.__setattr__(self,'images',tuple(images))

    def draw(self,target,camera):
        offset=self.offset(camera);width=self.image.get_width()
        tile=offset//width;x=-(offset%width)
        while x<target.get_width():
            target.blit(self.images[tile%len(self.images)],(x,0))
            x+=width;tile+=1


class BavariaArt:
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        def opaque(name):return load_image(str(assets/name)).convert()
        def transparent(name):
            image=load_image(str(assets/name)).convert_alpha()
            if image.get_at((0,0)).a>8:raise ValueError(f'{name}: transparent background required')
            return image
        self.far={9:pg.transform.smoothscale(opaque('bavaria-alps-v1.png'),(4160,1080)),
                  10:pg.transform.smoothscale(opaque('bavaria-castle-v1.png'),(4160,1080)),
                  11:pg.transform.smoothscale(opaque('bavaria-royal-hall-v1.png'),(3840,1080))}
        materials=cells(opaque('bavaria-materials-v1.png'),3,2)
        self.stones=[pg.transform.smoothscale(material,(360,180)) for material in materials[:3]]
        self.stone=self.stones[1]
        lips=[material.subsurface((0,round(material.get_height()*.16),material.get_width(),round(material.get_height()*.30)))
              for material in materials[3:]]
        # Alpine row spacing is slightly offset; keep each complete carved slab.
        alpine_rows=((0,239),(239,431),(431,623),(623,815),(815,1024))
        self.oak_platforms={style:SacredPlatforms(assets/f'bavaria-oak-{style}-platforms-v1.png',
                                               (120,180,240,300,360),alpine_rows if style=='alpine' else None)
                            for style in ('alpine','royal','leaf')}
        self.ground_lips=[pg.transform.smoothscale(lip,(540,48)) for lip in lips]
        self.stones[0]=load_ground(assets)
        self.ground_lips[0]=self.stones[0].subsurface((0,0,self.stones[0].get_width(),32)).copy()
        self.ground_lip=self.ground_lips[1]
        outdoor=cells(transparent('bavaria-outdoor-props-v1.png'),3,2)
        self.approach=CastleApproach(assets)
        self.hall_stone=RoyalHallStone(assets)
        indoor=cells(transparent('bavaria-indoor-props-v1.png'),3,1)
        passages=cells(transparent('bavaria-passages-v1.png'),3,1)
        bridge_sheet=transparent('bavaria-stone-oak-bridge-v1.png')
        structure=pg.Surface((2565,150),pg.SRCALPHA).convert_alpha()
        for index,sprite in enumerate(cells(bridge_sheet,1,3)):
            components=pg.mask.from_surface(sprite,128).get_bounding_rects()
            bounds=max(components,key=lambda r:r.w*r.h)
            # Share the end pier across modules instead of placing two cut
            # silhouettes side by side with a transparent hairline between.
            span=pg.transform.smoothscale(sprite.subsurface(bounds),(905,150))
            structure.blit(span,(index*855,0))
        # Keep the walk line and both pit edges at their existing coordinates.
        for left in (0,structure.get_width()-96):
            structure.blit(self.stones[0],(left,0),(0,0,96,150))
        pg.draw.line(structure,(176,132,69),(96,0),(2468,0),2)
        self.bridge_abutments=load_abutments(assets,self.stones[0])
        structure.blit(self.bridge_abutments[0],(0,0))
        structure.blit(self.bridge_abutments[1],(structure.get_width()-self.bridge_abutments[1].get_width(),0))
        self.bridge_water=BridgeWater(structure,opaque('bavaria-alpine-stream-v1.png'))
        self.bridge=pg.Surface(structure.get_size(),pg.SRCALPHA).convert_alpha()
        # Water is supplied entirely by its animated alpha contour. A static
        # opaque band here would show through above the receding wave edge.
        self.bridge.blit(structure,(0,0))
        self.tower_door=fitted(passages[1],(840,870))
        self.layers={}
        for level in (9,10,11):
            planes=[]
            for numerator,base,height in ((6,865,460),(12,915,710)):
                if level==9:base=922 if numerator==6 else 942
                backing=self.stones[1]
                if level==9:
                    backing=pg.transform.smoothscale(self.stones[0].subsurface((0,32,1440,208)),(720,180)).convert_alpha()
                    tint=pg.Surface(backing.get_size(),pg.SRCALPHA)
                    tint.fill((115,128,105,125) if numerator==6 else (83,96,68,95))
                    backing.blit(tint,(0,0))
                    # A distant bank fades into the landscape; its top must
                    # not read as a second walkable ledge behind the hero.
                    fade=pg.Surface(backing.get_size(),pg.SRCALPHA);fade.fill((255,255,255,255))
                    for y in range(8):pg.draw.line(fade,(255,255,255,round(255*y/7)),(0,y),(719,y))
                    backing.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
                variants=[]
                for variant in range(3):
                    if level==10:
                        variants.append(self.approach.make_plane(outdoor,numerator,variant,fitted))
                        continue
                    if level==11:
                        variants.append(self.hall_stone.make_plane(indoor[variant],numerator,fitted))
                        continue
                    plane=pg.Surface((2880,1080),pg.SRCALPHA).convert_alpha()
                    # Level 09 retains its rooted trees and alpine rocks.
                    prop=fitted(outdoor[variant],(900,height))
                    plane.blit(prop,(150,base-prop.get_height()+8))
                    other=fitted(outdoor[5 if variant!=1 else 0],(500,height*.6))
                    plane.blit(other,(1910,base-other.get_height()+8))
                    # The supporting strip travels and rounds with its props.
                    for x in range(0,2880,backing.get_width()):
                        for y in range(base,1080,backing.get_height()):plane.blit(backing,(x,y))
                    variants.append(plane)
                planes.append(VariantLayer(f'bavaria-{level}-{numerator}',variants,numerator))
            self.layers[level]=planes
        gate=transparent('bavaria-gateway-v1.png')
        self.gateway=fitted(gate,(1400,980))
        # Broad threshold remains in gameplay coordinates; the endpoint is inside its arch.
        self.gate_left=CASTLE_DOOR_X-self.gateway.get_width()/SCALE/2
        self.tower_wall=pg.transform.smoothscale(opaque('bavaria-tower-wall-v1.png'),(1920,1280))
        self.tower_wall=self.vertical_seam(self.tower_wall)
        self.tower_windows=BavariaTowerWindows(opaque('bavaria-tower-exterior-v1.png'),self.tower_wall)
        self.tower_wall=self.tower_windows.wall
        self.tower_edges=BavariaTowerEdges(assets)
        self.tower_roof=BavariaTowerRoof(assets)
        self.images=list(self.far.values())+[*self.stones,*self.ground_lips,self.gateway,self.tower_wall,
                                           self.bridge,self.tower_door]
        self.images += [image for bank in self.oak_platforms.values() for image in bank.images]
        self.images += self.bridge_water.images
        self.images += self.approach.images
        self.images += self.hall_stone.images
        self.images += self.tower_edges.images
        self.images += self.tower_windows.images
        self.images += self.tower_roof.images
        self.images += [image for layers in self.layers.values() for layer in layers for image in layer.images]

    @staticmethod
    def vertical_seam(image):
        band=128;period=image.get_height()-band
        result=image.subsurface((0,0,image.get_width(),period)).copy()
        for y in range(band):
            row=image.subsurface((0,period+y,image.get_width(),1)).copy()
            row.set_alpha(round(255*(1-y/(band-1))))
            result.blit(row,(0,y))
        return result

    @staticmethod
    def vertical_tiles(native,image,camera,ratio,top=0):
        offset=pixel(camera*SCALE*ratio)%image.get_height()
        for y in range(-offset,1080,image.get_height()):
            begin=max(y,top);end=min(y+image.get_height(),1080)
            if end>begin:native.blit(image,(0,begin),(0,begin-y,image.get_width(),end-begin))

    def background(self,canvas,camera,level_id,camera_y=0):
        if level_id==12:
            self.tower_windows.draw(canvas.native,camera_y)
            from jumpingjack.bavaria_tower import SUMMIT
            boundary=max(0,min(1080,pixel((SUMMIT[1]+32-camera_y)*SCALE)))
            self.vertical_tiles(canvas.native,self.tower_wall,camera_y,.08,top=boundary)
            self.tower_roof.background(canvas.native,camera_y)
            return
        if level_id==11:
            image=self.far[11];offset=pixel(camera*SCALE*.08)
            canvas.native.blit(image,(-offset,0))
        else:
            # Initial crop exposes the distant castle immediately, with no panorama wrap.
            canvas.native.blit(self.far[level_id],(-400-pixel(camera*SCALE*.08),0))
        for layer in self.layers[level_id]:layer.draw(canvas.native,camera*SCALE)
        if level_id==10:
            # The doorway and its masonry share the playable floor and scroll at 1:1.
            x=pixel((self.gate_left-camera)*SCALE)
            y=pixel((440-camera_y)*SCALE)-self.gateway.get_height()+8
            canvas.native.blit(self.gateway,(x,y))
        elif level_id==11:
            x=pixel((14300-camera)*SCALE)-self.tower_door.get_width()//2
            canvas.native.blit(self.tower_door,(x,pixel(620*SCALE)-self.tower_door.get_height()+8))

    def platform(self,canvas,platform,camera,level_id):
        if platform.kind=='bavarian_roof':
            self.tower_roof.draw(canvas);return
        if platform.kind=='bavarian_ceiling':return
        if platform.kind=='bavarian_bridge':
            canvas.native.blit(self.bridge,(pixel((platform.x-camera)*SCALE),pixel(platform.y*SCALE)))
            return
        if not platform.ground:
            self.oak_platforms[OAK_STYLE_BY_LEVEL[level_id]].draw(canvas,platform,camera)
            return
        style=0 if 'rock' in platform.kind else 2 if 'oak' in platform.kind else 1
        left=pixel((platform.x-camera)*SCALE);right=pixel((platform.x+platform.w-camera)*SCALE)
        if right<0 or left>1920:return
        top=pixel(platform.y*SCALE)
        bottom=min(pixel((platform.y+platform.h)*SCALE),1080)
        # Keep the masonry phase tied to the floor, including offscreen tiles.
        # Starting at screen x=0 would pin the lower strip to the viewport.
        tile=self.approach.ground if level_id==10 else self.hall_stone.ground if level_id==11 else self.stones[style];tile_w,tile_h=tile.get_size()
        first=left+max(0,(-left)//tile_w)*tile_w
        for x in range(first,min(1920,right),tile_w):
            width=min(tile_w,right-x,1920-x)
            for y in range(max(0,top),bottom,tile_h):
                canvas.native.blit(tile,(x,y),(0,0,width,min(tile_h,bottom-y)))
        lip=self.approach.lip if level_id==10 else self.hall_stone.lip if level_id==11 else self.ground_lips[style];lip_w,lip_h=lip.get_size()
        for x in range(left,right,lip_w):
            if -lip_w<x<1920:canvas.native.blit(lip,(x,top),(0,0,min(lip_w,right-x),lip_h))

    def water(self,canvas,platform,camera,time):
        self.bridge_water.draw(canvas,platform,camera,time)

    def structure(self,canvas,platform,camera):
        if platform.kind=='bavarian_ceiling':return
        if platform.kind=='bavarian_wall':
            self.tower_edges.draw(canvas,platform,camera);return
        left=pixel(platform.x*SCALE);right=pixel((platform.x+platform.w)*SCALE)
        top=max(pixel(platform.y*SCALE),pixel(camera*SCALE))
        bottom=min(pixel((platform.y+platform.h)*SCALE),pixel(camera*SCALE)+1080)
        for x in range(left,right,360):
            for y in range(top,bottom,180):
                stone=self.stones[2 if y/SCALE<4900 else 1]
                canvas.native.blit(stone,(x,y),(0,0,min(360,right-x),min(180,bottom-y)))
        if platform.kind=='bavarian_floor':
            for x in range(left,right,540):canvas.native.blit(self.ground_lip,(x,pixel(platform.y*SCALE)),(0,0,min(540,right-x),48))
