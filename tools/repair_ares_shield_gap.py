"""Repair the exposed armour strip offline; keep shield, head and motions intact."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import json,hashlib,shutil,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pygame as pg
from PIL import Image
from prepare_ares import rows
from export_ares_approved_reference import reference_geometry

ROOT=Path(__file__).resolve().parents[1]
ROI=(174,264,54,20)

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def baseline_records(atlas,meta):
    result={};rx,ry,rw,rh=ROI
    for key,frame in meta['frames'].items():
        x,y,w,h=frame['area'];cell=atlas.crop((x,y,x+w,y+h))
        cell.paste((0,0,0,0),(rx,ry,rx+rw,ry+rh))
        result[key]=dict(pixels_without_gap=hashlib.sha256(cell.tobytes()).hexdigest(),
                         geometry_without_gap=reference_geometry(frame,True))
    return result

def main():
    assets=ROOT/'assets/ares-animation';report_path=assets/'shield-gap-fix.json'
    names=('guard-atlas.png','guard-geometry.json')
    if report_path.exists():
        previous=json.loads(report_path.read_text(encoding='utf-8'))
        if all(sha(assets/name)==previous['after'][name] for name in names):
            if 'baseline' not in previous:
                backup=Path(previous['backup'])
                previous['baseline']=baseline_records(Image.open(backup/'guard-atlas.png').convert('RGBA'),json.loads((backup/'guard-geometry.json').read_text(encoding='utf-8')))
                report_path.write_text(json.dumps(previous,indent=2),encoding='utf-8')
            print('Shield gap repair is already applied.');return
    imported=json.loads((assets/'import-report.json').read_text(encoding='utf-8'))
    before={name:sha(assets/name) for name in names}
    assert all(before[name]==imported['files'][name]['sha256'] for name in names),'Unexpected source atlas; preserve it for review.'
    backup=ROOT/'output/ares/shield-gap-before-20261201';backup.mkdir(parents=True,exist_ok=True)
    for name in (*names,'approved-reference.json'):
        if not (backup/name).exists():shutil.copy2(assets/name,backup/name)
    atlas=Image.open(assets/'guard-atlas.png').convert('RGBA')
    meta=json.loads((assets/'guard-geometry.json').read_text(encoding='utf-8'))
    baseline=baseline_records(atlas,meta)
    sword_meta=json.loads((assets/'sword-geometry.json').read_text(encoding='utf-8'))
    source_atlas=Image.open(assets/'sword-atlas.png').convert('RGBA')
    f=sword_meta['frames']['action-4'];x,y,w,h=f['area'];source=Image.new('RGBA',(520,500))
    source.alpha_composite(source_atlas.crop((x,y,x+w,y+h)),(260-f['anchor'],0))
    # Sample the original leather just below the rim; the unshifted drawing
    # still contains its own metal rim at the height of the missing strip.
    donor=np.zeros((500,520,4),dtype=np.uint8)
    donor[:-12]=np.asarray(source)[12:]
    donor[...,3]=np.where(donor[...,3]>=240,255,donor[...,3])
    rx,ry,rw,rh=ROI;changed={}
    pg.init();pg.display.set_mode((1,1))
    for key,frame in meta['frames'].items():
        if int(key.rsplit('-',1)[1])<30:continue
        x,y,w,h=frame['area'];cell=atlas.crop((x,y,x+w,y+h));pixels=np.asarray(cell).copy();alpha=pixels[...,3]
        repair=np.zeros((500,520),dtype=bool)
        for yy in range(ry,ry+rh):
            above=np.max(alpha[max(0,yy-9):yy],axis=0)>=160
            below=np.max(alpha[yy+1:yy+10],axis=0)>=160
            repair[yy,rx:rx+rw]=((alpha[yy,rx:rx+rw]<245)&(donor[yy,rx:rx+rw,3]>=250)&above[rx:rx+rw]&below[rx:rx+rw])
        if not np.any(repair):continue
        # Donor leather is behind the retained shield rim and opaque armour.
        layer=np.zeros_like(pixels);layer[repair]=donor[repair]
        blended=np.asarray(Image.alpha_composite(Image.fromarray(layer),cell))
        pixels[repair]=blended[repair]
        result=Image.fromarray(pixels)
        actual=repair
        if not np.any(actual):continue
        atlas.paste(result,(x,y))
        body=pg.image.frombytes(result.tobytes(),(520,500),'RGBA')
        frame['body_rows'],frame['body_bounds']=rows(pg.mask.from_surface(body,96),True)
        changed[key]=int(np.count_nonzero(actual))
    assert changed,'No transparent strip was repaired'
    atlas.save(assets/'guard-atlas.png')
    (assets/'guard-geometry.json').write_text(json.dumps(meta,separators=(',',':')),encoding='utf-8')
    report=dict(roi=ROI,donor='sword-atlas.png/action-4',before=before,after={name:sha(assets/name) for name in names},
                changed_frames=changed,pixels=sum(changed.values()),backup=str(backup),baseline=baseline)
    report_path.write_text(json.dumps(report,indent=2),encoding='utf-8');pg.quit()
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
