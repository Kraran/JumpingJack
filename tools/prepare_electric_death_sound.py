"""Prepare the user's shock.mp3 for the four electrical hero-death animations."""
import argparse
from pathlib import Path
from prepare_pylon_sound import ROOT,prepare
from jumpingjack.hero_death import BEETLE_DURATION


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='?',type=Path,default=ROOT/'reference/audio/shock.mp3')
    prepare(parser.parse_args().source,BEETLE_DURATION,'hero-electric-death')
