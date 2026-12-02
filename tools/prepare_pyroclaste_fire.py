"""Broader turbulent flame atlas and physically aligned fixed arena, offline."""
import math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'assets/pyroclaste'

def prepare():
    source=Image.open(ASSETS/'flame-source-v1.png').convert('RGBA');alpha=source.getchannel('A')
    bounds=alpha.point(lambda x:255 if x>=32 else 0).getbbox();flame=source.crop(bounds).resize((1536,220),Image.Resampling.LANCZOS)
    source=np.asarray(flame);atlas=Image.new('RGBA',(1536,256*16))
    for frame in range(16):
        a=np.zeros((256,1536,4),'uint8')
        for x in range(1536):
            offset=round(18+10*math.sin(x/70-frame*math.tau/16)*x/1536)
            a[offset:offset+220,x]=source[:,x]
        atlas.alpha_composite(Image.fromarray(a),(0,frame*256))
    atlas.save(ASSETS/'flames-v3.png')
    # Match the physical wall x=16 (24 native), instead of painting a 90-unit wall.
    plate=Image.open(ASSETS/'arena.png').convert('RGB');arena=Image.new('RGB',(1920,1080))
    arena.paste(plate.crop((0,0,126,1080)).resize((24,1080)),(0,0))
    arena.paste(plate.crop((126,0,1920,1080)).resize((1896,1080)),(24,0));arena.save(ASSETS/'arena-v3.png')
    print('Prepared flame atlas 1536x4096 and fixed-wall arena.')

if __name__=='__main__':prepare()
