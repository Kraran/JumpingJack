"""Ordinary galvanized bins for Hollywood, using existing breakable physics."""
from jumpingjack.image_loading import load_image
from functools import lru_cache
from jumpingjack.vase import Vase
from jumpingjack.royal_barrel import RoyalBarrelSprites

LEVELS=range(17,21)


class HollywoodBin(Vase):
    kind='hollywood_bin'


class HollywoodBinSprites(RoyalBarrelSprites):
    @classmethod
    @lru_cache(maxsize=1)
    def load(cls,assets):return cls(assets)

    def __init__(self,assets):
        self.intact=load_image(str(assets/'hollywood-metal-bin-intact-v1.png')).convert_alpha()
        self.atlas=load_image(str(assets/'hollywood-metal-bin-break-v1.png')).convert_alpha()
        self.images=[self.intact,self.atlas]
