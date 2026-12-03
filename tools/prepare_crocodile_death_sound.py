"""Fit the user's crocodile-death scream, ending before the death animation."""
import argparse
from pathlib import Path
from prepare_pylon_sound import ROOT,prepare
from jumpingjack.hero_death import DURATION


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='?',type=Path,default=ROOT/'reference/audio/criscroco.mp3')
    prepare(parser.parse_args().source,DURATION-.25,'hero-crocodile-death',fade_in=.008,fade_out=.14)
