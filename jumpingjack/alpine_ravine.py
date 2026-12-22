"""Level 09: rooted woodland, recessed limestone clefts and the stream behind the viaduct."""
from random import Random

import pygame as pg
from jumpingjack.bavaria_levels import LEVELS
from jumpingjack.gpu_render import SCALE
from jumpingjack.image_loading import load_image
from jumpingjack.quay_granite import joined
from jumpingjack.rendering import pixel


def gradient(size,top,bottom,color):
    image=pg.Surface(size,pg.SRCALPHA)
    for y in range(size[1]):
        alpha=round(top+(bottom-top)*y/(size[1]-1))
        pg.draw.line(image,(*color,alpha),(0,y),(size[0]-1,y))
    return image


def root_bed(image,tiles,left,base):
    """Cap each root flare with a solid, sloping bank of soil and stones."""
    width,height=image.get_size()
    depth=64
    foot=image.subsurface((0,height-depth,width,depth))
    bounds=foot.get_bounding_rect(min_alpha=96)
    tile_width=tiles[0].get_width()
    depth+=base-height
    bed=pg.Surface((width,depth),pg.SRCALPHA)
    rng=Random(left)
    # Use the stony strip below the grass. Cut the ends into the hillside
    # instead of fading them into scenery moving at a different speed.
    rough=0
    for x in range(width):
        distance=max(bounds.left-x,x-bounds.right+1,0)
        rough=max(-3,min(3,rough+rng.choice((-1,0,0,1))))
        top=max(0,round(14+distance*.65)+rough)
        if top>=depth:continue
        tile,u=divmod(left+x,tile_width)
        # Keep a solid backing even under thin grass or isolated leaves.
        bed.blit(tiles[tile%2],(x,top),(u,65,1,depth-top))
        bed.blit(tiles[tile%2],(x,top),(u,33+top,1,depth-top))
    result=pg.Surface((width,base),pg.SRCALPHA).convert_alpha()
    result.blit(bed,(0,base-depth))
    result.blit(image,(0,0))
    return result


def rooted(image,soil):
    """Fill small spaces between the uneven skirt of a landmark and the bank."""
    width,height=image.get_size()
    ground=pg.Surface((width,height+24),pg.SRCALPHA)
    # Project the bottom silhouette into the soil with feathered ends. Avoid
    # extending isolated leaves or the rectangular sides of the source sheet.
    foot=image.subsurface((0,height-60,width,60))
    contour=pg.transform.smoothscale(foot,(width//8,15))
    mask=pg.Surface((contour.get_width(),21),pg.SRCALPHA)
    for x in range(mask.get_width()):
        y=14
        while y>0 and contour.get_at((x,y)).a<90:y-=1
        if y:
            strength=min(1.,y/8,x/6,(mask.get_width()-1-x)/6)
            pg.draw.line(mask,(255,255,255,round(244*strength)),(x,y-1),(x,20))
    strip=pg.Surface((width,84),pg.SRCALPHA)
    for x in range(0,width,soil.get_width()):
        for y in range(0,84,28):strip.blit(soil,(x,y),(0,62,soil.get_width(),28))
    strip.blit(pg.transform.smoothscale(mask,strip.get_size()),(0,0),special_flags=pg.BLEND_RGBA_MULT)
    strip.blit(gradient((width,32),255,0,(255,255,255)),(0,52),special_flags=pg.BLEND_RGBA_MULT)
    strip.fill((174,159,127,178),special_flags=pg.BLEND_RGBA_MULT)
    ground.blit(strip,(0,height-60))
    ground.blit(image,(0,0))
    return ground


LIP=16


def crevice(source,stone,width,index):
    """Expose the upper strata, roots and moss at their original proportions."""
    rng=Random(9020+index)
    height=150+LIP
    start=(30,435,205,600,390)[index]
    wall=source.subsurface((start,0,width,height)).convert_alpha()
    if index%2:wall=pg.transform.flip(wall,True,False)
    wall.blit(gradient(wall.get_size(),12,83,(8,16,19)),(0,0))
    # A shallow uneven crest, fading into the forest behind the jump.
    mask=pg.Surface(wall.get_size(),pg.SRCALPHA)
    mask.fill('white')
    crest=6
    for x in range(width):
        crest=max(2,min(10,crest+rng.choice((-1,0,0,1))))
        top=max(crest,LIP-min(x,width-1-x))
        for y in range(LIP):
            alpha=round(255*min(1,max(0,y-top+1)/5))
            mask.set_at((x,y),(255,255,255,alpha))
    # Cut a different section of limestone on each side. The shade falls
    # onto the recessed wall and stays below the playable lip.
    for side in range(2):
        face=stone.subsurface((rng.randrange(1000),0,80,150)).convert_alpha()
        if side:face=pg.transform.flip(face,True,False)
        face.blit(gradient(face.get_size(),72 if side else 107,157,(14,19,21)),(0,0))
        profile=[(0,0),(6,7)]
        while profile[-1][1]<150:
            y=profile[-1][1]+rng.randint(8,24)
            profile.append((rng.randint(8,19)+y//9,y))
        shape=pg.Surface(face.get_size(),pg.SRCALPHA)
        pg.draw.polygon(shape,'white',profile+[(0,180)])
        face.blit(shape,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        shadow=pg.transform.smoothscale(pg.transform.smoothscale(shape,(5,10)),shape.get_size())
        shadow.fill((6,11,15,175),special_flags=pg.BLEND_RGBA_MULT)
        if side:
            face=pg.transform.flip(face,True,False)
            shadow=pg.transform.flip(shadow,True,False)
        x=width-80 if side else 0
        wall.blit(shadow,(x+(-5 if side else 10),LIP))
        wall.blit(face,(x,LIP))
    wall.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    return wall


def railing(image,structure):
    """Low oak bollards and slack rope on the back edge of the deck."""
    wood=structure.subsurface((150,3,44,21)).copy()
    post=pg.transform.smoothscale(pg.transform.rotate(wood,90),(22,55))
    post.fill((154,161,166),special_flags=pg.BLEND_RGB_MULT)
    cap=structure.subsurface((149,1,30,7))
    # Centers of the eight piers in the original three carved modules.
    anchors=[96+round((x-245)*2373/2120) for x in (298,605,879,1153,1460,1734,2008,2315)]
    for a,b in zip(anchors,anchors[1:]):
        for dy,color,thickness in ((2,(30,22,17),6),(0,(111,70,37),5),(-1,(195,147,81),2)):
            points=[(a+round((b-a)*t/40),53+dy+round(22*t*(40-t)/400)) for t in range(41)]
            pg.draw.lines(image,color,False,points,thickness)
    for x in anchors:
        image.blit(post,(x-11,40))
        image.blit(cap,(x-15,37))
        for y in (46,82):
            pg.draw.rect(image,(45,39,35),(x-12,y,24,7))
            pg.draw.line(image,(159,127,81),(x-12,y),(x+11,y))
            pg.draw.circle(image,(198,146,69),(x,y+3),2)


def stream(source,structure):
    width=structure.get_width()
    # Far bank, foam line and dark water remain behind the real moving waves.
    tile=joined(pg.transform.smoothscale(source,(951,274)),855)
    image=pg.Surface((width,245),pg.SRCALPHA)
    for x in range(0,width,855):image.blit(tile,(x,0))
    # Fade into the root bed and the rock shoulders, never into the arch openings.
    mask=pg.Surface(image.get_size(),pg.SRCALPHA)
    mask.fill('white')
    mask.blit(gradient((width,48),0,255,(255,255,255)),(0,0),special_flags=pg.BLEND_RGBA_MULT)
    side=pg.transform.rotate(gradient((245,96),0,255,(255,255,255)),90)
    mask.blit(side,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    mask.blit(pg.transform.flip(side,True,False),(width-96,0),special_flags=pg.BLEND_RGBA_MULT)
    # The masonry casts a soft shadow on the bank, including the piers.
    shade=pg.mask.from_surface(structure,95).to_surface(setcolor=(4,18,24,205),unsetcolor=(4,18,24,35))
    shade=pg.transform.smoothscale(pg.transform.smoothscale(shade,(128,8)),structure.get_size())
    image.blit(shade,(0,95))
    image.blit(mask,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    railing(image,structure)
    return image


class AlpineRavine:
    def __init__(self,assets,stone,bridge,river):
        folder=assets/'bavaria-forest-09'
        rock=pg.transform.smoothscale(load_image(folder/'ravine-v1.png').convert(),(990,330))
        floors=LEVELS[9].FLOORS
        self.pieces=[]
        for i,((_,left,y),(right,_,_)) in enumerate(zip(floors,floors[1:])):
            gap=crevice(rock,stone,round((right-left)*SCALE),i)
            self.pieces.append((left,round(y*SCALE)-LIP,gap))
        self.pieces.append((floors[2][0],round(floors[2][2]*SCALE)-95,stream(river,bridge)))
        self.images=[image for _,_,image in self.pieces]

    def draw(self,native,camera):
        for left,y,image in self.pieces:
            x=pixel((left-camera)*SCALE)
            if -image.get_width()<x<1920:native.blit(image,(x,y))
