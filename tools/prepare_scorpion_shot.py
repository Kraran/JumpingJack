"""Fit the user's shot to the scorpion recoil, preserving its sharp attack."""
import argparse
from pathlib import Path
from prepare_pylon_sound import ROOT,prepare
from jumpingjack.scorpion import RECOIL


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='?',type=Path,default=ROOT/'reference/audio/tirscorpion.mp3')
    prepare(parser.parse_args().source,RECOIL,'scorpion-shot',fade_in=.002,fade_out=.025)
