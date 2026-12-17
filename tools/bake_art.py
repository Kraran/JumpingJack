"""Bake procedural scenery into assets/baked/ so the game loads it instead of computing it.

Run again after changing a baked module or one of its source images:
    python tools/bake_art.py
tests/test_baked_art.py fails while a saved bake differs from the computation.
"""
import os
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
os.environ['JJ_BAKED_ART']='0'
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')


def compute_all():
    """Compute every bake with the original code; return {name: (surfaces, data, inputs)}.

    A headless game built with JJ_BAKED_ART=0 computes each bake where the
    game itself uses it: the results screen reads every world's guards,
    props and bosses, so all five lots are built along the way."""
    from jumpingjack import baked_art
    from jumpingjack.main import Game
    baked_art.COMPUTED.clear()
    game=Game(headless=True)
    try:game.load_world('bavaria')
    finally:game.close()
    return dict(baked_art.COMPUTED)


def main():
    import pygame as pg
    from jumpingjack import baked_art
    bakes=compute_all()
    for name,(surfaces,data,inputs) in sorted(bakes.items()):
        baked_art.save(name,surfaces,data,inputs)
        size=sum((baked_art.BAKED_DIR/baked_art.file_name(name,i)).stat().st_size for i in range(len(surfaces)))
        print(f'{name}: {len(surfaces)} image(s), {size/2**20:.1f} Mo')
    pg.quit()


if __name__=='__main__':main()
