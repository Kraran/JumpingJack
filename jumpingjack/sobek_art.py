"""Resident Sobek atlases: no image creation or transformation in draw calls."""
from jumpingjack.image_loading import load_image
from functools import lru_cache
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.sobek import ART_SCALE,BOSS_FOOT,DAIS
from jumpingjack.sobek_shield import geometry as shield_geometry,frame_key

CELL=(720,680)


class SobekArt:
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        self.plate=load_image(str(assets/'sobek-arena-v1.png')).convert()
        self.cell=tuple(round(v*ART_SCALE) for v in CELL)
        original=load_image(str(assets/'sobek-atlas-left-v1.png')).convert_alpha()
        # Current combat poses live in shield_bank. Only the six defeat frames
        # from the original atlas are used; keep their exact previous scaling.
        self.death_atlas=pg.Surface((self.cell[0]*6,self.cell[1]),pg.SRCALPHA).convert_alpha()
        for frame in range(6):
            source=original.subsurface((frame*CELL[0],5*CELL[1],*CELL))
            self.death_atlas.blit(pg.transform.smoothscale(source,self.cell),(frame*self.cell[0],0))
        del original
        self.effects=load_image(str(assets/'sobek-effects-v1.png')).convert_alpha()
        fire=load_image(str(assets/'sobek-fireballs-v1.png')).convert_alpha()
        fw,fh=fire.get_width()//4,fire.get_height()//2
        self.fireballs=pg.Surface((48*8,48),pg.SRCALPHA).convert_alpha()
        for i in range(8):
            cell=fire.subsurface((i%4*fw,i//4*fh,fw,fh))
            bounds=cell.get_bounding_rect(min_alpha=16)
            size=max(bounds.w,bounds.h)
            square=pg.Surface((size,size),pg.SRCALPHA)
            square.blit(cell,((size-bounds.w)//2-bounds.x,(size-bounds.h)//2-bounds.y))
            self.fireballs.blit(pg.transform.smoothscale(square,(44,44)),(i*48+2,2))
        impact=load_image(str(assets/'sobek-fire-impact-v1.png')).convert_alpha()
        iw,ih=impact.get_width()//4,impact.get_height()//3
        self.fire_impacts=pg.Surface((120*12,120),pg.SRCALPHA).convert_alpha()
        for i in range(12):
            cell=impact.subsurface((i%4*iw,i//4*ih,iw,ih))
            self.fire_impacts.blit(pg.transform.smoothscale(cell,(120,120)),(i*120,0))
        self.door=load_image(str(assets/'sobek-door-atlas-v1.png')).convert_alpha()
        console=load_image(str(assets/'sobek-console-v1.png')).convert_alpha()
        self.console=pg.transform.smoothscale(console.subsurface(console.get_bounding_rect(min_alpha=24)),(270,90))
        dais=load_image(str(assets/'sobek-dais-v2.png')).convert_alpha()
        self.dais=pg.transform.smoothscale(dais.subsurface(dais.get_bounding_rect(min_alpha=24)),(780,150))
        self.shield_bank=load_image(str(assets/'sobek-shield-animated-v3.png')).convert_alpha()
        self.shield_meta=shield_geometry()
        self.health_images=[]
        for hp in range(13):
            image=pg.Surface((744,30),pg.SRCALPHA);image.fill((24,26,21,235))
            pg.draw.rect(image,(198,151,73),image.get_rect(),2)
            for i in range(hp):pg.draw.rect(image,(229,187,94),(5+i*61,5,57,20))
            self.health_images.append(image)
        self.images=[self.plate,self.death_atlas,self.effects,self.fireballs,self.fire_impacts,self.console,self.door,self.dais,self.shield_bank,*self.health_images]

    def background(self,canvas):
        canvas.blit_native(self.plate,(0,0))
        canvas.blit_native(self.dais,(DAIS[0],DAIS[1]))

    def draw(self,canvas,boss,alpha):
        state=boss.state
        opening=min(11,int(max(0.,boss.timer-.8)*8)) if state=='defeat' else 11 if state=='done' else 0
        canvas.native.blit(self.door,(585,525,300,450),(opening*300,0,300,450))
        if state in ('defeat','done'):
            frame=int(boss.clock*7)%6
            x=round(boss.x*SCALE)-round(280*ART_SCALE)
            y=round(BOSS_FOOT*SCALE)-round(660*ART_SCALE)
            canvas.native.blit(self.death_atlas,(x,y,*self.cell),(frame*self.cell[0],0,*self.cell))
        else:
            frame=self.shield_meta['frames'][frame_key(boss)]
            x=round(boss.x*SCALE)-frame['anchor']
            y=round(BOSS_FOOT*SCALE)-self.shield_meta['foot']
            canvas.native.blit(self.shield_bank,(x,y,*self.shield_meta['cell']),frame['area'])

    def platform(self,canvas,p,sprites):
        canvas.native.blit(self.console,(round((p.x+p.w/2-90)*SCALE),round((p.y+24)*SCALE),270,90))
        sprites.draw(canvas,p,0)

    def bolt(self,canvas,bolt,alpha):
        x=bolt.px+(bolt.x-bolt.px)*alpha;y=bolt.py+(bolt.y-bolt.py)*alpha
        frame=int(bolt.age*16)%8
        canvas.native.blit(self.fireballs,(round(x*SCALE)-24,round(y*SCALE)-24,48,48),(frame*48,0,48,48))

    def gate(self,canvas,x,y,timer):
        frame=int(timer*8)%8
        canvas.native.blit(self.effects,(round(x*SCALE)-75,round(y*SCALE)-18,150,18),(4,70+frame*22,150,18))

    def fire_impact(self,canvas,impact,alpha):
        x,y,age,previous=impact
        frame=min(11,int((previous+(age-previous)*alpha)*24))
        canvas.native.blit(self.fire_impacts,(round(x*SCALE)-60,round(y*SCALE)-60,120,120),(frame*120,0,120,120))

    def health(self,canvas,hp):canvas.blit_native(self.health_images[hp],(392,135))
