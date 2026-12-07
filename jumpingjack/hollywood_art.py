"""Hollywood scenery and blade atlases prepared before gameplay, never in draw."""
from jumpingjack.image_loading import load_image
from functools import lru_cache
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.bavaria_art import cells,fitted
from jumpingjack.new_york_art import CityLayer,CityPlatforms,region_blit
from jumpingjack.hollywood_levels import LEVELS

STYLES=('film_marquee','film_wood','film_catwalk')


def scenery_objects(source):
    """Keep all six complete silhouettes despite unequal generated cell widths."""
    bounds=sorted(pg.mask.from_surface(source,96).get_bounding_rects(),key=lambda r:r.w*r.h,reverse=True)[:6]
    if len(bounds)!=6:raise ValueError('Hollywood scenery needs six complete objects')
    bounds.sort(key=lambda r:(r.centery>=source.get_height()/2,r.x))
    return [source.subsurface(r.inflate(4,4).clip(source.get_rect())).copy() for r in bounds]


def supported_sprite(image,material,depth,rock=False):
    """Extend only actual feet into foundations; preserve gaps between supports.

    Return the original baseline separately: the extra depth must not lift the
    building when the camera or the foreground pit uncovers its foundations.
    """
    bounds=image.get_bounding_rect(min_alpha=96)
    baseline=bounds.bottom
    result=pg.Surface((image.get_width(),baseline+depth),pg.SRCALPHA).convert_alpha()
    # Architectural objects have discrete contact patches at their lowest edge.
    # Rocks use each column's underside, continuing the whole rocky mass down.
    band=max(8,min(24,round(bounds.h*.045)))
    mask=pg.mask.from_surface(image,96)
    contacts=[]
    for x in range(bounds.left,bounds.right):
        floor=next((y+1 for y in range(baseline-1,bounds.top-1,-1) if mask.get_at((x,y))),None)
        if floor is not None and (rock or floor>=baseline-band):contacts.append((x,floor))
    if not contacts:raise ValueError('Hollywood scenery without a supported foot')
    # Tile the native foundation material before masking it to the contact
    # columns. It is neither a stretched fringe nor a full-width bottom band.
    backing=pg.Surface(result.get_size(),pg.SRCALPHA).convert_alpha()
    tw,th=material.get_size()
    for x in range(0,backing.get_width(),tw):
        for y in range(max(0,bounds.top if rock else baseline-band),backing.get_height(),th):
            backing.blit(material,(x,y))
    footprint=pg.Surface(result.get_size(),pg.SRCALPHA)
    for x,floor in contacts:
        pg.draw.line(footprint,(255,255,255,255),(x,max(0,floor-6)),(x,result.get_height()-1))
    backing.blit(footprint,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    result.blit(backing,(0,0));result.blit(image,(0,0))
    return result,baseline


def boulevard_plinth(panel,stone,variant,top=930):
    """One continuous terrace, with shared courses across every panel boundary.

    The building entrances meet its coping at their original baseline. All
    assembly is done during loading, on the buildings' own parallax plane.
    """
    width,height=panel.get_size()
    # Individual ashlar blocks retain the facade's actual ivory stone grain.
    # 240 divides the panel width: staggered joints continue across all joins.
    for row,y in enumerate(range(top,height,48)):
        shift=120 if row%2 else 0
        for column,x in enumerate(range(-shift,width,240)):
            block=stone.copy()
            shade=(column+row*3+variant*2)%5
            glaze=pg.Surface(block.get_size(),pg.SRCALPHA)
            glaze.fill((116,85,53,shade*7+10))
            block.blit(glaze,(0,0))
            panel.blit(block,(x,y))
            pg.draw.line(panel,(159,131,98),(x,y),(x+239,y),2)
            pg.draw.line(panel,(169,139,104),(x,y),(x,y+47),2)
            pg.draw.line(panel,(233,211,175),(x+2,y+2),(x+237,y+2))
    # A restrained cornice unifies the different source-image footings.
    pg.draw.rect(panel,(124,100,74),(0,top,width,7))
    pg.draw.rect(panel,(222,197,159),(0,top+2,width,3))
    pg.draw.rect(panel,(192,164,126),(0,top+7,width,7))
    # Broad recessed bays alternate with paired piers and quiet plain masonry.
    # Decorations stay clear of panel edges, leaving the coping uninterrupted.
    for bay in range(4):
        x=180+bay*720
        if (bay+variant)%3==0:
            pg.draw.rect(panel,(146,120,88),(x,top+30,264,90),3)
            pg.draw.rect(panel,(70,79,70),(x+9,top+39,246,72))
            for bar in range(x+18,x+255,18):
                pg.draw.line(panel,(155,133,85),(bar,top+43),(bar,top+105),3)
            pg.draw.line(panel,(166,140,92),(x+13,top+74),(x+251,top+74),3)
        elif (bay+variant)%3==1:
            for pier in (x,x+252):
                panel.blit(stone,(pier,top+16),(0,0,30,48))
                panel.blit(stone,(pier,top+64),(0,0,30,48))
                pg.draw.rect(panel,(186,157,117),(pier-5,top+15,40,6))
                pg.draw.line(panel,(146,119,88),(pier+30,top+22),(pier+30,top+113),2)


class HollywoodArt:
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        def opaque(name):return load_image(str(assets/name)).convert()
        def alpha(name):
            image=load_image(str(assets/name)).convert_alpha()
            if image.get_at((0,0)).a>8:raise ValueError(f'{name}: expected alpha transparency')
            return image
        self.day=pg.transform.smoothscale(opaque('hollywood-hills-v1.png'),(4160,1080))
        # Keep the panorama's 3:1 proportions; crop quiet sky rather than
        # stretching the villas horizontally to the legacy panorama width.
        golden=pg.transform.smoothscale(opaque('hollywood-golden-hills-v1.png'),(3900,1300))
        self.golden_day=golden.subsurface((0,220,3900,1080)).copy()
        if self.golden_day.get_width()<1920+pixel((LEVELS[17].LENGTH-1280)*SCALE*.08):
            raise ValueError('Golden Age panorama does not cover level 17')
        self.sunset=pg.transform.smoothscale(opaque('hollywood-sunset-v1.png'),(4160,1080))
        self.platforms=CityPlatforms(alpha('hollywood-platforms-v1.png'),alpha('platform-spike-v1.png'),STYLES)
        self.materials=[]
        for source in cells(opaque('hollywood-materials-v1.png'),4,1):
            # Coping stays at the top; lower tiles never repeat the surface band.
            tile=pg.transform.smoothscale(source,(540,300))
            self.materials.append((tile,tile.subsurface((0,80,540,220)).copy()))
        boulevard=[alpha(f'hollywood-golden-{name}-v1.png')
                   for name in ('cinema','spanish','deco','palms','gateway','booth')]
        boulevard_palms=[boulevard[3],alpha('hollywood-golden-palms-fan-v2.png'),
                         alpha('hollywood-golden-palms-date-v1.png'),alpha('hollywood-golden-palms-triple-v2.png')]
        # Seven locations, seven different facades. Keep the three originals at
        # their first appearance and replace all subsequent repeated buildings.
        boulevard_facades=[boulevard[1],boulevard[0],boulevard[2]]+[
            alpha(f'hollywood-golden-{name}-v1.png')
            for name in ('music','streamline','costumes','studio-offices')]
        boulevard_layout=((0,1),(2,3),(4,5),(None,6))
        boulevard_heights=(740,880,660,740,880,660,880)
        # A clean ashlar patch from the cinema itself matches all three facades
        # better than the boulevard's dark playable-ground foundation material.
        boulevard_stone=pg.transform.smoothscale(boulevard[0].subsurface((90,1107,110,38)),(240,48))
        backlot=scenery_objects(alpha('hollywood-backlot-v2.png'))
        hillside=scenery_objects(alpha('hollywood-hillside-v2.png'))
        self.layers={i:[] for i in LEVELS}
        self.props={i:[] for i in LEVELS}
        def place(panel,image,x,base,material):
            grounded,baseline=supported_sprite(image,material,panel.get_height()-base+48)
            panel.blit(grounded,(x,base-baseline))
        # The boulevard has one architectural terrace; the backlot retains
        # separate foundations and the open space between its technical props.
        for level,sources in ((17,boulevard),(18,backlot)):
            panels=[]
            for variant in range(4 if level==17 else 3):
                panel=pg.Surface((2880,1080),pg.SRCALPHA).convert_alpha()
                if level==17:
                    # The low garden wall joins the visible facade plinths,
                    # behind entrances and planters rather than across them.
                    boulevard_plinth(panel,boulevard_stone,variant,866)
                for slot in range(2):
                    # A fourth, open composition gives the terrain-plane studio
                    # gateway its own courtyard instead of a sliding facade.
                    if level==17 and variant==3 and slot==0:continue
                    index=boulevard_layout[variant][slot] if level==17 else (variant+slot)%3
                    height=boulevard_heights[index] if level==17 else 760
                    prop=fitted((boulevard_facades if level==17 else sources)[index],(1040,height))
                    left=slot*1480+60
                    if level==17 and variant==0 and slot==0:left+=400
                    place(panel,prop,left,930,self.materials[0 if level==17 else 1][1])
                if level==17:
                    # One distinct planting per panel: paired date palms, fan
                    # palm, broad dwarf date palm, then three slender trunks.
                    palm=fitted(boulevard_palms[variant],((320,700),(340,640),(440,430),(350,680))[variant])
                    place(panel,palm,(1160,1110,1070,1160)[variant],930,self.materials[0][1])
                    boulevard_plinth(panel,boulevard_stone,variant)
                else:
                    lamp=fitted(backlot[4],(240,680))
                    place(panel,lamp,1190,930,self.materials[1][1])
                panels.append(panel)
            self.layers[level].append(CityLayer(panels,.48))
        # Soundstage panels have actual masked openings: the distant landscape
        # moves behind them at .08, the surrounding wall and frame at .24.
        stage_sources=cells(opaque('hollywood-stage-v1.png'),3,1)
        stage_panels=[]
        for index,source in enumerate(stage_sources):
            panel=pg.transform.smoothscale(source,(2880,1080)).convert_alpha()
            opening=pg.Rect(1690 if index!=1 else 420,330,540,600)
            pg.draw.rect(panel,(0,0,0,0),opening)
            pg.draw.rect(panel,(62,76,78),opening.inflate(24,24),12)
            pg.draw.line(panel,(177,151,101),opening.topleft,opening.topright,5)
            pg.draw.line(panel,(177,151,101),opening.bottomleft,opening.bottomright,5)
            stage_panels.append(panel)
        originals=[image.copy() for image in stage_panels]
        for index,panel in enumerate(stage_panels):
            for x in range(96):
                column=originals[index-1].subsurface((2880-96+x,0,1,1080)).copy()
                column.set_alpha(round(255*(1-x/95)))
                panel.blit(column,(x,0))
        self.layers[19].append(CityLayer(stage_panels,.24))
        panels=[]
        for variant in range(3):
            panel=pg.Surface((2880,1080),pg.SRCALPHA).convert_alpha()
            palace=fitted(backlot[5],(1000,760))
            place(panel,palace,100+variant*150,930,self.materials[1][1])
            lamp=fitted(backlot[4],(230,700))
            place(panel,lamp,2280,930,self.materials[1][1])
            panels.append(panel)
        self.layers[19].append(CityLayer(panels,.48))
        # One geographically anchored sign, not repeated in panorama tiles.
        sign_source=alpha('hollywood-sign-v1.png')
        self.sign=fitted(sign_source,(1600,860))
        distant_sign=fitted(sign_source,(300,140))
        # The miniature landmark belongs to the distant hillside panorama.
        # Blend only its rocky bottom into that continuous terrain, rather than
        # adding a vertical foreground-like rock pillar underneath it.
        fade=pg.Surface(distant_sign.get_size(),pg.SRCALPHA)
        fade.fill((255,255,255,255))
        height=distant_sign.get_height();band=min(24,height//4)
        for row in range(band):
            pg.draw.line(fade,(255,255,255,round(255*(band-1-row)/max(1,band-1))),
                         (0,height-band+row),(distant_sign.get_width()-1,height-band+row))
        distant_sign.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        self.day.blit(distant_sign,(2100,860-height))
        self.sign,self.sign_baseline=supported_sprite(self.sign,self.materials[3][1],500,rock=True)
        # Finish the exposed left end with a sloping rocky shoulder instead of
        # a vertical extrusion. Keep the letters and their geographic position.
        slope=fitted(alpha('hollywood-sign-left-slope-v1.png'),(560,560))
        left_extension=420
        sign_width=self.sign.get_width()
        joined=pg.Surface((sign_width+left_extension,self.sign.get_height()),pg.SRCALPHA).convert_alpha()
        joined.blit(slope,(0,self.sign_baseline-450))
        # Blend only the old rocky foot into the new shoulder. Metal supports
        # and letters retain their original alpha and remain fully intact.
        seam=pg.Surface(self.sign.get_size(),pg.SRCALPHA)
        seam.fill((255,255,255,255))
        for y in range(self.sign_baseline-220,self.sign.get_height()):
            strength=min(1,(y-(self.sign_baseline-220))/48)
            for x in range(96):
                seam.set_at((x,y),(255,255,255,round(255*(1-strength*(1-x/95)))))
        self.sign.blit(seam,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        joined.blit(self.sign,(left_extension,0))
        self.sign=joined
        self.sign_pivot_x=left_extension+sign_width//2
        self.sign_anchor=3720.
        self.gateway=fitted(boulevard[4],(900,740))
        self.stage_gate=fitted(backlot[2],(1050,700))
        self.props[17].append((LEVELS[17].LENGTH-660,620,self.gateway))
        self.props[18].append((LEVELS[18].LENGTH-740,620,self.stage_gate))
        for level in (17,18):
            self.props[level].append((80,620,fitted(boulevard[5] if level==17 else backlot[2],(430,400))))
        # Close hill structures are on the terrain plane, on supported ground.
        for index,(a,_b,y) in enumerate(LEVELS[20].FLOORS):
            if index in (0,2,4,6):
                image=fitted(hillside[3],(240,630))
                self.props[20].append((a+380,y,image))
            if index in (1,3,5):
                image=fitted(hillside[5],(500,360))
                self.props[20].append((a+650,y,image))
        self.lookout=fitted(hillside[4],(1400,230))
        self.props[20].append((13900,420,self.lookout))
        self.rocks=[fitted(hillside[i],(1800,660)) for i in (1,2)]
        self.rocks=[supported_sprite(image,self.materials[3][1],400,rock=True) for image in self.rocks]
        self.props={level:[(x,y,*supported_sprite(image,self.materials[0 if level==17 else 3 if level==20 else 1][1],360))
                           for x,y,image in props] for level,props in self.props.items()}
        self.images=[self.day,self.golden_day,self.sunset,self.platforms.atlas,self.platforms.spiked_atlas,self.sign,
                     *(image for image,_ in self.rocks)]
        self.images += [image for pair in self.materials for image in pair]
        self.images += [image for layers in self.layers.values() for layer in layers for image in layer.images]
        self.images += [image for props in self.props.values() for _,_,image,_ in props]

    def background(self,canvas,camera,level,camera_y=0,animation_time=0):
        native=canvas.native
        far=self.golden_day if level==17 else self.sunset if level in (19,20) else self.day
        region_blit(native,far,-pixel(camera*SCALE*.08))
        if level==20:
            # Isolated irregular rock silhouettes behind the terrain; no stripe.
            for index,(image,baseline) in enumerate(self.rocks):
                x=pixel((index*1450-camera*.24)*SCALE)
                native.blit(image,(x,1080-baseline-pixel(camera_y*SCALE*.24)))
            x=pixel((self.sign_anchor-camera*.24)*SCALE)-self.sign_pivot_x
            # The rocky lower silhouette continues behind the playable cliff,
            # so neither the sign nor its hillside hangs over the city/sky.
            native.blit(self.sign,(x,1000-self.sign_baseline-pixel(camera_y*SCALE*.24)))
        for layer in self.layers[level]:layer.draw(native,camera)
        for x,y,image,baseline in self.props[level]:
            left=pixel((x-camera)*SCALE)-image.get_width()//2
            if left<1920 and left+image.get_width()>0:
                native.blit(image,(left,pixel((y-camera_y)*SCALE)-baseline))

    def platform(self,canvas,platform,camera,level):
        if not platform.ground:
            self.platforms.draw(canvas,platform,camera);return
        top_tile,body=self.materials[level-17]
        left=pixel((platform.x-camera)*SCALE);right=pixel((platform.x+platform.w-camera)*SCALE)
        top=pixel(platform.y*SCALE);bottom=pixel((platform.y+platform.h)*SCALE)
        if right<=0 or left>=1920:return
        width=top_tile.get_width()
        first=left+max(0,(-left)//width)*width
        for x in range(first,min(1920,right),width):
            w=min(width,right-x)
            canvas.native.blit(top_tile,(x,top),(0,0,w,min(top_tile.get_height(),bottom-top)))
            for y in range(top+top_tile.get_height(),bottom,body.get_height()):
                canvas.native.blit(body,(x,y),(0,0,w,min(body.get_height(),bottom-y)))
