"""Prepare approved Hades paintings and precise opaque walking caps offline."""
import json,sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jumpingjack.hades_levels import LEVELS
from prepare_cave_cornices import fit

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'assets/hades'


def runs(mask):return np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)


def prepare():
    ground=Image.open(OUT/'ground-source-v1.png').convert('RGB')
    ledges=Image.open(OUT/'ledges-source-v1.png').convert('RGBA')
    metadata={};files=[]
    for stage,name in enumerate(('styx','forges','necropole','tower'),1):
        bg=Image.open(OUT/f'{name}-background-v1.png').convert('RGB')
        if stage==4:bg=bg.resize((1920,1080+round((LEVELS[4].HEIGHT-720)*.30)),Image.Resampling.LANCZOS)
        else:bg=bg.resize((3600,1200),Image.Resampling.LANCZOS).crop((0,120,3600,1200))
        bg.save(OUT/f'background-{stage}.png');files.append(f'background-{stage}.png')
        strip=ground.crop((0,round((stage-1)*ground.height/4),ground.width,round(stage*ground.height/4)))
        strip.resize((1536,300),Image.Resampling.LANCZOS).save(OUT/f'ground-{stage}.png');files.append(f'ground-{stage}.png')
        row=ledges.crop((0,round((stage-1)*ledges.height/4),ledges.width,round(stage*ledges.height/4)))
        columns=[(int(a),int(b)) for a,b in runs(np.any(np.asarray(row)[...,3]>=200,axis=0)) if b-a>80]
        if len(columns)!=2:raise ValueError((stage,columns))
        metadata[str(stage)]={}
        for width in sorted({p[2] for p in LEVELS[stage].LEDGES}):
            a,b=columns[0 if width<=240 else 1]
            image,data=fit(row.crop((max(0,a-2),0,min(row.width,b+2),row.height)),width,180)
            file=f'ledge-{stage}-{width}.png';image.save(OUT/file);files.append(file)
            data.update(image=file);metadata[str(stage)][str(width)]=data
        if LEVELS[stage].LINTELS:
            a,b=columns[1];width=240;anchor=metadata[str(stage)][str(width)]['anchor_x']
            beam,_=fit(row.crop((a-2,0,min(row.width,b+2),row.height)),width,180)
            opaque=np.asarray(beam)[...,3]>128;yy,xx=np.nonzero(opaque)
            beam=beam.crop((int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1))
            height=round((620-LEVELS[stage].LINTELS[0][1])*1.5)
            beam=beam.resize((360+anchor*2,height),Image.Resampling.LANCZOS)
            array=np.array(beam);array[0,:,3]=0;array[0,anchor:anchor+360,3]=255
            file=f'beam-{stage}.png';Image.fromarray(array).save(OUT/file);files.append(file)
    (OUT/'ledges.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    manifest=ROOT/'assets/startup-images.json';images=json.loads(manifest.read_text(encoding='utf-8'))
    for file in files:
        if 'hades/'+file not in images:images.append('hades/'+file)
    manifest.write_text(json.dumps(images,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(prepared=len(files),files=files)))


if __name__=='__main__':prepare()
