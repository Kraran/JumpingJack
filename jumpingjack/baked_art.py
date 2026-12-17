"""Procedural art baked once by tools/bake_art.py and read back as plain PNGs.

Some scenery is computed pixel by pixel in Python (lamp glows, water frames,
terrain fades). The result never changes between launches, so the game loads
the saved images instead of recomputing them. A missing or outdated bake falls
back to the original computation: the picture is the same either way, only
slower. tests/test_baked_art.py recomputes every bake and compares the pixels.
"""
import json
import os
import pygame as pg
from jumpingjack.image_loading import load_image
from jumpingjack.portable_data import ASSETS_DIR

BAKED_DIR=ASSETS_DIR/'baked'
MANIFEST='manifest.json'
# JJ_BAKED_ART=0 forces the original computation (tools/bake_art.py, tests).
ENV='JJ_BAKED_ART'


def enabled():return os.environ.get(ENV)!='0'


def manifest(directory=BAKED_DIR):
    try:data=json.loads((directory/MANIFEST).read_text(encoding='utf-8'))
    except (OSError,ValueError):return {}
    return data if isinstance(data,dict) else {}


def file_name(name,index):return f'{name}-{index}.png'


# Bakes computed while JJ_BAKED_ART=0, for tools/bake_art.py and the tests.
COMPUTED={}


def load(name,inputs=None,directory=BAKED_DIR):
    """Return (surfaces, data) saved for name, or None when it must be computed.

    inputs: small JSON values the bake depends on (sizes of the fitted
    sources). A bake made from different inputs is ignored."""
    if not enabled():return None
    entry=manifest(directory).get(name)
    if not isinstance(entry,dict) or entry.get('inputs')!=inputs:return None
    sizes=entry.get('sizes')
    if not isinstance(sizes,list):return None
    surfaces=[]
    for index,size in enumerate(sizes):
        try:image=load_image(str(directory/file_name(name,index)))
        except (pg.error,OSError):return None
        if list(image.get_size())!=list(size):return None
        surfaces.append(image.convert_alpha())
    return surfaces,entry.get('data')


def record(name,surfaces,data=None,inputs=None):
    """Note a computed bake. Kept only while baking, never during play."""
    if enabled():return
    if name in COMPUTED and COMPUTED[name][2]!=inputs:
        raise ValueError(f'two different bakes are named {name}')
    COMPUTED[name]=(list(surfaces),data,inputs)


def save(name,surfaces,data=None,inputs=None,directory=BAKED_DIR):
    """Write surfaces (all with per-pixel alpha) and their JSON data for name."""
    directory.mkdir(parents=True,exist_ok=True)
    for old in directory.glob(f'{name}-*.png'):old.unlink()
    for index,image in enumerate(surfaces):pg.image.save(image,str(directory/file_name(name,index)))
    entries=manifest(directory)
    entries[name]={'inputs':inputs,'sizes':[list(image.get_size()) for image in surfaces],'data':data}
    text=json.dumps(dict(sorted(entries.items())),indent=1,ensure_ascii=False)+'\n'
    (directory/MANIFEST).write_text(text,encoding='utf-8')
