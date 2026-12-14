"""Supported Hades paintings, resident terrain and individually fractured pits."""
import json,math
from functools import lru_cache
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel
from jumpingjack.quay_granite import joined
from jumpingjack.secret_olympus_art import fractured_banks
from jumpingjack.hades_levels import LEVELS
from jumpingjack.styx import Styx
from jumpingjack.forge_lava import ForgeLava
from jumpingjack.forge_fire import ForgeFire,NecropolisFire,TartarusBraziers
from jumpingjack.hades_exit import TartarusDoors


WALL_WIDTH=172
WALL_LIP=pixel(80*SCALE)
WALL_BLEND=128
WALL_PARALLAX=.55
TOWER_PARALLAX=.20


def rock_wall(source,side):
    """Prepare a seamless rock strip with an irregular, feathered inner edge."""
    height=source.get_height()-WALL_BLEND
    wall=pg.Surface((WALL_WIDTH,height),pg.SRCALPHA).convert_alpha()
    wall.blit(source,(0,0),(0,0,WALL_WIDTH,height))
    for y in range(WALL_BLEND):
        blend=y/(WALL_BLEND-1)
        blend=blend*blend*(3-2*blend)
        row=source.subsurface((0,height+y,WALL_WIDTH,1)).copy()
        row.set_alpha(round(255*(1-blend)))
        wall.blit(row,(0,y))
    for y in range(height):
        angle=math.tau*y/height+side*1.7
        edge=WALL_LIP+10*math.sin(5*angle)+7*math.sin(11*angle)+4*math.cos(19*angle)
        for x in range(WALL_LIP-35,WALL_WIDTH):
            alpha=max(0.,min(1.,(edge+24-x)/46))
            color=wall.get_at((x,y))
            color.a=round(255*alpha*alpha*(3-2*alpha))
            wall.set_at((x,y),color)
    return pg.transform.flip(wall,True,False) if side else wall


class HadesArt:
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        directory=assets/'hades';metadata=json.loads((directory/'ledges.json').read_text(encoding='utf-8'))
        self.images=[];self.backgrounds={};self.floors={};self.ledges={};self.offsets={};self.walls={};self.depths={};self.beams={}
        for stage,config in LEVELS.items():
            bg=load_image(directory/f'background-{stage}.png').convert();self.backgrounds[stage]=bg;self.images.append(bg)
            if stage==1:
                self.styx=Styx(bg)
                self.images.extend(self.styx.images)
            elif stage==2:
                self.lava=ForgeLava(directory)
                self.images.append(self.lava.atlas)
                self.fire=ForgeFire(directory)
                self.images.extend(self.fire.images)
            elif stage==3:
                self.necropolis_fire=NecropolisFire(directory,bg)
                self.images.extend(self.necropolis_fire.images)
            stone=joined(load_image(directory/f'ground-{stage}.png').convert());self.images.append(stone)
            depth=pg.Surface((1920,300),pg.SRCALPHA).convert_alpha()
            for y in range(300):pg.draw.line(depth,(4,7,12,min(240,45+y)),(0,y),(1919,y))
            self.depths[stage]=depth;self.images.append(depth)
            for index,(a,b) in enumerate(config.FLOORS):
                width=pixel((b-a)*SCALE);image=pg.Surface((width,300),pg.SRCALPHA).convert_alpha()
                for x in range(0,width,1440):image.blit(stone,(x,0),(0,0,min(1440,width-x),300))
                if stage!=4:fractured_banks(image,stone,index+stage*11,a!=0,b!=config.LENGTH+128)
                self.floors[stage,a]=image;self.images.append(image)
            for width in sorted({p[2] for p in config.LEDGES}):
                item=metadata[str(stage)][str(width)];image=load_image(directory/item['image']).convert_alpha()
                self.ledges[stage,width]=image;self.offsets[stage,width]=item['anchor_x'];self.images.append(image)
            if config.LINTELS:
                self.beams[stage]=load_image(directory/f'beam-{stage}.png').convert_alpha()
                self.images.append(self.beams[stage])
            if stage==4:
                self.tower_fire=TartarusBraziers(directory,bg)
                self.images+=self.tower_fire.images
                self.doors=TartarusDoors(directory,bg)
                self.images.append(self.doors.atlas)
                basalt=load_image(directory/'tower-basalt.png').convert()
                self.walls[0]=rock_wall(basalt.subsurface((172,0,WALL_WIDTH,basalt.get_height())),0)
                self.walls[1200]=rock_wall(basalt.subsurface((670,0,WALL_WIDTH,basalt.get_height())),1)
                self.images+=list(self.walls.values())

    def background(self,native,stage,camera,camera_y=0.,time=0.):
        image=self.backgrounds[stage]
        if stage==4:
            offset=pixel(camera_y*SCALE*TOWER_PARALLAX)
            native.blit(image,(0,0),(0,offset,1920,1080))
            self.tower_fire.draw(native,0,time,vertical_offset=offset)
            side_offset=pixel(camera_y*SCALE*WALL_PARALLAX)
            for x,wall in self.walls.items():
                left=pixel(x*SCALE)-(WALL_WIDTH-WALL_LIP if x else 0)
                period=wall.get_height()
                for y in range(-(side_offset%period),1080,period):
                    native.blit(wall,(left,y))
        else:
            offset=pixel(camera*SCALE*.16)
            native.blit(image,(0,0),(offset,0,1920,1080))
            if stage==1:self.styx.draw(native,offset,time)
            elif stage==2:
                self.lava.draw(native,offset,time)
                self.fire.draw(native,offset,time)
            elif stage==3:self.necropolis_fire.draw(native,offset,time)
            native.blit(self.depths[stage],(0,930))
            return

    def platform(self,native,stage,p,camera,camera_y=0.):
        if p.kind in ('temple_ceiling','hades_wall'):return
        if p.y<camera_y-200 or p.y>camera_y+720:return
        left=pixel((p.x-camera)*SCALE)
        if p.kind=='hades_lintel':
            image=self.beams[stage];left-=self.offsets[stage,int(p.w)]
        elif p.ground:image=self.floors[stage,int(p.x)]
        else:
            image=self.ledges[stage,int(p.w)];left-=self.offsets[stage,int(p.w)]
        if left+image.get_width()<=0 or left>=1920:return
        native.blit(image,(left,pixel(p.y*SCALE)))
