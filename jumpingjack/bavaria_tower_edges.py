"""World-anchored limestone pilasters for the two sides of the castle tower."""
from jumpingjack.image_loading import load_image
import pygame as pg
from jumpingjack.tower_edges import TowerEdges


class BavariaTowerEdges(TowerEdges):
    def __init__(self,assets):
        source=load_image(str(assets/'bavaria-tower-piers-v1.png')).convert_alpha()
        faces=[]
        for i in range(3):
            left=round(i*source.get_width()/3);right=round((i+1)*source.get_width()/3)
            cell=source.subsurface((left,0,right-left,source.get_height()))
            parts=pg.mask.from_surface(cell,180).get_bounding_rects()
            bounds=max(parts,key=lambda r:r.w*r.h)
            face=cell.subsurface(bounds).copy()
            # Back any antialiased outside pixel with matching stone, never black.
            solid=pg.Surface(face.get_size()).convert();solid.fill((142,132,116));solid.blit(face,(0,0))
            faces.append(pg.transform.smoothscale(solid,(self.FACE,960)))
        super().__init__(assets,faces=faces)

    def draw(self,canvas,platform,camera):
        from jumpingjack.bavaria_tower import SUMMIT
        super().draw(canvas,platform,camera,top=SUMMIT[1]+32)
