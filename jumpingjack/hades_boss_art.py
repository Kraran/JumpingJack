"""Resident Tartarus arena, rigid skull guard and violet bident fire."""
import pygame as pg
from jumpingjack.forge_fire import ForgeFire
from jumpingjack.ares_animation import head_index
from jumpingjack.gpu_render import SCALE
from jumpingjack.hades import geometry
from jumpingjack.image_loading import load_image
from jumpingjack.sobek import BOSS_FOOT,DAIS
from jumpingjack.sobek_art import SobekArt


def violet(source):
    image=pg.transform.grayscale(source)
    image.fill((195,99,255),special_flags=pg.BLEND_RGB_MULT)
    image.fill((34,4,65),special_flags=pg.BLEND_RGB_ADD)
    return image


class ArenaFire(ForgeFire):
    """Cup centres in the 1920 × 1162 painting, ordered by depth."""
    sheet_name='necropolis-fire.png'
    rate=40
    groups=(
        (124,176,255,((89,614),(1832,614))),
        (80,112,241,((397,628),(1523,628))),
        (57,78,228,((636,630),(1283,630))),
        (38,51,211,((762,632),(1158,632))),
        (34,45,205,((851,632),(1068,632))),
    )

    def __init__(self,root,plate):
        super().__init__(root)
        self.reflections=[]
        for _atlas,cells,x,y,w,rate,phase in self.fires:
            h=cells[0][3]
            # Continue the fluting above the old flame into a diffuse halo.
            # Feather the patch into the painting without touching the bowl.
            for row in range(h):
                t=row/h
                for col in range(w):
                    u=abs(col/w-.5)
                    fade=min(1.,t*9,max(0.,(.33+.17*t-u)*9))
                    if not fade:continue
                    background=plate.get_at((x+col,y-1))
                    if background.r>background.b*1.5:background=(74,23,55)
                    old=plate.get_at((x+col,y+row))
                    light=t*(1-2*u)
                    haze=min(1.,t*1.6)
                    tint=(48+93*light,17+33*light,76+134*light)
                    plate.set_at((x+col,y+row),tuple(round(a*(1-fade)+fade*(b*(1-haze)+c*haze))
                                                     for a,b,c in zip(old,background,tint)))
            self.reflections.append((x,round(plate.get_height()*.60+h*.39),w,rate,phase))
        # A soft elongated pool of light pulses with the plume above it.
        self.glows={}
        for atlas,(w,h,_,_) in zip(self.images,self.groups):
            glow=pg.Surface((w*16,h)).convert()
            for level in range(16):
                cell=pg.Rect(level*w,0,w,h)
                for i in range(30,0,-1):
                    color=tuple(round(c*(1-i/31)**2*level/15) for c in (49,14,76))
                    pg.draw.ellipse(glow,color,cell.scale_by(i/30))
            levels=[]
            for i in range(120):
                area=(i%12*w,i//12*h,w,h)
                # Remove any bright pixels sampled from the preceding cell
                # while reducing the sheet to the more distant fire sizes.
                atlas.fill((0,0,0),(*area[:2],w,2))
                levels.append(pg.transform.average_color(atlas,area)[2])
            levels=[sum(levels[j%120] for j in range(i-3,i+4))/7 for i in range(120)]
            low=min(levels);span=max(1,max(levels)-low)
            levels=[(round(15*(value-low)/span)*w,0,w,h) for value in levels]
            self.glows[w]=(glow,levels)
        self.images.extend(glow for glow,_ in self.glows.values())

    def draw(self,native,offset,time):
        super().draw(native,offset,time)
        for x,y,w,rate,phase in self.reflections:
            glow,levels=self.glows[w]
            native.blit_additive(glow,(x,y),levels[(int(time*rate)+phase)%120])


class HadesBossArt(SobekArt):
    def __init__(self,assets,tower,common,zeus):
        root=assets/'hades'
        self.tower=tower
        self.meta=geometry()
        source=load_image(root/'arena.png').convert()
        self.plate=pg.transform.smoothscale(source,(1920,1162)).subsurface((0,0,1920,1080)).copy()
        self.fire=ArenaFire(root,self.plate)
        stone=load_image(root/'royal-dais.png').convert_alpha()
        # The playable plane crosses the middle of the polished top.
        self.deck_depth=11
        self.dais=pg.transform.smoothscale(stone.subsurface(stone.get_bounding_rect(128)),
                                           (round(DAIS[2]*SCALE),round(DAIS[3]*SCALE)+self.deck_depth))
        self.body=load_image(root/'body.png').convert_alpha()
        self.heads=load_image(root/'heads.png').convert_alpha()
        self.shield=load_image(root/'skull.png').convert_alpha()
        self.charge=violet(zeus.charge)
        # A white core between the two prongs stays legible against the lava.
        for i in range(24):
            center=(i%8*160+80,i//8*160+80)
            pulse=abs(i%12-6)
            for radius,color in ((23+pulse,(141,39,255,90)),(14+pulse,(213,119,255,180)),(8+pulse,(255,240,255,250))):
                pg.draw.circle(self.charge,color,center,radius)
        self.shadow=pg.Surface((400,24),pg.SRCALPHA).convert_alpha()
        for center in (120,300):
            for r in range(43,10,-1):
                pg.draw.ellipse(self.shadow,(16,6,26,round(210*(1-r/44))),(center-r,12-r//5,2*r,2*(r//5)))
        self.fireballs=violet(common.fireballs)
        self.fire_impacts=violet(common.fire_impacts)
        self.effects=common.effects
        self.health_images=zeus.health_images
        self.images=[self.plate,self.dais,self.shadow,self.body,self.heads,self.shield,self.charge,self.fireballs,self.fire_impacts]
        self.images.extend(self.fire.images)

    def background(self,canvas):
        canvas.native.blit(self.plate,(0,0))
        canvas.native.blit(self.dais,(round(DAIS[0]*SCALE),round(DAIS[1]*SCALE)-self.deck_depth))

    def platform(self,canvas,p,greek):
        key=(4,int(p.w))
        canvas.native.blit(self.tower.ledges[key],(round(p.x*SCALE)-self.tower.offsets[key],round(p.y*SCALE)))

    def draw(self,canvas,boss,alpha,*,arena_fire=True):
        if arena_fire:self.fire.draw(canvas.native,0,boss.clock)
        frame=self.meta['frames'][boss.animation_frame_key()]
        x=round(boss.x*SCALE)-frame['anchor']
        y=round(BOSS_FOOT*SCALE)-self.meta['foot']
        index=head_index(boss,alpha)
        dying=boss.state in ('defeat','done')
        opacity=round(255*min(1.,max(0.,(2.7-boss.timer)/1.8))) if dying else 255
        blit=canvas.native.blit_faded
        blit(self.shadow,(x,y+436),(0,0,400,24),opacity)
        for a,b,w,h in ((0,0,114,110),(264,0,136,110),(0,110,400,350)):
            blit(self.body,(x+a,y+b),(a,b,w,h),opacity)
        blit(self.heads,(x+114,y),(index%5*150,index//5*110,150,110),opacity)
        sx,sy=frame['shield']
        blit(self.shield,(x+sx,y+sy),(0,0,188,188),opacity)
        if boss.state in ('aim','volley','summon','phase'):
            i=int(boss.clock*24)%24
            gain=min(1.,boss.timer/.55) if boss.state in ('aim','summon') else 1.
            tx,ty=frame['bolt_tip']
            blit(self.charge,(x+tx-80,y+ty-80),(i%8*160,i//8*160,160,160),round(255*gain))
        if dying:
            for i in range(18):
                age=boss.timer-i*.13
                if 0<=age<.5:
                    self.fire_impact(canvas,(boss.x+(i*83%157)-78,290+i*13,age,age),alpha)
