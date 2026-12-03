"""Prepare Brulure.m4a for the shared brazier/Sobek fire death sequence."""
import argparse
from pathlib import Path
from prepare_pylon_sound import ROOT,prepare
from jumpingjack.hero_death import FIRE_DURATION


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='?',type=Path,default=ROOT/'reference/audio/Brulure.m4a')
    prepare(parser.parse_args().source,FIRE_DURATION,'hero-fire-death',fade_in=.006,fade_out=.12,
            tone_filters=('highpass=f=80','lowpass=f=9000',
                          'equalizer=f=250:t=o:w=1:g=-2','equalizer=f=2500:t=o:w=1:g=1.5'))
