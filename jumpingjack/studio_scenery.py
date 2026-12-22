"""Unique practical movie sets on continuous, precomputed studio aprons."""
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.quay_scenery import QuayLayer
from jumpingjack.royal_hall_scenery import open_glass
from jumpingjack.royal_hall_stone import seamless


def floor_plane(source,body,top):
    """Prepare one shallow pavement and its quiet face, without a second lip."""
    height=930-top
    # SDL's filtered alpha can round solid source pixels down to 254. The
    # apron interior is a solid floor; transparency belongs to its rear fade.
    paving=seamless(source.convert(),(1440,height))
    image=pg.Surface((1440,1080-top),pg.SRCALPHA).convert_alpha()
    image.blit(paving,(0,0))
    face=body.copy();face.fill((92,89,85),special_flags=pg.BLEND_RGB_MULT)
    for x in range(0,1440,face.get_width()):
        for y in range(height,image.get_height(),face.get_height()):image.blit(face,(x,y))
    fade=pg.Surface(image.get_size(),pg.SRCALPHA);fade.fill((255,255,255,255))
    for y in range(22):pg.draw.line(fade,(255,255,255,round(255*y/22)),(0,y),(1439,y))
    image.blit(fade,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    return image


class StudioScenery:
    def __init__(self,assets,backlot,materials,fit):
        self.images=[];self.landmarks={18:[],19:[]};self.foundations={};self.layers={}
        sources={}
        for name in ('western-pair-v1','mediterranean-gate-v1','reverse-workshop-v1',
                     'starship-set-v1','miniature-city-v1'):
            source=load_image(assets/f'hollywood-studios/{name}.png').convert_alpha()
            if source.get_at((0,0)).a>8:raise ValueError(f'{name}: transparent scenery required')
            bounds=source.get_bounding_rect(min_alpha=32)
            sources[name]=source.subsurface(bounds).copy()

        workshop=sources['reverse-workshop-v1'];width=workshop.get_width()
        rack=workshop.subsurface((round(width*.333),0,round(width*.222),workshop.get_height()))
        rack=rack.subsurface(rack.get_bounding_rect(min_alpha=32)).copy()

        shell=load_image(assets/'hollywood-studios/soundstage-wall-v1.png').convert_alpha()
        w,h=shell.get_size()
        self.door_region=pg.Rect(round(w*.68),round(h*.23),round(w*.22),round(h*.64))
        shell=open_glass(shell,(self.door_region,))
        shell=pg.transform.smoothscale(shell,(3240,1080))
        wood=shell.subsurface((0,930,3240,78)).copy()
        self.aprons={18:floor_plane(materials[1][1],materials[1][1],855),
                     19:floor_plane(wood,materials[2][1],875)}
        self.images.extend(self.aprons.values())
        stage_floor=floor_plane(wood,materials[2][1],855)
        panel=pg.Surface((3240,1080),pg.SRCALPHA).convert_alpha()
        panel.blit(shell,(0,-50))
        # Structural feet finish behind the near apron. Both room ends share
        # one floor, rather than a solid sky rectangle under the set pieces.
        for x in range(0,3240,1440):panel.blit(stage_floor,(x,855))
        self.wall=panel;self.images.append(panel)
        middle=QuayLayer(tuple((panel,x,0) for x in (0,3000,6000)),.24)
        self.layers[19]=[middle]

        layouts={
            18:(('saloon',150,1100,760,backlot[0]),
                ('western-pair',1650,2350,800,sources['western-pair-v1']),
                ('projector',3950,240,600,backlot[4]),
                ('flowered-facade',4600,1100,760,backlot[1]),
                ('mediterranean-gate',6150,1350,740,sources['mediterranean-gate-v1']),
                ('reverse-workshop',7900,3400,850,sources['reverse-workshop-v1'])),
            19:(('palace',200,1250,760,backlot[5]),
                ('starship',2500,1680,620,sources['starship-set-v1']),
                ('projector',4900,240,600,backlot[4]),
                ('miniature-city',6200,1800,680,sources['miniature-city-v1']),
                ('service-rack',9700,850,420,rack))}
        self.backlot_images={}
        for level,layout in layouts.items():
            top=855 if level==18 else 875
            paving=self.aprons[level];tiles=(paving,pg.transform.flip(paving,True,False))
            foundation=tuple((tiles[(x//1440)%2],x,top) for x in range(0,12960,1440))
            self.foundations[level]=foundation;self.images.extend(tiles)
            objects=list(foundation)
            for name,x,width,height,source in layout:
                image=fit(source,(width,height))
                if level==18 or name=='palace':self.backlot_images[name]=image
                baseline=image.get_bounding_rect(min_alpha=96).bottom
                y=900-baseline
                shadow=pg.Surface((image.get_width(),14),pg.SRCALPHA).convert_alpha()
                pg.draw.ellipse(shadow,(23,22,22,26),(0,0,image.get_width(),12))
                objects.extend(((shadow,x,894),(image,x,y)))
                self.images.extend((shadow,image))
                self.landmarks[level].append((name,x,y,image.get_width(),image.get_height(),.48))
            self.layers.setdefault(level,[]).append(QuayLayer(objects,.48))
        self.openings=tuple(r for r in self._openings(panel) if r.w*r.h>150)

    @staticmethod
    def _openings(image):
        mask=pg.mask.from_surface(image,254);mask.invert()
        return mask.get_bounding_rects()
