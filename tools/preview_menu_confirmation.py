"""Capture the hold-to-confirm affordance without advancing the game."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game

game=Game(True)
try:
    game.settings.language='fr';game.start_level(5);game.state='play';game.enter_menu('pause')
    game.menu.selected['pause']=3;game.menu_key(pg.K_RETURN)
    game.update_menu_hold(.4,{pg.K_RETURN:True});game.draw(1,present=False)
    pg.image.save(game.capture(),ROOT/'output/pause-hold-confirmation.png')
finally:game.close()
