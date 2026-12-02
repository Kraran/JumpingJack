"""Prepare the user's sword impact for a fatal skeleton hit."""
import argparse
from pathlib import Path
from prepare_pylon_sound import ROOT,prepare


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='?',type=Path,default=ROOT/'reference/audio/epee.mp3')
    prepare(parser.parse_args().source,1.,'hero-sword-death',fade_in=.002,fade_out=.06)
