"""Fit the user's armour collapse to the Bavarian knight death animation."""
import argparse
from pathlib import Path
from prepare_pylon_sound import prepare
from jumpingjack.hoplite import DEATH_TIME


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',type=Path)
    prepare(parser.parse_args().source,duration=DEATH_TIME,stem='knight-destruction',
            fade_in=.005,fade_out=.045)
