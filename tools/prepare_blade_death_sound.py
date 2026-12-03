"""Use the first strike in the user's recording for a single fatal blade hit."""
import argparse
from pathlib import Path
from prepare_pylon_sound import ROOT,prepare
from jumpingjack.blade_death import POSE_TIME


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='?',type=Path,default=ROOT/'reference/audio/lames.mp3')
    prepare(parser.parse_args().source,POSE_TIME,'hero-blade-death',fade_in=.002,fade_out=.08,source_end=1.1)
