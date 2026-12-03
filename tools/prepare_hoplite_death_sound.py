"""Fit the user's bone rattle to the skeleton's complete destruction animation."""
import argparse
from pathlib import Path
from prepare_pylon_sound import ROOT,prepare
from jumpingjack.hoplite import DEATH_TIME


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='?',type=Path,default=ROOT/'reference/audio/os.mp3')
    prepare(parser.parse_args().source,DEATH_TIME,'hoplite-destruction',fade_in=.003,fade_out=.055)
