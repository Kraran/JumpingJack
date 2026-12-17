"""Write assets/world-images.json: the PNG files each world lot reads, in order.

The background world loader decodes them ahead (jumpingjack/world_loader.py).
Run it again when a world's art changes; tests/test_world_images.py checks it.
"""
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from jumpingjack import world_assets


def world_reads(game,key,assets=ROOT/'assets'):
    """Asset-relative PNG names read while building the lot of key."""
    import pygame as pg
    root=Path(assets).resolve();names=[];load=pg.image.load
    def reading(source,*args,**kwargs):
        if isinstance(source,(str,os.PathLike)):
            path=Path(source).resolve()
            if path.is_relative_to(root):
                name=path.relative_to(root).as_posix()
                if name not in names:names.append(name)
        return load(source,*args,**kwargs)
    with patch.object(pg.image,'load',reading):
        for _name,_value in world_assets.steps(game,key,Path(assets)):pass
    return names


def compute_plans():
    from jumpingjack.main import Game
    game=Game(headless=True)
    plans={}
    try:
        for key in world_assets.ORDER:
            world_assets.clear_load_caches()  # a cached lot would read nothing
            plans[key]=world_reads(game,key)
        return plans
    finally:game.close()


def main():
    plans=compute_plans()
    (ROOT/'assets'/world_assets.IMAGE_PLAN).write_text(json.dumps(plans,indent=1)+'\n',encoding='utf-8')
    print({key:len(names) for key,names in plans.items()})


if __name__=='__main__':main()
