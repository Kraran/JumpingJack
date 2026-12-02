"""Fit the corrected continuous Hollywood hill to the fixed arena floor."""
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'assets/pyroclaste'

def prepare():
    source=Image.open(ASSETS/'arena-grounded-source-v1.png').convert('RGB')
    w,h=source.size;seam=round(h*975/1080)
    result=Image.new('RGB',(1920,1080))
    result.paste(source.crop((0,0,w,seam)).resize((1920,975),Image.Resampling.LANCZOS),(0,0))
    result.paste(source.crop((0,seam,w,h)).resize((1920,105),Image.Resampling.LANCZOS),(0,975))
    result.save(ASSETS/'arena-grounded-v1.png')
    print('Prepared grounded Hollywood hill, floor at 975 native pixels.')

if __name__=='__main__':prepare()
