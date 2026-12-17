"""Short return trip behind the Swan Knight, with one finite treasure."""
import math
import pygame as pg
from jumpingjack.gallery_sunlight import GallerySunlight
from jumpingjack.gpu_render import SCALE
from jumpingjack.image_loading import load_image
from jumpingjack.rendering import pixel

LENGTH=2240
START=(116.,620.)
RETURN=(1208.,650.)
BEETLES=VULTURES=CROCODILES=SCORPIONS=GYROSPHERES=VASES=CHECKPOINTS=()
HOPLITES=((760.,575.,810.,365.,930.,620.,-1),
          (1290.,1110.,1360.,890.,1490.,620.,-1),
          (1810.,1650.,1880.,1430.,2120.,620.,-1))
GEMS=((254.,577.),(842.,577.),(1404.,577.))
MEDALLIONS=((1976.,568.),(2064.,534.),(2152.,568.))
MEDALLION=MEDALLIONS[0]
LABELS=dict(fr='LES CRYPTES DU CHÂTEAU',en='THE CASTLE CRYPTS',de='DIE SCHLOSSGRÜFTE',
            es='LAS CRIPTAS DEL CASTILLO',it='LE CRIPTE DEL CASTELLO',pt='AS CRIPTAS DO CASTELO',
            nl='DE KASTEELCRYPTEN',pl='ZAMKOWE KRYPTY',cs='HRADNÍ KRYPTY',ro='CRIPTELE CASTELULUI',
            hu='A KASTÉLY KRIPTÁI',tr='KALE MAHZENLERİ',sv='SLOTTETS KRYPTOR',da='SLOTTETS KRYPTER',
            nb='SLOTTETS KRYPTER',fi='LINNAN KRYPTAT',
            ru='СКЛЕПЫ ЗАМКА',bg='КРИПТИТЕ НА ЗАМЪКА',sr='КРИПТЕ ЗАМКА',
            **{'is':'GRAFHVELFINGAR KASTALANS'})


def build(kind):
    return [kind(0,620,LENGTH,120,True,kind='crypt_floor')],list(GEMS)


class CryptArt:
    def __init__(self,assets):
        source=load_image(assets/'bavaria-swan-crypt.png').convert()
        # Keep the worn lip at y=620 and all column feet on the same plane.
        self.plate=pg.transform.smoothscale(source,(round(LENGTH*SCALE),1120))
        # Keep the gold HUD legible as the high window slides behind it.
        for y in range(188):
            gain=round(255-164*(1-y/188)**1.5)
            self.plate.fill((gain,)*3,(0,y,self.plate.get_width(),1),special_flags=pg.BLEND_RGB_MULT)
        self.glow=pg.Surface((16*128,128)).convert()
        for i in range(16):
            for r in range(64,0,-1):
                intensity=(1-r/64)**3*(.35+.65*i/15)
                pg.draw.circle(self.glow,tuple(round(c*intensity) for c in (114,65,21)),(128*i+64,64),r)
        # The blue shafts start at the sill and fan out beside the chest.
        self.window=GallerySunlight(((self.plate,0,0),),(((3174,3302,218,448),),),
                                    lean=-330,tint=(158,229,255),sway_range=54,
                                    bake='sunlight-crypt')
        self.images=[self.plate,self.glow,*self.window.images]
        self.candles=[(round(x*self.plate.get_width()/2172),round(y*1120/724))
                      for x,y in ((368,374),(522,119),(846,363),(1115,119),
                                  (1382,363),(1691,119),(1815,374))]

    def background(self,native,cam,time):
        offset=pixel(cam*SCALE)
        native.blit(self.plate,(0,0),(offset,0,1920,1080))
        self.window.draw(native,offset,time)
        for x,y in self.candles:
            if -64<x-offset<1984:
                light=round(7.5+4*math.sin(5*time+x)+3*math.sin(13*time+y+x))
                native.blit_additive(self.glow,(x-offset-64,y-64),(128*light,0,128,128))
