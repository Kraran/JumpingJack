"""Scene drawing for Game: background, platforms, hero, enemies and frame presentation."""
from __future__ import annotations
import math
import time
import pygame as pg
from jumpingjack import bavaria_levels,hollywood_levels,new_york_levels
from jumpingjack.campaign import TERRACED
from jumpingjack.castle_exit import CastleExit,APPROACH as CASTLE_APPROACH
from jumpingjack.gpu_render import DESIGN,SCALE,draw
from jumpingjack.hero_death import CAPTURE as DEATH_CAPTURE,smooth as death_smooth
from jumpingjack.level_geometry import WORLD
from jumpingjack.medallion import position as medallion_position
from jumpingjack.menu import PAGES as MENU_PAGES
from jumpingjack.obelisk import GROUND_Y
from jumpingjack.rendering import pixel
from jumpingjack.resurrection import REAPPEAR
from jumpingjack.temple_exit import APPROACH
from jumpingjack.terrain import DuneGround
from jumpingjack.tower_art import VerticalCanvas

# Same values as in main.py; tests/test_regressions.py checks that they match.
GOLD=(237,194,105)
VIEW_W,VIEW_H=DESIGN


class SceneDrawing:
    def background(self,cam):
        if self.in_malibu and (self.state not in MENU_PAGES or self.state=='pause'):
            alpha=getattr(self,'render_alpha',1.)
            time=self.previous_elapsed+(self.elapsed-self.previous_elapsed)*alpha
            self.malibu_art.background(self.native_canvas,cam,time);return
        if self.in_sewers and (self.state not in MENU_PAGES or self.state=='pause'):
            alpha=getattr(self,'render_alpha',1.)
            time=self.previous_elapsed+(self.elapsed-self.previous_elapsed)*alpha
            self.sewer_art.background(self.native_canvas,self.sewer_stage,cam,time=time);return
        if self.in_crypt and (self.state not in MENU_PAGES or self.state=='pause'):
            alpha=getattr(self,'render_alpha',1.)
            self.crypt_art.background(self.native_canvas,cam,
                self.previous_elapsed+(self.elapsed-self.previous_elapsed)*alpha);return
        if self.in_hades and (self.state not in MENU_PAGES or self.state=='pause'):
            alpha=getattr(self,'render_alpha',1.)
            self.hades_art.background(self.native_canvas,self.secret_hades['stage'],cam,0.,
                self.previous_elapsed+(self.elapsed-self.previous_elapsed)*alpha);return
        if self.in_secret_excursion and (self.state not in MENU_PAGES or self.state=='pause'):
            alpha=getattr(self,'render_alpha',1.)
            (self.secret_olympus_art if self.in_secret_olympus else self.secret_cave_art).background(self.native_canvas,cam,
                self.previous_elapsed+(self.elapsed-self.previous_elapsed)*alpha);return
        if self.level_id in hollywood_levels.LEVELS and (self.state not in MENU_PAGES or self.state=='pause'):
            alpha=getattr(self,'render_alpha',1.)
            self.hollywood_art.background(self.canvas,cam,self.level_id,
                self.prev_cam_y+(self.cam_y-self.prev_cam_y)*alpha,
                self.previous_elapsed+(self.elapsed-self.previous_elapsed)*alpha)
            return
        if self.level_id in new_york_levels.LEVELS and (self.state not in MENU_PAGES or self.state=='pause'):
            alpha=getattr(self,'render_alpha',1.)
            self.new_york_art.background(self.canvas,cam,self.level_id,self.prev_cam_y+(self.cam_y-self.prev_cam_y)*alpha,
                                         self.previous_elapsed+(self.elapsed-self.previous_elapsed)*alpha)
            return
        if self.level_id in bavaria_levels.LEVELS and (self.state not in MENU_PAGES or self.state=='pause'):
            alpha=getattr(self,'render_alpha',1.)
            self.bavaria_art.background(self.canvas,cam,self.level_id,self.prev_cam_y+(self.cam_y-self.prev_cam_y)*alpha,
                                       self.previous_elapsed+(self.elapsed-self.previous_elapsed)*alpha)
            return
        if self.level_id>=5 and (self.state not in MENU_PAGES or self.state=='pause'):
            alpha=getattr(self,'render_alpha',1.)
            self.greece_art.background(self.canvas,cam,self.level_id,self.prev_cam_y+(self.cam_y-self.prev_cam_y)*alpha,
                                       self.previous_elapsed+(self.elapsed-self.previous_elapsed)*alpha)
            return
        if self.level_id==3 and (self.state not in MENU_PAGES or self.state=='pause'):
            self.temple_art.background(self.canvas,cam,self.elapsed)
            return
        if self.level_id==2 and self.state not in ('title','settings','controls'):
            self.desert_art.background(self.canvas,cam)
            return
        if self.level_id==1 and (self.state not in MENU_PAGES or self.state=='pause'):
            self.egypt_scenery.draw(self.native_canvas,cam*SCALE)
        else:
            for layer in self.background_layers:
                layer.draw(self.native_canvas,cam*SCALE)
                if self.state=='title' and layer.name=='far':
                    self.menu.atmosphere.clouds(self.native_canvas,pg.time.get_ticks()*.001)
        # Atmospheric haze is translucent, preserving the photographed stone.
        self.canvas.blit(self.haze,(0,500))

    def platform(self,p,cam):
        if self.in_malibu:
            self.malibu_art.platform(self.canvas,p,cam);return
        if self.in_sewers:
            self.sewer_art.platform(self.native_canvas,p,cam,stage=self.sewer_stage);return
        if p.kind in ('secret_rubble','crypt_floor'):return
        if self.in_hades:
            self.hades_art.platform(self.native_canvas,self.secret_hades['stage'],p,cam);return
        if self.in_secret_excursion:
            (self.secret_olympus_art if self.in_secret_olympus else self.secret_cave_art).platform(self.native_canvas,p,cam);return
        x=p.x-cam;y=int(p.y);w=int(p.w);h=int(p.h)
        if x>VIEW_W+60 or x+w<-60:return
        if self.level_id in hollywood_levels.LEVELS:
            self.hollywood_art.platform(self.canvas,p,cam,self.level_id)
            return
        if self.level_id in new_york_levels.LEVELS:
            self.new_york_art.platform(self.canvas,p,cam,self.level_id)
            return
        if self.level_id in bavaria_levels.LEVELS:
            self.bavaria_art.platform(self.canvas,p,cam,self.level_id)
            if p.spiked:self.spike_sprites.draw(self.canvas,p,cam)
            return
        if self.level_id>=5:
            self.greece_art.platform(self.canvas,p,cam)
            if p.spiked:self.spike_sprites.draw(self.canvas,p,cam)
            return
        if self.level_id==3 and p.ground:
            self.temple_art.floor(self.canvas,p,cam);return
        if self.level_id==2:
            if p.kind=='dune':
                self.desert_art.dune_floor(self.canvas,p,cam);return
            if p.kind in ('rock','bridge'):
                self.desert_art.platform(self.canvas,p,cam);return
            if p.ground:
                self.desert_art.sand_floor(self.canvas,p,cam);return
        if not p.ground:
            self.platform_sprites.draw(self.canvas,p,cam)
            if p.spiked:self.spike_sprites.draw(self.canvas,p,cam)
            return
        draw.rect(self.canvas,(58,50,37),(x+5,y+10,w,h))
        for tx in range(max(0,math.floor(-x/128)),math.ceil(w/128)):
            tile=self.tiles[(int(p.x)//10+tx)%4]
            tw=min(128,w-tx*128)
            for ty in range(0,h,128):
                self.canvas.blit(tile,(x+tx*128,y+ty),(0,0,tw,min(128,h-ty)))
        draw.rect(self.canvas,(229,190,125),(x-4,y,w+8,7))
        draw.line(self.canvas,(103,73,41),(x,y+15),(x+w,y+15),3)

    def draw_hero_shadow(self,x,y,alpha):
        h=self.hero
        if not h.grounded:return
        world_x=h.px+(h.x-h.px)*alpha
        if self.level_id==2:
            ground=next((p for p in self.platforms if isinstance(p,DuneGround)
                         and p.x<=world_x<p.x+p.w and abs(y-p.height_at(world_x))<2),None)
            if ground is not None:
                self.desert_art.dune_shadow.draw(self.canvas,ground,world_x,world_x-x)
                return
        world_y=h.py+(h.y-h.py)*alpha
        self.hero_shadow.draw(self.canvas,self.collision_platforms(),world_x,world_y,x,y)

    def draw_partner(self,cam,alpha):
        other=getattr(self,'partner',None)
        if other is None:return
        h=other.hero
        original=other.canvas
        try:
            other.canvas=self.canvas
            if other.hero_death.active or other.resurrection.active or other.invuln<=0 or int(other.time*12)%2==0:
                other.draw_hero(h.px+(h.x-h.px)*alpha-cam,h.py+(h.y-h.py)*alpha,alpha)
            other.solar.draw(self.canvas,h,other.ray_obstacles(),cam,alpha)
            for x,y,_,_,life,color in other.particles:
                draw.circle(self.canvas,color,(x-cam,y),max(1,int(life*5)))
        finally:other.canvas=original

    def draw_hero(self,x,y,alpha=1):
        h=self.hero;t=self.time;f=h.face
        if self.resurrection.active and (not self.resurrection.spawned or self.resurrection.time(alpha)<REAPPEAR):return
        if self.hero_death.active or (self.state=='game_over' and self.hero_death.elapsed>0):
            jenny=self.jenny_deaths if self.character=='jenny' else None
            if self.hero_death.kind in ('pit','secret_pit'):
                clip='float' if self.hero_animation.state=='float' else 'fall'
                self.pit_death_sprites.draw(self.canvas,self.hero_death,h,x,y,alpha,self.animation_bank.clips[clip][0],jenny=jenny)
                return
            if self.hero_death.kind in ('water','water_fall'):
                self.water_death_sprites.draw(self.canvas,self.hero_death,h,x,y,alpha,self.animation_bank,
                                              corpse=self.beetle_death_sprites,jenny=jenny)
                return
            if self.hero_death.kind=='fire':
                self.fire_death_sprites.draw(self.canvas,self.hero_death,h,x,y,alpha,
                                            violet=getattr(self.sobek,'save_key',None)=='hades',jenny=jenny)
                return
            if self.hero_death.kind=='laser':
                self.laser_death_sprites.draw(self.canvas,self.hero_death,h,x,y,alpha,jenny=jenny)
                return
            if self.hero_death.kind=='blade':
                self.blade_death_sprites.draw(self.canvas,self.hero_death,h,x,y,alpha,jenny=jenny)
                return
            if self.hero_death.kind=='sword':
                self.sword_death_sprites.draw(self.canvas,self.hero_death,h,x,y,alpha,jenny=jenny)
                return
            if self.hero_death.electrical:
                self.beetle_death_sprites.draw(self.canvas,self.hero_death,h,x,y,alpha,jenny=jenny)
                return
            elapsed=self.hero_death.time(alpha)
            if elapsed>=DEATH_CAPTURE:return
            p=death_smooth(elapsed/DEATH_CAPTURE)
            x+=(self.hero_death.x+self.hero_death.facing*85-self.hero_death.hero_x)*p
            y+=(self.hero_death.y-self.hero_death.hero_y)*p-math.sin(p*math.pi)*10
            self.animation_bank.clips['fall'][0].draw(self.canvas,x,y,self.hero_death.hero_face)
            return
        entrance_approach=CASTLE_APPROACH if isinstance(self.temple_exit,CastleExit) else APPROACH
        if self.temple_exit.active and self.temple_exit.elapsed>=entrance_approach:
            sprites=self.castle_exit_sprites if isinstance(self.temple_exit,CastleExit) else self.temple_exit_sprites
            if self.character=='jenny':
                sprites=self.jenny_castle if isinstance(self.temple_exit,CastleExit) else self.jenny_temple
            sprites.draw(self.canvas,self.temple_exit,h,h.px+(h.x-h.px)*alpha-x,alpha)
            return
        if self.animation_bank:
            self.draw_hero_shadow(x,y,alpha)
            if 'turn_ground' in self.animation_bank.clips:f=self.hero_animation.render_facing(alpha)
            self.hero_animation.sample(self.animation_bank,alpha).draw(self.canvas,x,y,f)
            return
        if self.hero_sprites:
            if h.grounded:
                frame=int(t*12)%4 if abs(h.vx)>20 else 4
                self.draw_hero_shadow(x,y,alpha)
            else:frame=6 if h.floating else (5 if h.vy<0 else 7)
            image=self.hero_sprites[frame][0 if f>0 else 1]
            offset=0 if frame==6 else f*7
            self.canvas.blit_native(image,(x-offset,y+2),'midbottom')
            return
        # Cape is animated independently of the collision body.
        stride=math.sin(t*14)*min(abs(h.vx)/340,1)*8 if h.grounded else 5
        pts=[(x-f*9,y-43),(x-f*27,y-37),(x-f*(38+math.sin(t*9)*6),y-12),(x-f*17,y-17),(x-f*6,y-25)]
        draw.polygon(self.canvas,(103,29,39),pts)
        draw.lines(self.canvas,(224,83,65),False,pts[:3],3)
        for side in (-1,1):
            hip=(x+side*6,y-23);foot=(x+side*(9+stride),y-3)
            draw.line(self.canvas,(24,57,73),hip,foot,9)
            draw.line(self.canvas,GOLD,(foot[0]-3,foot[1]),(foot[0]+f*7,foot[1]),6)
        draw.polygon(self.canvas,(33,103,121),[(x-12,y-43),(x+12,y-43),(x+10,y-23),(x-9,y-23)])
        draw.line(self.canvas,GOLD,(x-10,y-24),(x+10,y-24),4)
        draw.polygon(self.canvas,GOLD,[(x,y-40),(x+6,y-34),(x,y-28),(x-6,y-34)])
        for side in (-1,1):
            raised=h.floating or not h.grounded
            hand=(x+side*22,y-44 if raised else y-27+side*stride*.4)
            draw.line(self.canvas,(36,104,121),(x+side*10,y-40),hand,7)
            draw.circle(self.canvas,(239,189,124),(int(hand[0]),int(hand[1])),4)
        draw.circle(self.canvas,(220,168,109),(int(x),int(y-51)),10)
        draw.arc(self.canvas,GOLD,(x-11,y-63,22,23),0,math.pi,5)
        draw.rect(self.canvas,(25,61,73),(x-9,y-55,18,6),border_radius=2)
        draw.line(self.canvas,(184,245,240),(x+f*2,y-52),(x+f*7,y-52),2)
        if h.floating:
            draw.arc(self.canvas,(169,231,223),(x-33,y-26,66,30),math.pi,math.tau,2)

    def draw_crocodiles(self,cam,alpha):
        holding_death=(self.resurrection.active and not self.resurrection.spawned
                       and self.hero_death.elapsed>0)
        # The world is frozen during resurrection; don't replay the last lunge
        # interval as the renderer's interpolation fraction cycles each frame.
        crocodile_alpha=1. if self.resurrection.active else alpha
        for index,enemy in enumerate(self.crocodiles):
            if (self.hero_death.active or holding_death or (self.state=='game_over' and self.hero_death.elapsed>0)) and self.hero_death.kind=='crocodile' and index==self.hero_death.index:
                self.hero_death_sprites.draw(self.canvas,self.hero_death,cam,crocodile_alpha,self.crocodile_sprites,
                                             jenny=self.jenny_deaths if self.character=='jenny' else None)
                continue
            if not enemy.alive and not (self.crocodile_sprites and self.crocodile_sprites.burn):continue
            x=enemy.px+(enemy.x-enemy.px)*crocodile_alpha-cam
            if not -180<x<VIEW_W+180:continue
            if enemy.alive:draw.ellipse(self.canvas,(81,69,44),(x-77,enemy.y-5,154,8))
            if self.crocodile_sprites:
                self.crocodile_sprites.sample(enemy,crocodile_alpha).draw(self.canvas,x,enemy.y,enemy.facing)
            else:
                # Visible fallback for development checkouts without the atlas.
                f=enemy.facing;y=enemy.y
                draw.polygon(self.canvas,(63,79,55),[(x-f*45,y-22),(x-f*145,y-44),(x-f*85,y-8),(x,y-5)])
                draw.ellipse(self.canvas,(68,85,58),(x-55,y-33,117,30))
                draw.rect(self.canvas,(83,99,65),(x+f*72-31,y-25,62,18),border_radius=5)
                draw.circle(self.canvas,(219,177,71),(x+f*64,y-28),3)

    def draw_desert_sign(self,cam):
        if self.level_id!=1:return
        x=WORLD-300-cam
        if -55.5<x<VIEW_W+55.5:
            # Bury the sandy foot slightly in the ground; this is scenery only.
            self.canvas.blit_native(self.desert_sign,(x-55.5,GROUND_Y-72))

    def draw_tower(self,alpha,started,present):
        render_y=self.prev_cam_y+(self.cam_y-self.prev_cam_y)*alpha
        camera=pixel(render_y*SCALE)/SCALE
        original=self.canvas
        tower=self.tower_config
        animation_time=self.previous_elapsed+(self.elapsed-self.previous_elapsed)*alpha
        # The sewer shafts draw with sewer_art only; tower_art belongs to Egypt.
        art=None if self.in_sewers else self.hades_art if self.in_hades else self.new_york_art if self.level_id==16 else self.bavaria_art if self.level_id==12 else self.tower_art
        if self.in_hades:
            art.background(self.native_canvas,4,0.,render_y,animation_time)
            if self.temple_exit.active or self.secret_hades['completed']:
                art.doors.draw(self.native_canvas,self.temple_exit,alpha,pixel(render_y*SCALE*.20))
        elif self.in_sewers:self.sewer_art.background(self.native_canvas,self.sewer_stage,vertical=render_y)
        elif self.level_id==12:art.background(original,0,12,render_y,animation_time)
        elif self.level_id==16:art.background(original,0,16,render_y,animation_time)
        else:art.background(original,render_y)
        self.canvas=VerticalCanvas(self.native_canvas,camera)
        try:
            if self.in_sewers:self.sewer_art.structure(self.canvas.native,self.sewer_stage,0.,camera)
            for x,y in tower.TORCHES:
                if camera-100<y<camera+VIEW_H+100:self.temple_art.draw_torch(self.canvas,x,y,animation_time)
            for platform in self.platforms:
                if self.in_sewers:
                    self.sewer_art.platform(self.canvas.native,platform,0.,camera,stage=self.sewer_stage);continue
                if self.in_hades:
                    art.platform(self.canvas.native,4,platform,0.,camera);continue
                margin=260 if platform.kind in ('city_roof','bavarian_roof') else 40
                if platform.ground:
                    art.structure(self.canvas,platform,camera)
                elif camera-margin<platform.y<camera+VIEW_H+margin:
                    if self.level_id==16:art.platform(self.canvas,platform,0,16,animation_time)
                    elif self.level_id==12:art.platform(self.canvas,platform,0,12)
                    else:self.platform_sprites.draw(self.canvas,platform,0)
                    if platform.spiked and self.level_id!=16:self.spike_sprites.draw(self.canvas,platform,0)
            if self.fauna:self.fauna_sprites.draw(self.canvas.native,self.fauna,0,alpha)
            for i,(x,y) in enumerate(self.gems):
                if i not in self.taken and camera-70<y<camera+VIEW_H+70:
                    self.crystal_sprites.draw(self.canvas,x,y,animation_time,i)
            if not self.in_sewers and (self.secret_hades['stage']-1 not in self.secret_hades['collected'] if self.in_hades else self.medallions.available(self.level_id)):
                x,y=medallion_position(animation_time,self.medallion_anchor)
                if camera-100<y<camera+VIEW_H+100:self.medallion_sprites.draw(self.canvas,x,y,animation_time)
            for obelisk in self.obelisks:
                if camera-50<obelisk.y<camera+VIEW_H+200:
                    self.obelisk_sprites.draw(self.canvas,obelisk,obelisk.x,obelisk.y,alpha)
            for i,x,y in self.beetles(alpha):
                if camera-100<y<camera+VIEW_H+100:
                    self.beetle_sprites.draw(self.canvas,self.beetle_motions[i].sample(alpha),x,y)
            for death in self.beetle_deaths:
                if camera-150<death.y<camera+VIEW_H+150:self.beetle_sprites.draw_death(self.canvas,death,alpha)
            for vase in self.vases:
                if camera-100<vase.floor<camera+VIEW_H+100:
                    self.obstacle_sprites.draw(self.canvas,vase,0,alpha)
            for enemy in self.scorpions:
                if camera-200<enemy.y<camera+VIEW_H+200:self.scorpion_sprites.draw(self.canvas,enemy,0,alpha)
            for enemy in self.gyrospheres:
                if camera-100<enemy.y<camera+VIEW_H+100:self.gyrosphere_sprites.draw(self.canvas,enemy,alpha,self.beetle_sprites)
            if self.in_hades:
                for enemy in self.hoplites:
                    if camera-150<enemy.y<camera+VIEW_H+150:self.hoplite_sprites.draw(self.canvas,enemy,0,alpha)
            if self.in_sewers:self.draw_crocodiles(0,alpha)
            for bolt in self.laser_bolts:
                if camera-100<bolt.y<camera+VIEW_H+100:self.scorpion_sprites.draw_bolt(self.canvas,bolt,0,alpha)
            self.draw_partner(0,alpha)
            hx=self.hero.px+(self.hero.x-self.hero.px)*alpha
            hy=self.hero.py+(self.hero.y-self.hero.py)*alpha
            if self.state=='game_over' or self.hero_death.active or self.resurrection.active or self.temple_exit.active or self.solar.active or self.invuln<=0 or int(self.time*12)%2==0:self.draw_hero(hx,hy,alpha)
            self.solar.draw(self.canvas,self.hero,self.collision_platforms(),0,alpha)
            for x,y,_vx,_vy,life,color in self.particles:
                if camera-30<y<camera+VIEW_H+30:draw.circle(self.canvas,color,(x,y),max(1,int(life*5)))
        finally:self.canvas=original
        if self.state!='win' and not self.temple_exit.active:self.hud(alpha)
        self.resurrection_sprites.draw(self.canvas,self.resurrection,alpha)
        if self.state=='play' and not self.temple_exit.active:
            operation=('DESCENTE' if self.settings.language=='fr' else 'DESCENT') if self.sewer_stage==1 else 'ASCENSION'
            self.hud_notice(f'{operation} : {tower.progress(self.hero.y)} %',152,16)
            if self.notice>0:self.hud_notice('POINT DE REPRISE ACTIVÉ',198,19)
        elif self.state=='pause':self.menu.draw(self)
        elif self.state=='win':
            self.draw_victory()
        elif self.state=='game_over':
            self.draw_game_over()
        self.draw_performance()
        if present:self.present_frame(started)

    def draw(self,alpha=1,present=True):
        if self.state=="duo":return self.duo.draw(present)
        if getattr(self,'attract',None) is not None and self.attract.active:
            self.attract.draw(present=present);return
        if self.achievements.pending and self.state in ('play','win') and not getattr(self,'is_attract',False):
            started=time.perf_counter()
            self.draw_scene(alpha,False)
            self.menu.achievements.notify(self)
            if present:self.present_frame(started)
        else:self.draw_scene(alpha,present)

    def draw_scene(self,alpha=1,present=True):
        started=time.perf_counter()
        self.sync_bezel()
        self.sync_menu_music()
        self.update_sound_positions()
        self.native_canvas.begin()
        alpha=max(0.,min(1.,alpha))
        if self.state=='travel':
            self.world_atlas.draw(self,self.world_journey)
            if present:self.present_frame(started)
            return
        if self.state in MENU_PAGES and self.state!='pause':
            if self.menu.origin=='title' and self.menu.title_image is not None:
                self.canvas.blit_native(self.menu.title_image,(0,0))
                if self.state=='title':self.menu.atmosphere.clouds(self.native_canvas,pg.time.get_ticks()*.001)
            else:self.background(0.)
            if self.state=='title':self.menu.atmosphere.lights(self.native_canvas,pg.time.get_ticks()*.001)
            self.menu.draw(self)
            if present:self.present_frame(started)
            return
        if self.sobek is not None or (self.state=='win' and self.secret_victory):
            self.draw_sobek(alpha,started,present);return
        if self.tower_config is not None:
            self.draw_tower(alpha,started,present);return
        original=self.canvas
        try:self.draw_horizontal(alpha,started,present)
        finally:self.canvas=original

    def draw_horizontal(self,alpha,started,present):
        render_cam=self.prev_cam+(self.cam-self.prev_cam)*alpha
        self.render_alpha=alpha
        self.background(render_cam)
        original=self.canvas
        if self.level_id in TERRACED and not self.in_secret_excursion:
            render_y=self.prev_cam_y+(self.cam_y-self.prev_cam_y)*alpha
            self.canvas=VerticalCanvas(self.native_canvas,render_y)
        # Snap once for the entire gameplay plane, independently of the layers.
        cam=pixel(render_cam*SCALE)/SCALE
        animation_time=self.previous_elapsed+(self.elapsed-self.previous_elapsed)*alpha
        if self.level_id==3 and self.secret_cave is None and not getattr(self,'is_attract',False):
            self.secret_entry_art.glow(self.native_canvas,cam,animation_time)
        if self.level_id==2:
            self.desert_art.river(self.canvas,cam,animation_time)
            self.desert_art.temple_background(self.canvas,cam)
        if self.in_sewers:
            for p in self.platforms:
                if not p.ground and -20<p.x-cam+p.w and p.x-cam<VIEW_W+20:
                    self.sewer_art.horizontal_support(self.native_canvas,p,cam)
        for p in self.platforms:
            self.platform(p,cam)
            if p.kind=='bavarian_bridge':self.bavaria_art.water(self.canvas,p,cam,animation_time)
        if not self.in_secret_excursion:self.pit_rims.draw(self.canvas,self.level_id,cam)
        if self.secret_entry_sealed:self.secret_entry_art.stones(self.native_canvas,cam)
        self.draw_desert_sign(cam)
        if self.fauna:self.fauna_sprites.draw(self.canvas.native,self.fauna,cam,alpha)
        if self.level_id==2:
            self.desert_art.shorelines(self.canvas,cam,animation_time)
            self.desert_art.dune_drifts.draw(self.canvas,cam,animation_time)
            self.desert_art.sand_gusts.draw(self.canvas,cam,animation_time)
            self.desert_art.reeds(self.canvas,cam)
        for i,(gx,gy) in enumerate(self.gems):
            if i in self.taken:continue
            x=gx-cam
            if not -30<x<VIEW_W+30:continue
            self.crystal_sprites.draw(self.canvas,x,gy,animation_time,i)
        if self.in_secret_excursion:
            for index,anchor in enumerate(self.secret_config.MEDALLIONS):
                if (self.secret_hades['stage']-1 if self.in_hades else index) in self.secret_state['collected']:continue
                mx,my=medallion_position(animation_time,anchor)
                if -80<mx-cam<VIEW_W+80:self.medallion_sprites.draw(self.canvas,mx-cam,my,animation_time)
        elif self.level_id not in self.medallions.claimed_levels:
            mx,my=medallion_position(animation_time,self.medallion_anchor)
            if -80<mx-cam<VIEW_W+80:self.medallion_sprites.draw(self.canvas,mx-cam,my,animation_time)
        for obelisk in self.obelisks:
            if -100<obelisk.x-cam<VIEW_W+100:
                # Seat the plinth in the surface without moving the checkpoint.
                base_y=obelisk.y+2 if self.level_id in (2,9,10) else obelisk.y
                self.obelisk_sprites.draw(self.canvas,obelisk,obelisk.x-cam,base_y,alpha)
        for i,ex,ey in self.beetles(alpha):
            x=ex-cam
            if self.beetle_sprites:
                if -100<x<VIEW_W+100:self.beetle_sprites.draw(self.canvas,self.beetle_motions[i].sample(alpha),x,ey)
                continue
            if -70<x<VIEW_W+70:
                wing=math.sin(self.time*13)*12
                draw.ellipse(self.canvas,(58,68,57),(x-32,ey-8-wing,30,12+abs(wing)))
                draw.ellipse(self.canvas,(58,68,57),(x+2,ey-8-wing,30,12+abs(wing)))
                draw.ellipse(self.canvas,(31,67,64),(x-12,ey-13,24,29))
                draw.ellipse(self.canvas,(183,148,73),(x-8,ey-10,16,22),2)
                draw.circle(self.canvas,(234,168,69),(x,ey-14),4)
        for death in self.beetle_deaths:
            if self.beetle_sprites:
                self.beetle_sprites.draw_death(self.canvas,death,alpha,cam)
        for vase in self.vases:
            if -100<vase.center-cam<VIEW_W+100:
                self.obstacle_sprites.draw(self.canvas,vase,cam,alpha)
        self.draw_crocodiles(cam,alpha)
        hoplite_alpha=1. if self.hero_death.active or self.resurrection.active else alpha
        for enemy in self.hoplites:(self.film_guard_sprites if self.level_id>=17 else self.city_guard_sprites if self.level_id>=13 and not self.in_sewers else self.knight_sprites if self.level_id>=9 and not self.in_sewers else self.hoplite_sprites).draw(self.canvas,enemy,cam,hoplite_alpha)
        for enemy in self.scorpions:
            if -200<enemy.x-cam<VIEW_W+200:self.scorpion_sprites.draw(self.canvas,enemy,cam,alpha)
        for enemy in self.gyrospheres:
            if -100<enemy.x-cam<VIEW_W+100:self.gyrosphere_sprites.draw(self.canvas,enemy,alpha,self.beetle_sprites,cam)
        for bolt in self.laser_bolts:self.scorpion_sprites.draw_bolt(self.canvas,bolt,cam,alpha)
        for enemy in self.sharks:
            if -220<enemy.x-cam<VIEW_W+220:self.shark_sprites.draw(self.canvas,enemy,cam,alpha,self.beetle_sprites)
        for guardian in self.vultures:
            gx,gy=guardian.position(alpha)
            if -180<gx-cam<VIEW_W+180:self.vulture_sprites.draw(self.canvas,guardian,cam,alpha)
        self.draw_partner(cam,alpha)
        hx=(self.hero.px+(self.hero.x-self.hero.px)*alpha)-cam
        hy=self.hero.py+(self.hero.y-self.hero.py)*alpha
        if self.state=='game_over' or self.hero_death.active or self.resurrection.active or self.temple_exit.active or self.solar.active or self.invuln<=0 or int(self.time*12)%2==0:self.draw_hero(hx,hy,alpha)
        self.solar.draw(self.canvas,self.hero,self.collision_platforms(),cam,alpha)
        if self.level_id==2:
            self.desert_art.bridge_foreground(self.canvas,self.platforms,cam)
            self.desert_art.temple_foreground(self.canvas,cam)
        elif self.level_id==3 and not self.in_secret_cave:self.temple_art.foreground(self.canvas,cam)
        for px,py,_vx,_vy,life,col in self.particles:
            draw.circle(self.canvas,col,(px-cam,py),max(1,int(life*5)))
        # Foreground sand follows the interpolated simulation clock, including pause.
        for i in range(0 if self.level_id>=5 else 35):
            x=(i*173+animation_time*(17+i%7)-cam*.65)%(VIEW_W+40)-20
            y=160+(i*97)%520+math.sin(animation_time+i)*9
            draw.line(self.canvas,(231,202,146),(x,y),(x+3,y))
        if not self.in_secret_excursion:self.pit_darkness.draw(self.canvas,self.pit_regions,self.level_id,cam)
        self.canvas=original
        if self.state!='win':self.hud(alpha)
        self.resurrection_sprites.draw(self.canvas,self.resurrection,alpha)
        if self.state=='pause':self.menu.draw(self)
        elif self.state=='win':
            self.draw_victory()
        elif self.state=='game_over':
            self.draw_game_over()
        if self.notice>0 and self.state=='play':self.hud_notice('POINT DE REPRISE ACTIVÉ',152,19)
        if self.malibu_fade and self.state=='play':
            t=1+self.malibu_fade/self.MALIBU_FADE_TIME if self.malibu_fade<0 else self.malibu_fade/self.MALIBU_FADE_TIME
            image=self.malibu_art.black
            self.native_canvas.blit_faded(image,(0,0),image.get_rect(),round(255*death_smooth(t)))
        self.draw_performance()
        if not present:return
        self.present_frame(started)

    def present_frame(self,started):
        if self.state!='play':self.draw_control_notice()
        self.screenshots.poll()
        capture=self.screenshots.requested
        if self.screenshots.notice and not capture:
            self.text(self.screenshots.notice,(VIEW_W/2,82),14,GOLD,center=True,outlined=True)
        submitted=time.perf_counter()
        self.submission_times.append(submitted-started)
        if capture:
            try:
                image=self.native_canvas.present(self.screen,capture=True)
                self.screenshots.submit(image)
            except (pg.error,OSError) as error:
                self.screenshots.fail(error)
                self.native_canvas.present(self.screen)
        else:self.native_canvas.present(self.screen)
        presented=time.perf_counter()
        self.present_times.append(presented-submitted)
        if self.last_present is not None:self.frame_intervals.append(presented-self.last_present)
        self.last_present=presented

