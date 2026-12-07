"""Resident Swan Knight atlas, rigid guards and baked sword illumination."""
from jumpingjack.image_loading import load_image
from functools import lru_cache
from jumpingjack.gpu_render import SCALE
from jumpingjack.sobek import BOSS_FOOT,DAIS
from jumpingjack.sobek_art import SobekArt
from jumpingjack.sobek_shield import frame_key
from jumpingjack.lohengrin import geometry
from jumpingjack.lohengrin_animation import head_data,head_index

class LohengrinArt(SobekArt):
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        common=SobekArt.load(assets);root=assets/'lohengrin'
        self.health_images=common.health_images
        self.plate=load_image(str(root/'arena.png')).convert()
        self.dais=load_image(str(root/'dais.png')).convert_alpha()
        self.shield_bank=load_image(str(root/'atlas.png')).convert_alpha()
        self.shield_meta=geometry()
        self.invocation=load_image(str(root/'invocation-glow.png')).convert_alpha()
        self.effects=load_image(str(root/'summon-effects.png')).convert_alpha()
        self.head_bank=load_image(str(root/'head-atlas.png')).convert_alpha()
        self.fireballs=common.fireballs;self.fire_impacts=common.fire_impacts
        self.images=[self.plate,self.dais,self.shield_bank,self.invocation,self.effects,self.head_bank]

    def background(self,canvas):
        canvas.native.blit(self.plate,(0,0,1920,1080))
        # Back boot rests on the visible upper plane, front boot at its lip.
        canvas.native.blit(self.dais,(round(DAIS[0]*SCALE),round(DAIS[1]*SCALE)-10,780,160))

    def platform(self,canvas,p,bavaria):bavaria.platform(canvas,p,0,12)

    def draw(self,canvas,boss,alpha):
        key=f'defeat-{boss.guard}-{19 if boss.state=="done" else min(19,int(boss.timer/3*20))}' if boss.state in ('defeat','done') else frame_key(boss)
        frame=self.shield_meta['frames'][key];x=round(boss.x*SCALE)-frame['anchor'];y=round(BOSS_FOOT*SCALE)-480
        index=head_index(boss,alpha)
        if index==0 or key not in head_data()['frames'] or boss.state in ('defeat','done'):
            canvas.native.blit(self.shield_bank,(x,y,520,500),frame['area'])
        else:
            sx,sy,cw,ch=frame['area'];rx,ry,rw,rh=head_data()['roi']
            for a,b,w,h in ((0,0,cw,ry),(0,ry,rx,rh),(rx+rw,ry,cw-rx-rw,rh),(0,ry+rh,cw,ch-ry-rh)):
                canvas.native.blit(self.shield_bank,(x+a,y+b,w,h),(sx+a,sy+b,w,h))
            tile=head_data()['frames'][key][index];cols=head_data()['columns']
            canvas.native.blit(self.head_bank,(x+rx,y+ry,rw,rh),(tile%cols*rw,tile//cols*rh,rw,rh))
        glow=None
        if boss.state=='summon':glow=min(23,int(boss.timer/1.6*24))
        elif boss.state=='recover' and boss.timer<.4:glow=max(0,23-round(boss.timer/.4*23))
        if glow is not None:
            canvas.native.blit(self.invocation,(x,y,520,500),(glow%8*520,glow//8*500,520,500))

    def gate(self,canvas,x,y,timer):
        frame=int(timer*8)%8
        canvas.native.blit(self.effects,(round(x*SCALE)-80,round(y*SCALE)-40,160,80),(frame*160,0,160,80))
