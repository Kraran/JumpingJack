"""Bake painted full-body guard actions, articulated changes and shield masks."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
from pathlib import Path
import json
import pygame as pg

ROOT=Path(__file__).resolve().parents[1]
CELL=(520,500)
SCALE=.95
FOOT=480


def prepare():
    pg.init();pg.display.set_mode((1,1))
    assets=ROOT/'assets'
    actions=pg.image.load(str(assets/'sobek-shield-actions-source-v3.png')).convert_alpha()
    motion=pg.image.load(str(assets/'sobek-shield-motion-source-v3.png')).convert_alpha()
    atlas=pg.Surface((CELL[0]*7,CELL[1]*2),pg.SRCALPHA).convert_alpha()
    frames={}
    # Polygons follow only the actual shield, excluding the adjacent arm/body.
    low=[(145,277),(193,291),(218,325),(225,360),(217,411),(198,440),(169,455),(130,450),(106,431),(95,399),(94,360),(100,323),(118,292)]
    high=[(143,129),(184,138),(213,166),(226,202),(227,233),(215,271),(187,294),(144,303),(107,288),(92,261),(90,212),(97,171),(117,140)]
    for index in range(14):
        if index<6:
            key=f'action-{index}'
            width,height=actions.get_size()
            a,b=round(index%3*width/3),round((index%3+1)*width/3)
            c,d=round(index//3*height/2),round((index//3+1)*height/2)
            source=pg.transform.smoothscale(actions.subsurface((a,c,b-a,d-c)),(512,512))
            baseline=(492,492,492,494,494,495)[index]
            anchor=(290,280,270,290,280,270)[index]
            polygon=low if index<3 else high
        else:
            frame=index-6;key=f'move-{frame}'
            width,height=motion.get_size()
            a,b=round(frame%4*width/4),round((frame%4+1)*width/4)
            c,d=round(frame//4*height/2),round((frame//4+1)*height/2)
            source=pg.transform.smoothscale(motion.subsurface((a,c,b-a,d-c)),(512,512))
            baseline=497;anchor=279
            center=(380,360,333,307,300,267,241,226)[frame]
            polygon=[(x,center+(y-366)) for x,y in low]
        opacity=pg.mask.from_surface(source,12).to_surface(setcolor=(255,255,255,255),unsetcolor=(255,255,255,0))
        source.blit(opacity,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        gate=pg.Surface((512,512),pg.SRCALPHA)
        # Include the painted metal rim, then let alpha trim the label to the
        # actual silhouette. This prevents a false body hit on the outer rim.
        cx=sum(x for x,y in polygon)/len(polygon)
        polygon=[(x-min(10.,max(0.,cx-x)*.2),y) for x,y in polygon]
        pg.draw.polygon(gate,(255,255,255,255),[(round(x),round(y)) for x,y in polygon])
        shield=source.copy();shield.blit(gate,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        image=pg.Surface(CELL,pg.SRCALPHA);shield_image=pg.Surface(CELL,pg.SRCALPHA)
        dest=(10,FOOT-round(baseline*SCALE))
        image.blit(pg.transform.smoothscale(source,(486,486)),dest)
        shield_image.blit(pg.transform.smoothscale(shield,(486,486)),dest)
        # Use the same alpha threshold as visible metal. Row spans are immutable
        # geometry shared by damage and the visible solar impact endpoint.
        mask=pg.mask.from_surface(shield_image,48)
        rows=[]
        for y in range(CELL[1]):
            occupied=[x for x in range(CELL[0]) if mask.get_at((x,y))]
            rows.append([occupied[0],occupied[-1]+1] if occupied else None)
        bounds=shield_image.get_bounding_rect(min_alpha=48)
        opaque=pg.mask.from_surface(image,96)
        silhouette=pg.Mask(CELL)
        for component in opaque.connected_components(16):silhouette.draw(component,(0,0))
        body_rows=[]
        for y in range(CELL[1]):
            spans=[];start=None
            for x in range(CELL[0]+1):
                opaque=x<CELL[0] and silhouette.get_at((x,y))
                if opaque and start is None:start=x
                elif not opaque and start is not None:spans.extend((start,x));start=None
            body_rows.append(spans or None)
        boxes=silhouette.get_bounding_rects()
        body_bounds=boxes[0].unionall(boxes[1:])
        frames[key]=dict(area=[index%7*CELL[0],index//7*CELL[1],*CELL],rows=rows,bounds=list(bounds),
                         body_rows=body_rows,body_bounds=list(body_bounds),anchor=round(anchor*SCALE)+10)
        atlas.blit(image,(index%7*CELL[0],index//7*CELL[1]))
    pg.image.save(atlas,assets/'sobek-shield-animated-v3.png')
    (assets/'sobek-shield-geometry-v3.json').write_text(json.dumps(dict(cell=CELL,foot=FOOT,frames=frames),separators=(',',':')),encoding='utf-8')
    pg.quit();print('Prepared six painted shield actions, eight movement frames and matching opaque shield geometry.')


if __name__=='__main__':prepare()
