"""Capture level, pre-boss and world results using private test data."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import argparse
import json
import tempfile
import pygame as pg
from jumpingjack.main import Game,Hero
from jumpingjack.campaign import TOWERS


def preview(native=False,output=None):
    output=output or Path('output/level-results-v1');output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-results-') as private:
        root=Path(private)
        game=Game(not native,fullscreen=False,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
        records=[]
        try:
            game.sound_on=False
            for world in range(5):
                for kind in ('ordinary','preboss','boss'):
                    boss=kind=='boss';level=world*4+(1 if kind=='ordinary' else 4)
                    game.new_game();game.start_level(level);game.state='play'
                    if boss:
                        game.enter_sobek();game.sobek.hp=0;game.sobek.state='done'
                    else:
                        # Frame the ordinary level's actual end rather than its entrance.
                        game.hero.x=min(game.world_length-160,game.world_length*.92)
                        game.cam=game.prev_cam=max(0.,game.world_length-1280)
                        if level in TOWERS:
                            tower=TOWERS[level];game.hero=Hero(*tower.SUMMIT);game.hero.grounded=True
                            game.cam_y=game.prev_cam_y=tower.camera_target(game.hero.y)
                    game.score=12570;game.level_score=4750;game.elapsed=247
                    game.lives=4;game.deaths=2;game.cycle=2 if level==20 else 1
                    game.level_stats.update(shards=69,medallions=1,kills=21,props=3)
                    if boss:
                        game.world_totals.update(shards=151,medallions=3,kills=44,props=8,elapsed=512,deaths=3,score=6300,
                                                 life_bonus=900*(2 if level==20 else 1))
                    game.complete_level();game.time+=4
                    if boss:game.save_slot(0)
                    name=kind+f'-world-{world+1}.png'
                    game.draw();pg.image.save(game.capture(),output/name)
                    game.draw(present=False);uploads=game.native_canvas.uploads
                    for _ in range(3):game.draw(present=False)
                    assert game.native_canvas.uploads==uploads
                    stable_time=game.time;uploads=game.native_canvas.uploads
                    for frame in range(19):
                        game.time=game.victory_started+frame*.12;game.draw(present=False)
                    assert game.native_canvas.uploads==uploads
                    game.time=stable_time
                    records.append(dict(level=level,layout='C' if boss else 'A',image=name,
                                        uploads_during_repeat=0,uploads_during_count=0,
                                        summary=game.results_summary()))
            for language in ('en','ru'):
                game.set_language(language);game.draw()
                pg.image.save(game.capture(),output/f'boss-world-5-{language}.png')
            report=dict(gpu=game.native_canvas.gpu,renderer=game.presentation.renderer,captures=records,private_player_files=True)
            (output/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(json.dumps(report),flush=True)
        finally:game.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true');parser.add_argument('--output',type=Path)
    args=parser.parse_args();preview(args.native_check,args.output)
