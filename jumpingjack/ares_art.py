"""Approved bronze strategist artwork, all transforms performed before play."""
from jumpingjack.image_loading import load_image
from functools import lru_cache
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.sobek import BOSS_FOOT
from jumpingjack.sobek_art import SobekArt
from jumpingjack.sobek_shield import frame_key
from jumpingjack.ares_animation import base_geometry,head_data,head_index
from jumpingjack.ares import sword_fire_frame


class AresArt(SobekArt):
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        common=SobekArt.load(assets)
        self.effects=common.effects;self.fireballs=common.fireballs
        self.fire_impacts=common.fire_impacts;self.health_images=common.health_images
        self.plate=pg.transform.smoothscale(load_image(str(assets/'ares-arena-v1.png')).convert(),(1920,1080))
        def fit(name,size):
            source=load_image(str(assets/name)).convert_alpha()
            component=max(pg.mask.from_surface(source,24).connected_components(100),key=lambda mask:mask.count())
            boxes=component.get_bounding_rects();bounds=boxes[0].unionall(boxes[1:])
            return pg.transform.smoothscale(source.subsurface(bounds),size)
        self.dais=fit('ares-dais-v2.png',(780,150))
        self.console=fit('ares-console-v1.png',(270,90))
        self.shield_bank=load_image(str(assets/'ares-animation/sword-atlas.png')).convert_alpha()
        self.guard_bank=load_image(str(assets/'ares-animation/guard-atlas.png')).convert_alpha()
        self.head_bank=load_image(str(assets/'ares-animation/head-atlas.png')).convert_alpha()
        self.shield_meta=base_geometry()
        self.sword_fire=load_image(str(assets/'ares-sword-fire-v1.png')).convert_alpha()
        self.images=[self.plate,self.dais,self.console,self.shield_bank,self.guard_bank,self.head_bank,self.sword_fire]

    def platform(self,canvas,p,greek):
        # Corbels anchor into the left marble pier, not into the open sky.
        canvas.native.blit(self.console,(round((p.x-45)*SCALE),round((p.y+24)*SCALE),270,90))
        greek.platform(canvas,p,0)

    def draw(self,canvas,boss,alpha):
        key=f'defeat-{5 if boss.state=="done" else min(5,int(boss.timer*2))}' if boss.state in ('defeat','done') else frame_key(boss)
        frame=self.shield_meta['frames'][key]
        x=round(boss.x*SCALE)-frame['anchor'];y=round(BOSS_FOOT*SCALE)-self.shield_meta['foot']
        bank=self.guard_bank if key.startswith('guard-') else self.shield_bank
        index=head_index(boss,alpha)
        if key not in head_data()['groups'] or boss.state in ('defeat','done') or index==0:
            canvas.native.blit(bank,(x,y,*self.shield_meta['cell']),frame['area'])
        else:
            sx,sy,cw,ch=frame['area'];rx,ry,rw,rh=head_data()['roi']
            for a,b,w,h in ((0,0,cw,ry),(0,ry,rx,rh),(rx+rw,ry,cw-rx-rw,rh),(0,ry+rh,cw,ch-ry-rh)):
                canvas.native.blit(bank,(x+a,y+b,w,h),(sx+a,sy+b,w,h))
            cols=head_data()['columns']
            for tile in (head_data()['groups'][key],head_data()['head_offset']+index):
                canvas.native.blit(self.head_bank,(x+rx,y+ry,rw,rh),(tile%cols*rw,tile//cols*rh,rw,rh))
        fire=sword_fire_frame(boss)
        if fire is not None:
            # Both guards use the same validated raised sword and its flame.
            high=16 if boss.guard=='high' and not key.startswith('guard-') else 0
            index=fire+high;fx,fy=frame['sword_fire_offset']
            canvas.native.blit(self.sword_fire,(x+fx,y+fy,128,160),(index%8*128,index//8*160,128,160))
