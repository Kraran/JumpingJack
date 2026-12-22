"""Resident M-16 textures and native vector eye beams, no runtime image baking."""
from jumpingjack.image_loading import load_image
import math,json
from functools import lru_cache
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.sobek import BOSS_FOOT,DAIS
from jumpingjack.sobek_art import SobekArt
from jumpingjack.sobek_shield import frame_key
from jumpingjack.m16 import geometry,LASER_WARNING,SUMMON_WARNING
from jumpingjack.tower_lights import ArenaLights

class M16Art(SobekArt):
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        common=SobekArt.load(assets);root=assets/'m16'
        self.health_images=common.health_images;self.fire_impacts=common.fire_impacts
        self.plate=load_image(str(root/'arena.png')).convert()
        self.lights=ArenaLights(self.plate)
        self.dais=load_image(str(root/'dais.png')).convert_alpha()
        self.bank=load_image(str(root/'atlas.png')).convert_alpha()
        self.synthesis=load_image(str(root/'synthesis.png')).convert_alpha()
        self.eyes=load_image(str(root/'eye-charge.png')).convert_alpha()
        self.laser_profile=load_image(str(root/'laser-profile.png')).convert_alpha()
        self.damage_arcs=load_image(str(root/'damage-arcs.png')).convert_alpha()
        self.fx_meta=json.loads((root/'damage-fx.json').read_text(encoding='utf-8'))
        self.explosions=[load_image(str(root/f'explosion-{i}.png')).convert_alpha() for i in range(self.fx_meta['pages'])]
        self.spark_bank=load_image(str(root/'laser-sparks.png')).convert_alpha()
        self.spark_meta=json.loads((root/'laser-sparks.json').read_text(encoding='utf-8'))
        self.meta=geometry();self.images=[self.plate,self.dais,self.bank,self.synthesis,self.eyes,self.laser_profile,self.damage_arcs,self.spark_bank,*self.explosions,*self.lights.images]

    def sparks(self,canvas,boss,alpha):
        data=self.spark_meta;size=data['cell']
        for x,y,direction,age,previous in boss._laser_sparks:
            t=previous+(age-previous)*alpha;frame=min(data['frames']-1,int(t/data['duration']*data['frames']))
            i=direction*data['frames']+frame;px,py=canvas.point((x,y))
            canvas.native.blit(self.spark_bank,(px-size//2,py-size//2,size,size),
                               (i%data['columns']*size,i//data['columns']*size,size,size))

    def background(self,canvas,time=0):
        canvas.native.blit(self.plate,(0,0,1920,1080))
        self.lights.draw(canvas.native,time)
        canvas.native.blit(self.dais,(round(DAIS[0]*SCALE),round(DAIS[1]*SCALE)-10,780,160))

    def platform(self,canvas,p,city):
        canvas.native.blit(city.platforms.atlas,canvas.rect((p.x,p.y,p.w,32)),city.platforms.areas['city_maintenance',p.w])

    def draw(self,canvas,boss,alpha):
        if boss.state in ('defeat','done'):
            if boss.state=='done':return
            x=round(boss.x*SCALE)-260;y=round(BOSS_FOOT*SCALE)-480
            if boss.timer<.08:
                key='action-1' if boss.guard=='high' else 'action-0'
                canvas.native.blit(self.bank,(x,y,520,500),self.meta['frames'][key]['area'])
            if boss.timer<self.fx_meta['duration']:
                i=min(self.fx_meta['frames']-1,int(boss.timer/self.fx_meta['duration']*self.fx_meta['frames']))
                w,h=self.fx_meta['cell'];ax,ay=self.fx_meta['anchor'];local=i%16
                canvas.native.blit(self.explosions[i//16],(round(boss.x*SCALE)-ax,round(BOSS_FOOT*SCALE)-ay,w,h),
                                   (local%4*w,local//4*h,w,h))
            return
        key=frame_key(boss)
        frame=self.meta['frames'][key];x=round(boss.x*SCALE)-260;y=round(BOSS_FOOT*SCALE)-480
        canvas.native.blit(self.bank,(x,y,520,500),frame['area'])
        arc=boss.damage_arc_frame()
        if arc is not None:canvas.native.blit(self.damage_arcs,(x,y,520,500),(arc*520,0,520,500))
        if boss.state=='summon':
            i=min(23,int(boss.timer/SUMMON_WARNING*24))
            canvas.native.blit(self.synthesis,(x,y,520,500),(i%8*520,i//8*500,520,500))
        if boss.state in ('aim','volley'):
            i=7 if boss.state=='volley' else min(7,int(boss.timer/LASER_WARNING*8))
            canvas.native.blit(self.eyes,(x,y,520,500),(i*520,0,520,500))

    def lasers(self,canvas,boss,solids):
        # One filled strip per eye: offset raster lines can leave separated
        # bright tracks on diagonals. Rotate only the GPU drawing geometry;
        # the resident profile image is never changed or rebuilt in play.
        native=canvas.native
        for start,end in boss.laser_segments(solids):
            a=canvas.point(start);b=canvas.point(end)
            dx,dy=b[0]-a[0],b[1]-a[1];length=max(1,round(math.hypot(dx,dy)))
            if native.gpu:
                native.texture(self.laser_profile).draw(dstrect=(a[0],a[1]-4,length,9),
                    angle=math.degrees(math.atan2(dy,dx)),origin=(0,4))
                native.draw_calls+=1
            else:pg.draw.line(native.surface,(255,28,20),a,b,5)
