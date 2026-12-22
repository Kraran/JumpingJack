"""Jenny's native defeat poses. The timelines and effects are shared with Jack."""
from functools import lru_cache

import pygame as pg

from jumpingjack.beetle_death import golden_pose
from jumpingjack.fire_death import pose_flames,flame_patterns,violet_flames
from jumpingjack.hero_death import FRAMES
from jumpingjack.image_loading import load_image
from jumpingjack.laser_death import CELL,PIVOT


class DeathClip:
    """Pack only visible pixels for both directions, including each frame's pivot."""
    def __init__(self,frames,pivot):
        pieces=[]
        self.areas=[]
        x=y=row_height=width=0
        for frame in frames:
            bounds=frame.get_bounding_rect()
            if not bounds.w:raise ValueError('Pose de Jenny vide')
            for mirror in (False,True):
                if x+bounds.w>2048:
                    x=0;y+=row_height;row_height=0
                area=pg.Rect(x,y,*bounds.size)
                image=frame.subsurface(bounds)
                if mirror:image=pg.transform.flip(image,True,False)
                pieces.append((image,area))
                ox=bounds.right-1-pivot[0] if mirror else pivot[0]-bounds.x
                self.areas.append((area,ox,pivot[1]-bounds.y))
                x+=bounds.w;width=max(width,x);row_height=max(row_height,bounds.h)
        self.atlas=pg.Surface((width,y+row_height),pg.SRCALPHA).convert_alpha()
        for image,area in pieces:self.atlas.blit(image,area)

    def draw(self,canvas,index,face,px,py,opacity=255,bottom=None,atlas=None):
        if atlas is None:atlas=self.atlas
        area,ox,oy=self.areas[index*2+(face<0)]
        if bottom is not None:
            height=min(area.h,bottom-py+oy)
            if height<=0:return
            area=pg.Rect(area.x,area.y,area.w,height)
        if opacity>=255:canvas.native.blit(atlas,(px-ox,py-oy),area)
        else:canvas.native.blit_faded(atlas,(px-ox,py-oy),area,opacity)


def interpolate(poses):
    for i in range(FRAMES):
        lo,weight=divmod(i*15,FRAMES-1)
        if not weight:
            yield poses[lo]
            continue
        blend=round(255*weight/(FRAMES-1))
        frame=poses[lo].copy();other=poses[lo+1].copy()
        frame.fill((255-blend,)*4,special_flags=pg.BLEND_RGBA_MULT)
        other.fill((blend,)*4,special_flags=pg.BLEND_RGBA_MULT)
        frame.blit(other,(0,0),special_flags=pg.BLEND_RGBA_ADD)
        yield frame


class JennyDeaths:
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        self.clips={}
        for name in ('beetle','blade','crocodile','fire','laser','pit','sword','water'):
            sheet=load_image(str(assets/f'jenny-{name}-death-v1.png')).convert_alpha()
            w,h=sheet.get_width()//4,sheet.get_height()//4
            poses=[sheet.subsurface((i%4*w,i//4*h,w,h)) for i in range(16)]
            pivot=({'water':128,'crocodile':208}.get(name,72),150)
            self.clips[name]=DeathClip(interpolate(poses),pivot)
            if name=='beetle':
                self.clips['lightning']=DeathClip(interpolate([golden_pose(p) for p in poses]),pivot)
            if name=='fire':
                self.flames=DeathClip(self.flame_frames(poses,pivot),PIVOT)
                self.violet=violet_flames(self.flames.atlas)
        self.images=[clip.atlas for clip in self.clips.values()]+[self.flames.atlas,self.violet]

    def clip(self,death):
        if death.electrical and death.kind!='lightning':return self.clips['beetle']
        return self.clips[{'water_fall':'water','secret_pit':'pit'}.get(death.kind,death.kind)]

    @staticmethod
    def flame_frames(poses,pivot):
        patterns=flame_patterns()
        for pose in poses:
            cell=pg.Surface(CELL,pg.SRCALPHA)
            cell.blit(pose,(PIVOT[0]-pivot[0],PIVOT[1]-pivot[1]))
            yield from pose_flames(cell,patterns)
