"""Bavarian breakable obstacle using the established vase simulation/state."""
from jumpingjack.image_loading import load_image
from functools import lru_cache
from jumpingjack.vase import Vase,BREAK_TIME,BREAK_FRAMES
from jumpingjack.gpu_render import SCALE
from jumpingjack.rendering import pixel

LEVELS=range(9,13)
SPARSE_LEVELS=range(8,21)
SECRET_PROPS=('amphora','reliquary','tank')
CELL=(256,192)
ANCHOR=(128,176)


class RoyalBarrel(Vase):
    kind='royal_barrel'


class BakedPropSprites:
    def __init__(self,assets,name):
        self.intact=load_image(str(assets/f'{name}-intact-v1.png')).convert_alpha()
        self.atlas=load_image(str(assets/f'{name}-break-v1.png')).convert_alpha()
        self.images=[self.intact,self.atlas]

    def draw(self,canvas,barrel,camera,alpha=1):
        x=pixel((barrel.center-camera)*SCALE);y=pixel(barrel.floor*SCALE)
        if not barrel.broken:
            canvas.native.blit(self.intact,(x-self.intact.get_width()//2,y-self.intact.get_height()))
        else:
            t=barrel.previous_age+(barrel.age-barrel.previous_age)*alpha
            index=min(BREAK_FRAMES-1,round(t/BREAK_TIME*(BREAK_FRAMES-1)))
            canvas.native.blit(self.atlas,(x-ANCHOR[0],y-ANCHOR[1]),
                (index%8*CELL[0],index//8*CELL[1],*CELL))


class RoyalBarrelSprites(BakedPropSprites):
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):super().__init__(assets,'bavaria-royal-barrel')


def create_obstacles(level_id,config=None):
    """One authoritative obstacle layout for gameplay and save validation."""
    if getattr(config,'PROP_KIND',None) in SECRET_PROPS:
        spawns=config.VASES
        return [Vase(i,spawns) for i in range(len(spawns))]
    if level_id in LEVELS:
        return [RoyalBarrel(i,config.VASES) for i in range(len(config.VASES))]
    if 13<=level_id<=16:
        from jumpingjack.city_press import CityPress
        return [CityPress(i,config.VASES) for i in range(len(config.VASES))]
    if 17<=level_id<=20:
        from jumpingjack.hollywood_bin import HollywoodBin
        return [HollywoodBin(i,config.VASES) for i in range(len(config.VASES))]
    if level_id==4:
        from jumpingjack import tower_level
        return [Vase(i,tower_level.VASES) for i in range(len(tower_level.VASES))]
    if level_id==3:
        from jumpingjack.vase import SPAWNS
        spawns=getattr(config,'VASES',SPAWNS)
        return [Vase(i,spawns) for i in range(len(spawns))]
    return []
