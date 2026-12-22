"""Prebaked explorer atlas with separate geographic pins and GPU camera crop."""
from jumpingjack.image_loading import load_image
import json
import math
from functools import lru_cache
import pygame as pg
from jumpingjack.pad_prompts import render_prompt
from jumpingjack.portability import sys_font
from jumpingjack.world_journey import DESTINATIONS,project,route

VIEW=pg.Rect(102,210,1716,690)
MAP_SIZE=(6864,2760)
INK=(74,44,20)
RED=(151,43,24)
GOLD=(171,120,44)
# Screen-space offsets from each geographic pin; keep dense European sites apart.
LANDMARK_OFFSETS=((125,100),(155,-70),(-105,-125),(45,-110),(-135,75))


def translated(text,code):
    if code=='fr':return text
    return {'GIZEH':'GIZA','ATHÈNES':'ATHENS','ÉGYPTE':'EGYPT','GRÈCE':'GREECE','BAVIÈRE':'BAVARIA',
            'ÉTATS-UNIS':'UNITED STATES','CALIFORNIE':'CALIFORNIA',
            'Entrée / A · Passer':'Enter / A · Skip'}.get(text,text)


class WorldAtlas:
    def __init__(self,assets):
        directory=assets/'world-map'
        self.paper=pg.transform.smoothscale(load_image(str(directory/'explorer-paper-v1.png')).convert(),(1920,1080))
        sheet=load_image(str(directory/'explorer-landmarks-v1.png')).convert_alpha()
        cw,ch=sheet.get_width()//3,sheet.get_height()//2
        self.landmarks=[]
        for index in range(5):
            cell=sheet.subsurface((index%3*cw,index//3*ch,cw,ch))
            image=cell.subsurface(cell.get_bounding_rect(min_alpha=20))
            factor=min(310/image.get_width(),145/image.get_height())
            self.landmarks.append(pg.transform.smoothscale(image,(round(image.get_width()*factor),round(image.get_height()*factor))))
        self.map=self.load_map(directory/'land-50m.geojson')
        self.paths=[route(i,i+1) for i in range(4)]
        self.dots=[]
        for color,radius in ((RED,3),((131,96,51),2),(GOLD,6)):
            image=pg.Surface((16,16),pg.SRCALPHA).convert_alpha();pg.draw.circle(image,color,(8,8),radius)
            self.dots.append(image)
        self.pins=[]
        font=sys_font(23,True,True)
        for color in (INK,RED,GOLD):
            row=[]
            for index in range(5):
                image=pg.Surface((40,40),pg.SRCALPHA).convert_alpha()
                pg.draw.circle(image,(248,229,187),(20,20),18)
                pg.draw.circle(image,color,(20,20),18,3)
                number=font.render(str(index+1),True,color);image.blit(number,number.get_rect(center=(20,19)))
                row.append(image)
            self.pins.append(row)
        self.fonts={};self.texts={}
        self.prepare('fr')

    @property
    def images(self):
        return [self.paper,self.map,*self.landmarks,*self.dots,*[p for row in self.pins for p in row],*self.texts.values()]

    @staticmethod
    @lru_cache(maxsize=1)
    def load_map(path):
        return WorldAtlas.cartography(json.loads(path.read_text(encoding='utf-8')))

    def text(self,text,size,color=INK,serif=False,code='fr'):
        text=translated(text,code);key=(text,size,color,serif)
        if key not in self.texts:
            if (size,serif) not in self.fonts:self.fonts[size,serif]=sys_font(size,serif)
            self.texts[key]=render_prompt(self.fonts[size,serif],text,color).convert_alpha()
        return self.texts[key]

    def prepare(self,code):
        for index,place in enumerate(DESTINATIONS):
            self.text(place.city,24,INK,True,code);self.text(place.city,43,INK,True,code)
            self.text(place.city,20,INK,True,code)
            self.text(self.caption(index,code),25,INK,True,code)
            self.text(place.country,21,GOLD,False,code)
            self.text(f'MONDE {index+1} / 5' if code=='fr' else f'WORLD {index+1} / 5',20,GOLD)
            self.text(f'JOUEUR {index+1}' if code=='fr' else f'PLAYER {index+1}',18,GOLD)
        self.text('Entrée / A · Passer',18,INK,False,code)

    @staticmethod
    def caption(index,code):
        destination=DESTINATIONS[index]
        return f'{"MONDE" if code=="fr" else "WORLD"} {index+1} / 5 · {translated(destination.city,code)} · {translated(destination.country,code)}'

    @staticmethod
    def cartography(data):
        image=pg.Surface(MAP_SIZE,pg.SRCALPHA).convert_alpha()
        mask=pg.Surface(MAP_SIZE,pg.SRCALPHA).convert_alpha()
        def point(lon,lat):
            u,v=project(lon,lat);return round(u*MAP_SIZE[0]),round(v*MAP_SIZE[1])
        polygons=[]
        for feature in data['features']:
            geom=feature['geometry']
            polys=geom['coordinates'] if geom['type']=='MultiPolygon' else [geom['coordinates']]
            for polygon in polys:
                outer=[point(*p) for p in polygon[0]]
                pg.draw.polygon(image,(197,153,82,58),outer)
                pg.draw.polygon(mask,(255,255,255,255),outer)
                polygons.append(outer)
                for hole in polygon[1:]:
                    ring=[point(*p) for p in hole]
                    pg.draw.polygon(image,(0,0,0,0),ring);pg.draw.polygon(mask,(0,0,0,0),ring)
        hatch=pg.Surface(MAP_SIZE,pg.SRCALPHA).convert_alpha()
        for offset in range(-MAP_SIZE[1],MAP_SIZE[0],24):
            pg.draw.line(hatch,(100,64,27,24),(offset,MAP_SIZE[1]),(offset+MAP_SIZE[1],0),1)
        hatch.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT);image.blit(hatch,(0,0))
        for lon in range(-150,180,30):pg.draw.line(image,(128,91,44,40),point(lon,85),point(lon,-60),1)
        for lat in range(-45,85,15):pg.draw.line(image,(128,91,44,40),point(-180,lat),point(180,lat),1)
        for polygon in polygons:
            pg.draw.lines(image,(94,58,23,195),True,polygon,3)
        return image

    def draw(self,game,journey):
        native=game.native_canvas;code=game.settings.language
        native.blit(self.paper,(0,0))
        camera=pg.Rect(*(round(n) for n in journey.camera(MAP_SIZE)))
        native.blit(self.map,VIEW,camera)
        native.rect((152,108,49,90),VIEW,1)
        def screen(u,v):return (VIEW.x+(u*MAP_SIZE[0]-camera.x)*VIEW.w/camera.w,
                                VIEW.y+(v*MAP_SIZE[1]-camera.y)*VIEW.h/camera.h)
        def place(image,x,y,center=True):
            rect=image.get_rect(center=(round(x),round(y))) if center else image.get_rect(topleft=(round(x),round(y)))
            if VIEW.contains(rect):native.blit(image,rect)
        # Illustrations follow the same projected anchors as pins. Their modest
        # screen-space growth preserves readability instead of magnifying 4x.
        landmarks=[]
        for index,destination in enumerate(DESTINATIONS):
            if journey.introducing and index!=0:continue
            x,y=screen(*project(destination.longitude,destination.latitude))
            dx,dy=LANDMARK_OFFSETS[index]
            image=self.landmarks[index]
            scale=(.62+.18*journey.zoom_progress)
            rect=pg.Rect(0,0,round(image.get_width()*scale),round(image.get_height()*scale))
            rect.center=(round(x+dx),round(y+dy))
            clipped=rect.clip(VIEW)
            if clipped.w and clipped.h:
                source=pg.Rect(round((clipped.x-rect.x)*image.get_width()/rect.w),
                               round((clipped.y-rect.y)*image.get_height()/rect.h),
                               round(clipped.w*image.get_width()/rect.w),
                               round(clipped.h*image.get_height()/rect.h))
                native.blit(image,clipped,source)
            # A discreet dotted leader ties each engraving to its exact location.
            distance=math.hypot(dx,dy)
            edge=min(rect.w*.5*distance/abs(dx),rect.h*.5*distance/abs(dy))
            for step in range(22,round(max(22,distance-edge-8)),10):
                place(self.dots[1],x+dx*step/distance,y+dy*step/distance)
            landmarks.append((index,x,y,rect))
        for leg in range(0 if journey.introducing else journey.source+1):
            path=self.paths[leg]
            points=[screen(*p) for p in path]
            length=sum(math.dist(a,b) for a,b in zip(path,path[1:]))*VIEW.w
            count=max(12,min(140,round(length/9)))
            progress=journey.progress if leg==journey.source else 1.
            for number in range(math.floor(count*progress)+1):
                t=min(1.,number/count)*(len(path)-1);index=min(len(path)-2,int(t));p=t-index
                x=points[index][0]+(points[index+1][0]-points[index][0])*p
                y=points[index][1]+(points[index+1][1]-points[index][1])*p
                place(self.dots[0 if leg==journey.source else 1],x,y)
        if not journey.introducing:
            path=self.paths[journey.source];t=journey.progress*(len(path)-1);index=min(len(path)-2,int(t));p=t-index
            u=path[index][0]+(path[index+1][0]-path[index][0])*p;v=path[index][1]+(path[index+1][1]-path[index][1])*p
            place(self.dots[2],*screen(u,v))
        for index,x,y,rect in landmarks:
            destination=DESTINATIONS[index]
            state=1 if index==journey.target else 2 if index<=journey.source else 0
            place(self.pins[state][index],x,y)
            label=self.text(destination.city,24,INK,True,code)
            place(label,rect.centerx,rect.bottom+16)
        caption=self.text(self.caption(journey.target,code),25,INK,True,code)
        native.blit(caption,caption.get_rect(center=(1090,975)))
        hint=self.text(game.bindings.pair('confirm',code)+' · '+('Passer' if code=='fr' else 'Skip'),18,INK,False,code)
        native.blit(hint,hint.get_rect(bottomright=(1790,195)))
        if game.hotseat is not None:
            label=f'JOUEUR {game.hotseat.active+1}' if code=='fr' else f'PLAYER {game.hotseat.active+1}'
            native.blit(self.text(label,18,GOLD),(128,175))
