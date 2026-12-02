"""Prepare immutable Sobek sprites, effects and stereo sounds before gameplay."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import math
import wave
import random
from array import array
from pathlib import Path
import pygame as pg

ROOT=Path(__file__).resolve().parents[1]
CELL=(720,680)


def prepare():
    pg.init();pg.display.set_mode((1,1))
    assets=ROOT/'assets'
    source=pg.image.load(str(assets/'sobek-poses-source-v1.png')).convert_alpha()
    atlas=pg.Surface((CELL[0]*6,CELL[1]*6),pg.SRCALPHA)
    mirrored=pg.Surface(atlas.get_size(),pg.SRCALPHA)
    # Shared source-space pivots, measured from the approved sheet. Kneeling and
    # guard poses retain their natural height rather than being stretched upright.
    anchors=(235,245,233,250,240,255)
    for pose in range(6):
        cell=source.subsurface((pose%3*512,pose//3*512,512,512)).copy()
        # Ignore near-transparent generation noise, including neighboring cells.
        visible=pg.mask.from_surface(cell,11).to_surface(
            setcolor=(255,255,255,255),unsetcolor=(255,255,255,0))
        cell.blit(visible,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        components=pg.mask.from_surface(cell,32).connected_components(250)
        keep=pg.Surface(cell.get_size(),pg.SRCALPHA)
        for component in components:
            box=component.get_bounding_rects()[0]
            keep.blit(cell,box,box)
        cell=pg.transform.smoothscale(keep,(691,691))
        for frame in range(6):
            image=pg.Surface(CELL,pg.SRCALPHA)
            bob=round(math.sin(frame/6*math.tau)*1.5) if pose!=5 else 0
            baseline=472 if pose<3 else 453
            image.blit(cell,(280-round(anchors[pose]*1.35),660-round(baseline*1.35)+bob))
            atlas.blit(image,(frame*CELL[0],pose*CELL[1]))
            mirrored.blit(pg.transform.flip(image,True,False),(frame*CELL[0],pose*CELL[1]))
    pg.image.save(atlas,assets/'sobek-atlas-left-v1.png')
    pg.image.save(mirrored,assets/'sobek-atlas-right-v1.png')
    background=pg.image.load(str(assets/'sobek-arena-source-v1.png')).convert()
    # Source floor edge is at y=829/941, not the requested percentage: align the
    # visible walking surface exactly with the collision plane at design y=650.
    wall=pg.transform.smoothscale(background.subsurface((0,0,background.get_width(),829)),(1920,975))
    floor=pg.transform.smoothscale(background.subsurface((0,829,background.get_width(),background.get_height()-829)),(1920,105))
    plate=pg.Surface((1920,1080));plate.blit(wall,(0,0));plate.blit(floor,(0,975))
    pg.image.save(plate,assets/'sobek-arena-v1.png')
    effects=pg.Surface((256,256),pg.SRCALPHA)
    for radius in range(17,0,-1):pg.draw.circle(effects,(54+radius*8,150+radius*5,150,255),(24,24),radius)
    pg.draw.circle(effects,(255,239,166,255),(24,24),6)
    pg.draw.circle(effects,(242,202,99,220),(100,32),20,2)
    pg.draw.line(effects,(255,218,122),(75,32),(125,32),2)
    pg.draw.line(effects,(255,218,122),(100,7),(100,57),2)
    for i in range(8):
        t=i/7
        pg.draw.ellipse(effects,(237,190,69,round(90+150*t)),(4,70+i*22,150,18),2)
    pg.image.save(effects,assets/'sobek-effects-v1.png')
    doors=pg.image.load(str(assets/'sobek-door-source-v1.png')).convert_alpha()
    cells=[]
    for i in range(2):
        cell=doors.subsurface((i*768,0,768,1024))
        cells.append(pg.transform.smoothscale(cell.subsurface(cell.get_bounding_rect(min_alpha=32)),(300,450)))
    portal=pg.Surface((3600,450),pg.SRCALPHA)
    opening=pg.Surface((300,450),pg.SRCALPHA)
    pg.draw.ellipse(opening,(255,255,255,255),(74,120,152,120))
    pg.draw.rect(opening,(255,255,255,255),(74,180,152,218))
    leaves=cells[0].copy();leaves.blit(opening,(0,0),special_flags=pg.BLEND_RGBA_MULT)
    for i in range(12):
        frame=cells[1].copy();moving=pg.Surface((300,450),pg.SRCALPHA)
        shift=round(i/11*80)
        moving.blit(leaves,(-shift,0),(0,0,150,450))
        moving.blit(leaves,(150+shift,0),(150,0,150,450))
        moving.blit(opening,(0,0),special_flags=pg.BLEND_RGBA_MULT)
        frame.blit(moving,(0,0));portal.blit(frame,(i*300,0))
    pg.image.save(portal,assets/'sobek-door-atlas-v1.png')
    rng=random.Random(4404);rate=44100
    sounds={'guard':(.35,170),'parry':(.38,510),'aim':(.85,72),'shot':(.35,125),
            'summon':(1.2,95),'hit':(.22,210),'phase':(1.2,64),'defeat':(2.8,58)}
    for name,(duration,freq) in sounds.items():
        samples=array('h')
        for i in range(round(rate*duration)):
            t=i/rate;phase=t/duration
            env=math.sin(math.pi*min(1.,t/.02)/2)*max(0.,1-phase)**1.4
            if name in ('aim','summon'):env*=.3+.7*phase
            value=(math.sin(math.tau*freq*(t+.12*t*t))*.45+
                   math.sin(math.tau*freq*2.76*t)*.2+
                   rng.uniform(-1,1)*(.35 if name in ('shot','defeat','phase') else .09))*env
            sample=round(7000*value);samples.extend((sample,sample))
        with wave.open(str(assets/'audio'/f'sobek-{name}-v1.wav'),'wb') as audio:
            audio.setparams((2,2,rate,0,'NONE','not compressed'));audio.writeframes(samples.tobytes())
    pg.quit()
    print('Prepared 36 frames per direction, 12 door frames, aligned arena, effects and 8 stereo sounds.')


if __name__=='__main__':prepare()
