"""Measure the visible flat slab, excluding rounded corners and lower rocks."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'assets/pyroclaste'

def prepare():
    alpha=np.asarray(Image.open(ASSETS/'dais.png').convert('RGBA'))[:,:,3]
    # Ignore the two antialiased boundary rows, and require an opaque top
    # in the following three native rows, so no
    # rounded corner or isolated antialiased pixel becomes a foothold.
    columns=np.flatnonzero(np.all(alpha[2:5]>=200,axis=0));left=int(columns[0]);right=int(columns[-1])+1
    data=dict(native_support=[left,right],scale=1.5,draw_origin=[680,550],hero_half_width=15,
              description='Flat opaque top; standard body-overlap compensated to keep feet centre over visible stone')
    (ASSETS/'dais-geometry-v1.json').write_text(json.dumps(data,indent=2),encoding='utf-8');print(json.dumps(data))

if __name__=='__main__':prepare()
