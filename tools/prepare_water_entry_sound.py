"""Prepare the user's splash and preview its handoff to the crocodile scream."""
import argparse
from pathlib import Path
import numpy as np
from prepare_pylon_sound import ROOT,RATE,prepare,run
from jumpingjack.water_death import AMBUSH_TIME
from jumpingjack.hero_death import WATER_DURATION


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='?',type=Path,default=ROOT/'reference/audio/eau.mp3')
    prepare(parser.parse_args().source,AMBUSH_TIME,'water-entry',fade_in=.003,fade_out=.035)
    demo=np.zeros((round((WATER_DURATION+.4)*RATE),2),dtype='<f4')
    for stem,offset in (('water-entry',.2),('hero-crocodile-death',.2+AMBUSH_TIME)):
        raw=run(['-i',ROOT/f'assets/audio/{stem}-v1.ogg','-map','0:a:0','-ar',RATE,'-ac','2','-f','f32le','-'])
        audio=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
        start=round(offset*RATE);demo[start:start+len(audio)]+=audio
    run(['-y','-f','f32le','-ar',RATE,'-ac','2','-i','-','-c:a','libmp3lame','-b:a','256k',
         ROOT/'output/water-death-sequence-demo-v1.mp3'],demo.tobytes())
