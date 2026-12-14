"""Approved Zeus resident poses and electrical FX, with no runtime transforms."""
import math
from functools import lru_cache
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.gpu_render import SCALE
from jumpingjack.sobek import BOSS_FOOT,DAIS
from jumpingjack.sobek_art import SobekArt
from jumpingjack.ares_art import AresArt
from jumpingjack.sobek_shield import frame_key
from jumpingjack.zeus import geometry
from jumpingjack.zeus_animation import head_data,head_index


class ZeusArt(SobekArt):
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        root=assets/'zeus';common=SobekArt.load(assets)
        self.effects=common.effects;self.console=AresArt.load(assets).console
        source=load_image(root/'arena-source-v1.png').convert()
        self.plate=pg.transform.smoothscale(source,(1920,1100)).subsurface((0,0,1920,1080)).copy()
        source=load_image(root/'dais-source-v1.png').convert_alpha()
        mask=max(pg.mask.from_surface(source,128).connected_components(1000),key=lambda p:p.count())
        box=mask.get_bounding_rects()[0]
        self.dais=pg.transform.smoothscale(source.subsurface(box),(780,150))
        self.bank=load_image(root/'atlas.png').convert_alpha();self.meta=geometry()
        self.head_bank=load_image(root/'head-atlas.png').convert_alpha()
        self.head_meta=head_data()
        self.charge=load_image(root/'charge.png').convert_alpha()
        self.bolts=load_image(root/'bolts.png').convert_alpha()
        self.bolt_phases=self.bolts.get_height()//96
        self.impacts=load_image(root/'impacts.png').convert_alpha()
        self.health_images=[]
        for hp in range(16):
            image=pg.Surface((744,30),pg.SRCALPHA).convert_alpha();image.fill((24,26,21,235))
            pg.draw.rect(image,(198,151,73),image.get_rect(),2)
            for i in range(hp):pg.draw.rect(image,(229,187,94),(5+i*49,5,45,20))
            self.health_images.append(image)
        self.images=[self.plate,self.dais,self.bank,self.head_bank,self.charge,self.bolts,self.impacts,*self.health_images]

    def background(self,canvas):
        canvas.native.blit(self.plate,(0,0))
        canvas.native.blit(self.dais,(round(DAIS[0]*SCALE),round(DAIS[1]*SCALE)))

    def platform(self,canvas,p,greek):AresArt.platform(self,canvas,p,greek)

    def draw(self,canvas,boss,alpha):
        key=(f'defeat-{boss.guard}-{19 if boss.state=="done" else min(19,int(boss.timer/3*20))}'
             if boss.state in ('defeat','done') else frame_key(boss))
        f=self.meta['frames'][key];x=round(boss.x*SCALE)-f['anchor'];y=round(BOSS_FOOT*SCALE)-self.meta['foot']
        index=head_index(boss,alpha)
        if index==0 or boss.state in ('defeat','done'):
            canvas.native.blit(self.bank,(x,y,*self.meta['cell']),f['area'])
        else:
            sx,sy,cw,ch=f['area'];rx,ry,rw,rh=self.head_meta['roi']
            for a,b,w,h in ((0,0,cw,ry),(0,ry,rx,rh),(rx+rw,ry,cw-rx-rw,rh),(0,ry+rh,cw,ch-ry-rh)):
                canvas.native.blit(self.bank,(x+a,y+b,w,h),(sx+a,sy+b,w,h))
            tile=self.head_meta['frames'][key][index];cols=self.head_meta['columns']
            canvas.native.blit(self.head_bank,(x+rx,y+ry,rw,rh),(tile%cols*rw,tile//cols*rh,rw,rh))
        if boss.state in ('aim','volley','summon','phase','defeat'):
            frame=int(boss.clock*24)%24
            gain=min(1.,boss.timer/.55) if boss.state in ('aim','summon') else 1.
            canvas.native.blit_faded(self.charge,(x+260,y+245),(frame%8*160,frame//8*160,160,160),round(255*gain))
            if boss.state=='defeat':
                self.fire_impact(canvas,[boss.x,360.,boss.timer%0.5,boss.timer%0.5],alpha)

    def bolt(self,canvas,bolt,alpha):
        x=bolt.px+(bolt.x-bolt.px)*alpha;y=bolt.py+(bolt.y-bolt.py)*alpha
        direction=round(math.atan2(bolt.vy,bolt.vx)/math.tau*16)%16;frame=int(bolt.age*30)%self.bolt_phases
        canvas.native.blit(self.bolts,(round(x*SCALE)-48,round(y*SCALE)-48,96,96),
                           (direction*96,frame*96,96,96))

    def fire_impact(self,canvas,impact,alpha):
        x,y,age,previous=impact;t=previous+(age-previous)*alpha;frame=min(11,int(t/.5*12))
        canvas.native.blit(self.impacts,(round(x*SCALE)-64,round(y*SCALE)-64,128,128),(frame*128,0,128,128))
