"""Exercise initials, atomic score persistence and both score screens with sample data."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.high_scores import HighScores


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--gpu',action='store_true');args=parser.parse_args()
    with tempfile.TemporaryDirectory(dir=ROOT/'output',prefix='highscores-preview-') as directory:
        temporary=Path(directory)
        game=Game(not args.gpu,fullscreen=False,settings_path=temporary/'settings.json',
                  saves_path=temporary/'saves',highscores_path=temporary/'highscores.json')
        try:
            for index,(name,score,level) in enumerate((('RAA',46850,8),('ZEQ',42150,8),('HEL',39700,8),
                                                     ('SOL',28400,6),('NIL',21900,5),('ANK',7300,4),('JAX',950,3))):
                game.high_scores.submit(name,score,level,'game_over',f'{index:032x}')
            game.new_game();game.start_level(7);game.state='game_over';game.lives=0;game.score=31550
            game.continue_or_restart()
            for letter in 'mjr':game.menu_key(pg.key.key_code(letter),letter)
            assert game.initials.text=='MJR'
            game.draw(1,present=False);initials_capture=game.capture()
            pg.image.save(initials_capture,ROOT/'output/high-score-initials.png')
            game.submit_high_score();game.draw(1,present=False)
            table_capture=game.capture();pg.image.save(table_capture,ROOT/'output/high-score-table.png')
            board=pg.Surface((1920,540))
            board.blit(pg.transform.smoothscale(initials_capture,(960,540)),(0,0))
            board.blit(pg.transform.smoothscale(table_capture,(960,540)),(960,0))
            pg.image.save(board,ROOT/'output/high-score-overview.png')
            assert game.high_scores.entries==HighScores(temporary/'highscores.json').entries
            before=game.native_canvas.uploads
            for page in ('initials','highscores','initials','highscores'):
                game.state=page;game.draw(1,present=False)
            assert game.native_canvas.uploads==before
            report={'gpu':game.native_canvas.gpu,'initials':'MJR','score':31550,'rank':4,
                    'persistent_reload':True,'repeated_screen_uploads':game.native_canvas.uploads-before,
                    'sample_scores_only':True}
            (ROOT/'output/high-score-ui-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
            print(json.dumps(report))
        finally:game.close()
