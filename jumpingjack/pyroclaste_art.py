"""Prebaked parts and fire; draw calls only use resident GPU textures."""
from jumpingjack.image_loading import load_image
import math,json
from functools import lru_cache
import pygame as pg
from jumpingjack.gpu_render import SCALE
from jumpingjack.sobek import BOSS_FOOT,DAIS
from jumpingjack.sobek_art import SobekArt
from jumpingjack.pyroclaste import geometry,FLAME_WARNING
from jumpingjack.hillside_lights import PyroclasteLights

class PyroclasteArt(SobekArt):
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        common=SobekArt.load(assets);root=assets/'pyroclaste';poses=root/'whole-poses-v3'
        self.fire_impacts=common.fire_impacts;self.effects=common.effects
        self.plate=load_image(str(root/'arena-grounded-v1.png')).convert()
        self.lights=PyroclasteLights(self.plate)
        self.dais=load_image(str(root/'dais.png')).convert_alpha()
        self.guards=load_image(str(poses/'guard-atlas.png')).convert_alpha()
        self.heads=load_image(str(poses/'head-atlas.png')).convert_alpha()
        self.glow=load_image(str(poses/'chest-glow-readable-v3.png')).convert_alpha()
        self.glow_meta=json.loads((poses/'chest-glow-readable-v3.json').read_text(encoding='utf-8'))
        self.flames=load_image(str(root/'flames-v4.png')).convert_alpha()
        self.flame_tips=load_image(str(root/'flame-tips-v4.png')).convert_alpha()
        self.inferno=[load_image(str(root/f'inferno-{i}.png')).convert_alpha() for i in range(4)]
        self.health_images=[]
        for hp in range(16):
            image=pg.Surface((744,30),pg.SRCALPHA);image.fill((24,26,21,235));pg.draw.rect(image,(198,151,73),image.get_rect(),2)
            for i in range(hp):pg.draw.rect(image,(244,145,55),(5+i*49,5,45,20))
            self.health_images.append(image)
        self.images=[self.plate,self.dais,self.guards,self.heads,self.glow,self.flames,self.flame_tips,*self.inferno,*self.health_images]

        self.images.extend(self.lights.images)

    def background(self,canvas,time=0):
        canvas.native.blit(self.plate,(0,0,1920,1080))
        self.lights.draw(canvas.native,time)
        canvas.native.blit(self.dais,(round(DAIS[0]*SCALE),round(DAIS[1]*SCALE),780,150))

    def platform(self,canvas,p,hollywood):
        from jumpingjack.hollywood_art import STYLES
        canvas.native.blit(hollywood.platforms.atlas,canvas.rect((p.x,p.y,p.w,32)),hollywood.platforms.areas[STYLES[2],p.w])

    def draw(self,canvas,boss,alpha):
        if boss.state=='done':return
        x=round(boss.x*SCALE)-260;y=round(BOSS_FOOT*SCALE)-geometry()['foot']
        opacity=max(0.,1-boss.timer/2.5) if boss.state=='defeat' else 1.
        gi=boss.guard_index();hi=boss.head_tile();rx,ry,rw,rh=geometry()['roi']
        body_area=(gi%8*520,gi//8*500,520,500)
        if opacity<1:canvas.native.blit_faded(self.guards,(x,y,520,500),body_area,round(opacity*255))
        else:canvas.native.blit(self.guards,(x,y,520,500),body_area)
        if boss.state in ('aim','volley'):
            strength=min(1.,boss.timer/FLAME_WARNING) if boss.state=='aim' else 1.
            i=min(15,int(strength*(.82+.18*math.sin(boss.clock*17))*15))
            gx,gy,gw,gh=self.glow_meta['roi']
            canvas.native.blit(self.glow,(x+gx,y+gy,gw,gh),(i*gw,gi*gh,gw,gh))
        # The jaw and moving neck occlude torso emission, at every aim angle.
        head_area=(hi%16*rw,hi//16*rh,rw,rh)
        if opacity<1:canvas.native.blit_faded(self.heads,(x+rx,y+ry,rw,rh),head_area,round(opacity*255))
        else:canvas.native.blit(self.heads,(x+rx,y+ry,rw,rh),head_area)
        if boss.state=='defeat' and boss.timer<4.8:
            i=min(63,int(boss.timer/4.8*64));area=(i%4*720,i%16//4*720,720,720)
            canvas.native.blit(self.inferno[i//16],(round(boss.x*SCALE)-360,round(BOSS_FOOT*SCALE)-650,720,720),area)

    def breath(self,canvas,boss,solids):
        segment=boss.flame_segment(solids)
        if segment is None:return
        start,end=segment;a=canvas.point(start);b=canvas.point(end)
        length=max(1,min(1536,round(math.dist(a,b))));i=int(boss.clock*30)%24
        angle=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
        # Crop only the trunk. The last 192 pixels have a separate, irregular
        # animated alpha contour, so every wall distance has a natural ending.
        if canvas.native.gpu:
            tail=min(192,length);trunk=length-tail;band=min(7,max(0,math.ceil(length/192)-1))
            overlap=min(128,length);full=trunk+overlap//2;stop=trunk+overlap
            jet=canvas.native.texture(self.flames)
            if full:
                jet.draw(srcrect=(0,i*256,full,256),dstrect=(a[0],a[1]-128,full,256),angle=angle,origin=(0,128))
                canvas.native.draw_calls+=1
            dx,dy=(b[0]-a[0])/length,(b[1]-a[1])/length
            previous_alpha=jet.alpha
            try:
                for step in range(8):
                    left=round(full+(stop-full)*step/8);right=round(full+(stop-full)*(step+1)/8)
                    if right<=left:continue
                    jet.alpha=round(previous_alpha*(1-(step+.5)/8))
                    jet.draw(srcrect=(left,i*256,right-left,256),dstrect=(a[0]+dx*left,a[1]+dy*left-128,right-left,256),angle=angle,origin=(0,128))
                    canvas.native.draw_calls+=1
            finally:jet.alpha=previous_alpha
            tx,ty=a[0]+dx*trunk,a[1]+dy*trunk
            height=max(8,round(256*length/((band+1)*192)));half=height//2
            canvas.native.texture(self.flame_tips).draw(srcrect=(band*192+192-tail,i*256,tail,256),
                dstrect=(tx,ty-half,tail,height),angle=angle,origin=(0,half))
            canvas.native.draw_calls+=1
        else:
            pg.draw.line(canvas.native.surface,(255,100,12),a,b,24)
            pg.draw.line(canvas.native.surface,(255,230,110),a,b,10)
        # Turbulent flare at a real solid contact, after the travelling front arrives.
        ex,ey=end
        contact=any((abs(ex-p.x)<.75 or abs(ex-p.x-p.w)<.75) and p.y-.75<=ey<=p.y+p.h+.75
                    or (abs(ey-p.y)<.75 or abs(ey-p.y-p.h)<.75) and p.x-.75<=ex<=p.x+p.w+.75 for p in solids)
        if contact:
            frame=int(boss.clock*24)%12
            canvas.native.blit(self.fire_impacts,(b[0]-60,b[1]-60,120,120),(frame*120,0,120,120))
