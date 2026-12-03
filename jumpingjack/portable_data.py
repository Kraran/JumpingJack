"""Portable player data: everything lives in the game folder, under data/."""
import os
from pathlib import Path

GAME_DIR=Path(__file__).resolve().parents[1]
DATA_DIR=GAME_DIR/'data'
# Files and folders that versions up to 0.9.0 wrote at the root of the game folder.
LEGACY_ENTRIES=('settings.json','highscores.json','saves','captures')


def migrate_legacy_data(game_dir=GAME_DIR,data_dir=DATA_DIR):
    """Move root-level player data into data/ once. Never overwrites: if the
    destination already exists, the old copy stays where it is. Returns the
    names that were moved; a failure leaves the original in place."""
    game_dir=Path(game_dir);data_dir=Path(data_dir);moved=[]
    for name in LEGACY_ENTRIES:
        source=game_dir/name;target=data_dir/name
        if not source.exists() or target.exists():continue
        try:
            data_dir.mkdir(parents=True,exist_ok=True)
            os.replace(source,target)
            moved.append(name)
        except OSError:continue
    return moved
