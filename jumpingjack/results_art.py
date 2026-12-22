"""Prepared victory ornaments, native HD panels, digits and cinematic stages."""
import random
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.gpu_render import NativeCanvas,DesignCanvas,SCALE
from jumpingjack.portability import bundled_font

THEMES=(
    ((10,31,37),(235,188,94)),
    ((18,36,43),(233,204,141)),
    ((20,32,29),(221,188,111)),
    ((12,27,40),(224,194,127)),
    ((29,24,34),(246,189,104)),
)
A_BUTTONS=((305,640,310,48),(655,640,310,48))
C_BUTTONS=((786,628,214,48),(1018,628,214,48))


def buttons(boss):return [pg.Rect(r) for r in (C_BUTTONS if boss else A_BUTTONS)]


def fit(image,size):
    bounds=image.get_bounding_rect(min_alpha=20)
    if not bounds.w:return pg.Surface((1,1),pg.SRCALPHA)
    image=image.subsurface(bounds)
    ratio=min(size[0]/bounds.w,size[1]/bounds.h)
    return pg.transform.smoothscale(image,(max(1,round(bounds.w*ratio)),max(1,round(bounds.h*ratio))))


def panel(size,base,gold,active=False):
    """Baked enamel gradient and a bevelled, highlighted metal surround."""
    image=pg.Surface(size,pg.SRCALPHA).convert_alpha();w,h=size
    radius=8
    for y in range(h):
        light=7+round(10*(1-y/max(1,h-1)))
        pg.draw.line(image,tuple(min(255,v+light) for v in base)+(244,), (0,y),(w,y))
    mask=pg.Surface(size,pg.SRCALPHA);pg.draw.rect(mask,(255,255,255),mask.get_rect(),border_radius=radius)
    image.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    if active:
        for inset,alpha in ((0,25),(1,60),(2,120)):
            pg.draw.rect(image,(*gold,alpha),image.get_rect().inflate(-2*inset,-2*inset),2,border_radius=radius)
    edge=tuple(round(v*.68) for v in gold)
    pg.draw.rect(image,edge,image.get_rect().inflate(-6,-6),2,border_radius=radius)
    pg.draw.line(image,tuple(min(255,v+22) for v in gold),(10,4),(w-11,4),2)
    pg.draw.line(image,tuple(round(v*.32) for v in gold),(10,h-4),(w-11,h-4))
    if active:
        pg.draw.rect(image,(255,228,158),image.get_rect().inflate(-8,-8),2,border_radius=radius)
        pg.draw.line(image,(*gold,180),(10,h-6),(w-11,h-6),2)
    return image


WORLD_ICONS=('hoplite','knight','guard','film','vase','barrel','press','bin')
ICON_BAKE='results-world-icons'
STAGE_BAKE='results-boss-stages'


def world_icons(game,assets):
    """Guards and breakable props of the five worlds, as drawn on the results.

    They come from tools/bake_art.py, so the results never need a world's lot;
    without the bake they are taken from the lots themselves."""
    from jumpingjack import baked_art
    baked=baked_art.load(ICON_BAKE)
    if baked is not None and len(baked[0])==len(WORLD_ICONS):return dict(zip(WORLD_ICONS,baked[0]))
    icons={}
    for name,sprites in (('hoplite',game.hoplite_sprites),('knight',game.knight_sprites),
                         ('guard',game.city_guard_sprites),('film',game.film_guard_sprites)):
        pose=sprites.clips['walk'][0];icons[name]=pose.atlas.subsurface(pose.areas[0]).copy()
    for name,sprites in (('vase',game.vase_sprites),('barrel',game.barrel_sprites),
                         ('press',game.press_sprites),('bin',game.bin_sprites)):icons[name]=sprites.intact
    baked_art.record(ICON_BAKE,[icons[name] for name in WORLD_ICONS])
    return icons


def record_ribbon():
    image=pg.Surface((402,80),pg.SRCALPHA).convert_alpha()
    gold=(241,195,99)
    for side in (-1,1):
        pg.draw.polygon(image,(145,62,34),[(201+side*x,y) for x,y in
                        ((139,20),(200,20),(184,46),(200,73),(139,73))])
        pg.draw.polygon(image,(72,32,28),[(201+side*x,y) for x,y in ((139,45),(163,60),(139,74))])
    for y in range(6,63):
        light=round(31*(1-y/63))
        pg.draw.line(image,(106+light,31+light//2,25),(38,y),(364,y))
    pg.draw.rect(image,gold,(38,6,327,57),3)
    pg.draw.rect(image,(228,156,70),(44,12,315,45),1)
    return image


class ResultsArt:
    def __init__(self,game,assets):
        self.ribbon=record_ribbon()
        self.sparkle=pg.Surface((36,36),pg.SRCALPHA).convert_alpha()
        pg.draw.polygon(self.sparkle,(255,216,110),((18,0),(22,14),(35,18),(22,22),(18,35),(14,22),(0,18),(14,14)))
        pg.draw.circle(self.sparkle,(255,253,222),(18,18),4)
        self.images=[self.ribbon,self.sparkle];self.icons={};self.frames=[];self.stages={};self.numbers={}
        atlas=load_image(assets/'ui/results/ornaments-v1.png').convert_alpha()
        cw,ch=atlas.get_width()//2,atlas.get_height()//2
        cells=[atlas.subsurface((i%2*cw,i//2*ch,cw,ch)) for i in range(4)]
        self.wings=fit(cells[0],(390,104));self.divider=fit(cells[1],(600,42))
        self.corner=fit(cells[3],(160,50));self.small_wings=fit(cells[0],(240,64))
        self.images.extend((self.wings,self.divider,self.corner,self.small_wings))
        raw={'life':load_image(assets/'life-symbol-hd-v1.png').convert_alpha(),
             'time':cells[2],
             'shard':game.crystal_sprites.atlas.subsurface(game.crystal_sprites.areas[12]),
             'medal':game.medallion_sprites.atlas.subsurface(game.medallion_sprites.world[12]),
             'croc':game.crocodile_sprites.walk[0].images[0]}
        raw['lost']=raw['life'].copy();raw['lost'].fill((140,155,163,255),special_flags=pg.BLEND_RGBA_MULT)
        raw.update(world_icons(game,assets))
        from jumpingjack.royal_barrel import SECRET_PROPS
        for kind in SECRET_PROPS:raw[kind]=load_image(assets/f'{kind}-intact-v1.png').convert_alpha()
        for name,image in raw.items():
            for size in (132,48):
                inset=112 if size==132 and name in ('shard','time') else size
                icon=fit(image,(inset,inset));self.icons[name,size]=icon;self.images.append(icon)
        for base,gold in THEMES:
            frame={}
            for name,size in (('tile',(495,143)),('panel',(743,1032)),('button_a',(465,72)),('button_c',(321,72))):
                frame[name]=panel(size,base,gold);self.images.append(frame[name])
                if name.startswith('button'):
                    frame[name+'_active']=panel(size,tuple(v+5 for v in base),gold,True)
                    self.images.append(frame[name+'_active'])
            self.frames.append(frame)
        self.shade=pg.Surface((1920,1080),pg.SRCALPHA).convert_alpha()
        for y in range(1080):
            alpha=round(153+33*(abs(y-540)/540)**1.4)
            pg.draw.line(self.shade,(4,13,18,alpha),(0,y),(1919,y))
        self.images.append(self.shade)
        self.header_shade=pg.Surface((1140,320),pg.SRCALPHA).convert_alpha()
        for y in range(320):
            pg.draw.line(self.header_shade,(3,11,17,round(150*(1-y/320))),(0,y),(1139,y))
        self.images.append(self.header_shade)
        for size in (18,24,35,68,76):self.prepare_number(game,size)
        self.prepare_stages(game)

    def prepare_number(self,game,size):
        font=bundled_font(round(size*SCALE),True);letters='0123456789 :.×=+-'
        rendered=[font.render(c,True,(255,255,255)).convert_alpha() for c in letters]
        bounds=[image.get_bounding_rect(min_alpha=10) for image in rendered]
        top=min(r.top for r in bounds if r.h);bottom=max(r.bottom for r in bounds)
        rendered=[image.subsurface((0,top,image.get_width(),bottom-top)) for image in rendered]
        height=max(im.get_height() for im in rendered);width=sum(im.get_width()+4 for im in rendered)
        bank=pg.Surface((width,height),pg.SRCALPHA).convert_alpha();areas={};x=0
        for c,image in zip(letters,rendered):
            color=pg.Surface(image.get_size(),pg.SRCALPHA)
            for y in range(image.get_height()):
                p=y/max(1,image.get_height()-1)
                a,b=((255,230,161),(235,182,77)) if p<.55 else ((235,182,77),(158,101,37))
                t=p/.55 if p<.55 else (p-.55)/.45
                pg.draw.line(color,tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3)),(0,y),(image.get_width(),y))
            color.blit(image,(0,0),special_flags=pg.BLEND_RGBA_MULT)
            bank.blit(color,(x,0));areas[c]=pg.Rect(x,0,*image.get_size());x+=image.get_width()+4
        self.numbers[size]=bank,areas;self.images.append(bank)

    def number(self,game,value,position,size,max_width=None,anchor='midtop'):
        bank,areas=self.numbers[size];text=str(value)
        width=sum(areas[c].w for c in text);height=bank.get_height()
        factor=min(1.,max_width*SCALE/width) if max_width else 1.
        dest=pg.Rect(0,0,round(width*factor),round(height*factor))
        setattr(dest,anchor,game.canvas.point(position));x=dest.x
        for c in text:
            source=areas[c];w=round(source.w*factor)
            game.native_canvas.blit(bank,(x,dest.y,w,dest.h),source);x+=w

    def icon(self,game,name,position,small=False):
        image=self.icons[name,48 if small else 132]
        game.canvas.blit_native(image,position,'center')

    def number_width(self,value,size):
        return sum(self.numbers[size][1][c].w for c in str(value))/SCALE

    def prepare_stages(self,game):
        """Boss victory tableaux, baked by tools/bake_art.py so the results need no world lot."""
        from jumpingjack import baked_art
        from jumpingjack.boss_encounters import LEVELS
        levels=sorted(LEVELS.values())
        baked=baked_art.load(STAGE_BAKE)
        if baked is not None and len(baked[0])==len(levels):
            for level,stage in zip(levels,baked[0]):self.stages[level]=stage;self.images.append(stage)
            return
        self.compute_stages(game)
        baked_art.record(STAGE_BAKE,[self.stages[level] for level in levels])

    def compute_stages(self,game,secret=None):
        """A separate victory tableau: original poses/materials, no gameplay actors moved."""
        from jumpingjack.boss_encounters import LEVELS,class_for_key
        from jumpingjack.main import Platform
        native=NativeCanvas();canvas=DesignCanvas(native)
        actor=NativeCanvas();actor.surface=pg.Surface((1920,1080),pg.SRCALPHA).convert_alpha()
        stages=((secret,secret),) if secret else LEVELS.items()
        for key,level in stages:
            world=1 if secret else (level-1)//4
            art=game.hades_boss_art if key=='hades' else getattr(game,key+'_art')
            boss=class_for_key(key)()
            boss.state='done';boss.hp=0;boss.timer=5.;boss.clock=5/7
            # Freeze an actual moment of the defeat clip, before the gods vanish.
            poses={'ares':1.5,'lohengrin':1.2,'m16':.7,'pyroclaste':2.2,'zeus':.45,'hades':1.1}
            if key in poses:boss.state='defeat';boss.timer=poses[key]
            native.surface.blit(art.plate,(0,0))
            for p in boss.arena_platforms(Platform):
                if p.ground or p.kind=='sobek_dais_top':continue
                if key=='sobek':art.platform(canvas,p,game.platform_sprites)
                else:art.platform(canvas,p,getattr(game,('hollywood' if key=='pyroclaste' else 'new_york' if key=='m16' else 'bavaria' if key=='lohengrin' else 'greece')+'_art'))
            # The original dais keeps its native scale, top at 825, base at 975.
            native.blit(art.dais,(425,825,780,150))
            actor.surface.fill((0,0,0,0))
            if key=='hades':
                art.draw(DesignCanvas(actor),boss,1.,arena_fire=False)
            else:art.draw(DesignCanvas(actor),boss,1.)
            native.surface.blit(actor.surface,(320,0),(900,0,1020,1080))
            if key in ('m16','pyroclaste'):self.remains(native.surface,art,key)
            shadow=pg.Surface((110,22),pg.SRCALPHA)
            for inset in range(7):
                pg.draw.ellipse(shadow,(12,13,16,15+inset*6),(inset*4,inset,110-inset*8,22-inset*2))
            native.surface.blit(shadow,(225,963))
            # Directional victory light, baked on the presentation scene.
            glow=pg.Surface((1920,1080),pg.SRCALPHA)
            tint=THEMES[world][1]
            for x in range(1150):
                alpha=round(13*(1-x/1150))
                pg.draw.line(glow,(*tint,alpha),(x,0),(x,1079))
            native.surface.blit(glow,(0,0))
            stage=native.surface.copy();self.stages[level]=stage;self.images.append(stage)

    @staticmethod
    def remains(target,art,key):
        """After explosion/incineration, retain debris rather than revive the boss."""
        rng=random.Random(16 if key=='m16' else 20)
        source=(art.bank.subsurface(art.meta['frames']['action-0']['area']) if key=='m16'
                else art.guards.subsurface((0,0,520,500)))
        for _i in range(28):
            sx,sy=rng.randrange(60,450),rng.randrange(90,420)
            piece=source.subsurface((sx,sy,45,38)).copy()
            mask=pg.Surface(piece.get_size(),pg.SRCALPHA)
            pg.draw.polygon(mask,(255,255,255),((0,14),(12,0),(40,5),(44,28),(14,37)))
            piece.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
            piece.fill((125,131,141,255) if key=='m16' else (100,83,73,255),special_flags=pg.BLEND_RGBA_MULT)
            piece=pg.transform.rotate(piece,rng.randrange(-40,41))
            piece=piece.subsurface(piece.get_bounding_rect(min_alpha=10))
            px=670+rng.randrange(-145,146);py=825-piece.get_height()
            target.blit(piece,(px,py))
        for _i in range(20):
            x=530+rng.randrange(330);y=818+rng.randrange(12)
            pg.draw.circle(target,(240,129,42) if key=='pyroclaste' else (132,193,205),(x,y),rng.randrange(1,3))
