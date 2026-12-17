"""East River scenery, with surfaces and layers prepared during loading."""
import pygame as pg
from jumpingjack import sewer_levels
from jumpingjack.gpu_render import DesignCanvas, NativeCanvas, SCALE
from jumpingjack.image_loading import load_image
from jumpingjack.rendering import pixel
from jumpingjack.secret_olympus_art import fractured_banks
from jumpingjack.sewer_water import SewerWater
from jumpingjack.street_lights import LampLights


# Amber lamp glass in the 836 × 471 proofs. The surrounding brick, grilles
# and pump housings are excluded by the fixture masks.
SEWER_LAMPS={
    2:((70,218,7,10),(211,250,4,5),(242,244,4,5),(287,258,4,5),
       (347,226,7,10),(468,245,4,6),(495,258,4,5),(535,266,4,5),
       (641,260,4,5),(724,227,7,10),(781,253,4,5),(809,247,4,5)),
    3:((47,166,7,8),(214,106,7,8),(367,166,7,9),(415,192,4,5),
       (440,205,4,5),(453,212,4,5),(465,218,4,5),(533,200,4,5),
       (671,138,9,10),(798,223,6,6),(820,235,4,5),(832,245,4,5)),
}


class SewerArt:
    HORIZONTAL_RATIO=.18
    VERTICAL_RATIO=.20
    NAMES=('descente','collecteur','pompes','remontee')
    STANCHIONS=(177,310,490,636,808,1020,1138)

    def __init__(self,assets,city,platform_factory,rims):
        from jumpingjack.new_york_levels import LEVELS as CITY

        self.images=[]
        self.backdrops={}
        self.water={}
        self.lights={}
        for stage,config in sewer_levels.LEVELS.items():
            path=assets/'sewers'/f'{self.NAMES[stage-1]}.jpg'
            source=load_image(path).convert()
            width=1920+pixel((config.LENGTH-1280)*SCALE*self.HORIZONTAL_RATIO)
            height=1080+pixel((config.HEIGHT-720)*SCALE*self.VERTICAL_RATIO)
            backdrop=pg.transform.smoothscale(source,(width,height))
            self.backdrops[stage]=backdrop
            self.images.append(backdrop)
            if not config.vertical:
                self.water[stage]=SewerWater(backdrop,stage)
                self.images.extend(self.water[stage].images)
                sx=source.get_width()/836
                sy=source.get_height()/471
                lamps=[(x*sx,y*sy,rx*sx,ry*sy) for x,y,rx,ry in SEWER_LAMPS[stage]]
                self.lights[stage]=LampLights(source,backdrop,lamps,phase=stage,bake=f'sewer-lamps-{stage}')
                self.images.extend(self.lights[stage].images)

        # Compose the real quay without the HUD or actors. The geometry,
        # river and supported scenery match the view across the hole.
        native=NativeCanvas()
        canvas=DesignCanvas(native)
        camera=sewer_levels.ENTRY_CAMERA
        city.horizontal(native,camera,13)
        for platform in CITY[13].build(platform_factory)[0]:
            city.platform(canvas,platform,camera,13)
        rims.draw(canvas,13,camera)
        self.mouth=native.surface.convert_alpha()
        lip=pixel(620*SCALE)
        left=pixel((sewer_levels.ENTRY_LEFT-camera)*SCALE)
        right=pixel((sewer_levels.ENTRY_RIGHT-camera)*SCALE)
        # The dark core of the opening reveals the shaft behind the two
        # existing stone banks. The rim itself remains exactly as at the quay.
        for y in range(lip,1080):
            depth=(y-lip)/(1080-lip)
            for x in range(1920):
                part=depth
                if left<x<right:
                    inside=min(1.,(x-left)/28,(right-x)/28)
                    part=max(depth,min(1.,(y-lip)/48)*inside)
                color=self.mouth.get_at((x,y))
                color.a=round(255*(1-part*part*(3-2*part)))
                self.mouth.set_at((x,y),color)
        self.images.append(self.mouth)

        self.floor=city.quay_wall
        self.banks={}
        self.pits={}
        self.prepare_banks()
        self.blades=city.platforms
        self.outlet=self.prepare_outlet()
        self.images.append(self.outlet)
        self.post=pg.Surface((18,180),pg.SRCALPHA).convert_alpha()
        self.post.fill((28,32,36,255))
        self.post.fill((61,67,72,255),(3,0,9,180))
        self.post.fill((98,92,81,255),(4,0,2,180))
        for y in (16,63,106,155):
            pg.draw.circle(self.post,(157,130,89),(8,y),2)
        self.images.append(self.post)
        self.ledges={}
        atlas=city.platforms.atlas
        for config in sewer_levels.LEVELS.values():
            for _,_,width in config.LEDGES:
                if width in self.ledges:
                    continue
                area=city.platforms.areas.get(('city_steel',width),city.platforms.areas['city_steel',360])
                cap=pg.transform.smoothscale(atlas.subsurface(area),(pixel(width*SCALE),48))
                # The consoles extend down from both ends of the landing.
                image=pg.Surface((cap.get_width(),99),pg.SRCALPHA).convert_alpha()
                for x,direction in ((9,1),(cap.get_width()-10,-1)):
                    points=((x,31),(x+50*direction,31),(x,87))
                    pg.draw.polygon(image,(30,34,38),points)
                    pg.draw.line(image,(105,106,108),points[1],points[2],4)
                    pg.draw.circle(image,(139,119,89),(x+8*direction,46),3)
                image.blit(cap,(0,0))
                self.ledges[width]=image
                self.images.append(image)

    def prepare_banks(self):
        """Fit the coping and damp fracture faces to the actual sewer banks."""
        tile_width,tile_height=self.floor.get_size()
        height=300
        stone=pg.Surface((tile_width,height)).convert()
        stone.blit(self.floor,(0,0))
        stone.blit(self.floor,(0,tile_height),(0,16,tile_width,height-tile_height))
        for stage in (2,3):
            floors=sewer_levels.LEVELS[stage].FLOORS
            for index,(left,right,_) in enumerate(floors):
                width=pixel((right-left)*SCALE)
                bank=pg.Surface((width,height),pg.SRCALPHA).convert_alpha()
                for x in range(0,width,tile_width):
                    bank.blit(stone,(x,0))
                fractured_banks(bank,stone,stage*19+index,index>0,index<len(floors)-1)
                for y in range(17,height):
                    damp=min(1.,(y-17)/128)
                    shade=tuple(round(255-damp*loss) for loss in (67,48,54))
                    bank.fill(shade,(0,y,width,1),special_flags=pg.BLEND_RGB_MULT)
                self.banks[stage,left]=bank
                self.images.append(bank)
            self.pits[stage]=tuple((a[1],b[0],a[2]) for a,b in zip(floors,floors[1:]))
        # A soft shadow reaches under each fractured face, with the moving
        # water still visible on the inside of the opening.
        width=max(pixel((right-left)*SCALE) for pits in self.pits.values() for left,right,_ in pits)+192
        self.pit_shade=pg.Surface((width,150),pg.SRCALPHA).convert_alpha()
        for y in range(150):
            depth=y/149
            pg.draw.line(self.pit_shade,(4,15,17,round(195*depth**1.25)),(0,y),(width-1,y))
        self.images.append(self.pit_shade)

    def pit_water(self,native,stage,camera):
        for left,right,y in self.pits[stage]:
            x=pixel((left-camera)*SCALE)-96
            end=pixel((right-camera)*SCALE)+96
            visible_left=max(0,x)
            visible_right=min(1920,end)
            if visible_left<visible_right:
                native.blit(self.pit_shade,(visible_left,pixel(y*SCALE)),
                            (visible_left-x,0,visible_right-visible_left,150))

    def prepare_outlet(self):
        """A low iron service gate leading off the right edge of the shaft."""
        width,height=255,202
        gate=pg.Surface((width,height),pg.SRCALPHA).convert_alpha()
        span=self.floor.get_height()
        for y in range(0,height,span):
            gate.blit(self.floor,(0,y),(0,0,width,min(span,height-y)))
        # A cropped right jamb continues beyond the edge of the viewport.
        mask=pg.Surface((width,height),pg.SRCALPHA)
        pg.draw.rect(mask,(255,255,255,255),(0,0,width+80,height+20),border_top_left_radius=70)
        gate.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        for inset,shade in ((12,(62,63,61)),(17,(139,115,76)),(23,(38,40,41)),(29,(12,17,20))):
            pg.draw.rect(gate,shade,(inset,inset,width+80,height+30),
                         border_top_left_radius=70-inset)
        for i in range(10,0,-1):
            tone=round(34*(1-i/11))
            pg.draw.ellipse(gate,(12+tone,17+tone//2,20+tone//5),
                            (140-i*7,39,160+i*14,154))
        for y in (70,104,138,172):
            pg.draw.circle(gate,(171,139,92),(19,y),3)
        for step in (0,1):
            x=119+28*step
            pg.draw.lines(gate,(235,178,89),False,((x,119),(x+14,132),(x,145)),3)
        return gate

    def structure(self,native,stage,camera,vertical):
        if stage not in (1,4):
            return
        config=sewer_levels.LEVELS[stage]
        top=max(pixel(780*SCALE) if stage==1 else 0,pixel(vertical*SCALE))
        bottom=min(pixel(config.BASE_Y*SCALE),pixel((vertical+720)*SCALE))
        for world_x in self.STANCHIONS:
            x=pixel((world_x-camera)*SCALE)-9
            for tile in range(top-top%180,bottom,180):
                y=max(top,tile)
                native.blit(self.post,(x,y),(0,y-tile,18,min(tile+180,bottom)-y))

    def horizontal_support(self,native,platform,camera):
        y=pixel(platform.y*SCALE)+30
        bottom=pixel(708*SCALE)
        for anchor in (platform.x+22,platform.x+platform.w-22):
            x=pixel((anchor-camera)*SCALE)-9
            for top in range(y,bottom,180):
                native.blit(self.post,(x,top),(0,0,18,min(180,bottom-top)))

    def background(self,native,stage,camera=0.,vertical=0.,time=0.):
        image=self.backdrops[stage]
        x=min(image.get_width()-1920,pixel(camera*SCALE*self.HORIZONTAL_RATIO))
        y=min(image.get_height()-1080,pixel(vertical*SCALE*self.VERTICAL_RATIO))
        native.blit(image,(0,0),(x,y,1920,1080))
        if stage in self.water:
            self.water[stage].draw(native,x,time)
            self.lights[stage].draw(native,-x,0,time)
            self.pit_water(native,stage,camera)
        if stage==1 and vertical<720:
            native.blit(self.mouth,(0,-pixel(vertical*SCALE)))
        if stage==1:
            floor=pixel((sewer_levels.LEVELS[1].BASE_Y-vertical)*SCALE)
            if 0<floor<1080+self.outlet.get_height():
                native.blit(self.outlet,(1920-self.outlet.get_width(),floor-self.outlet.get_height()))

    def platform(self,native,platform,camera,vertical=0.,*,stage):
        if platform.kind=='sewer_wall':
            return
        if platform.y<vertical-140 or platform.y>vertical+720:
            return
        left=pixel((platform.x-camera)*SCALE)
        right=left+pixel(platform.w*SCALE)
        y=pixel(platform.y*SCALE)
        if right<=0 or left>=1920:
            return
        if not platform.ground:
            if platform.spiked:
                native.blit(self.blades.spiked_atlas,(left,y),self.blades.spiked_areas[platform.kind,platform.w])
            else:native.blit(self.ledges[platform.w],(left,y))
            return
        if stage in self.pits:
            bank=self.banks[stage,platform.x]
            start=max(0,left)
            end=min(1920,right)
            native.blit(bank,(start,y),(start-left,0,end-start,bank.get_height()))
            return
        tile=self.floor.get_width()
        for x in range(left+max(0,-left//tile)*tile,min(right,1920),tile):
            native.blit(self.floor,(x,y),(0,0,min(tile,right-x),self.floor.get_height()))
