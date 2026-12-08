"""Verify solar-triumph margins, translations and GPU uploads with private data."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pygame as pg
from jumpingjack.main import Game
from jumpingjack.localization import CODES
from jumpingjack.cycle_finale import BUTTONS,COLUMNS


def preview(native=False,all_languages=False):
    output=Path('output/cycle-finale-review');output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='jj-cycle-') as directory:
        private=Path(directory)
        g=Game(not native,fullscreen=False,settings_path=private/'settings.json',saves_path=private/'saves',highscores_path=private/'scores.json')
        try:
            g.new_game();g.start_level(20);g.enter_sobek();g.sobek.hp=0;g.sobek.state='done'
            g.lives=4;g.score=264250;g.level_score=16400;g.elapsed=232;g.level_stats['kills']=7
            g.cycle_totals.update(score=247850,kills=139,elapsed=2680)
            g.complete_level();g.continue_or_restart();g.finish_results_reveal()
            reports=[]
            for language in CODES if all_languages else ('fr','en','de','ru'):
                g.set_language(language);g.draw(present=True)
                pg.image.save(g.capture(),output/f'triomphe-{language}.png')
                bounds=[];original=g.text
                def check_text(txt,pos,size=20,color=(246,236,210),**kwargs):
                    result=original(txt,pos,size,color,**kwargs)
                    image=g.cache_text(txt,size,color,kwargs.get('serif',False))
                    width,height=image.get_size();maximum=kwargs.get('max_width')
                    ratio=min(1.,maximum*1.5/width) if maximum else 1.
                    rect=pg.Rect(0,0,round(width*ratio),round(height*ratio));rect.center=g.canvas.point(pos)
                    # Check actual text areas against the prepared frame interiors.
                    if size==14:
                        column=next(pg.Rect(r) for r in COLUMNS if r[0]<=pos[0]<=r[0]+r[2])
                        limit=pg.Rect(round(column.x*1.5),round(column.y*1.5),round(column.w*1.5),round(column.h*1.5))
                        assert limit.contains(rect),(language,txt,rect,limit)
                    if size==21:
                        button=next(pg.Rect(r) for r in BUTTONS if pg.Rect(r).collidepoint(pos))
                        limit=pg.Rect(round(button.x*1.5),round(button.y*1.5),round(button.w*1.5),round(button.h*1.5)).inflate(-24,-24)
                        assert limit.contains(rect),(language,txt,rect,limit)
                    bounds.append(dict(text=txt,bounds=list(rect)))
                    return result
                before=g.cycle_summary();uploads=g.native_canvas.uploads
                original_number=g.results_art.number
                def check_number(game,value,position,size,max_width=None,anchor='midtop'):
                    result=original_number(game,value,position,size,max_width,anchor)
                    bank,areas=game.results_art.numbers[size]
                    width=sum(areas[c].w for c in str(value));ratio=min(1.,max_width*1.5/width) if max_width else 1.
                    rect=pg.Rect(0,0,round(width*ratio),round(bank.get_height()*ratio))
                    setattr(rect,anchor,game.canvas.point(position))
                    column=next(pg.Rect(r) for r in COLUMNS if r[0]<=position[0]<=r[0]+r[2])
                    limit=pg.Rect(round(column.x*1.5),round(column.y*1.5),round(column.w*1.5),round(column.h*1.5)).inflate(-24,-18)
                    assert limit.contains(rect),(language,value,rect,limit)
                    return result
                with patch.object(g,'text',side_effect=check_text),\
                     patch.object(g.results_art,'number',side_effect=check_number),\
                     patch('pygame.transform.smoothscale',side_effect=AssertionError('render transform')),\
                     patch('pygame.image.load',side_effect=AssertionError('render load')),\
                     patch('pygame.font.SysFont',side_effect=AssertionError('render font')):
                    for _ in range(8):g.time+=.1;g.draw(present=False)
                assert g.native_canvas.uploads==uploads
                assert g.cycle_summary()==before
                reports.append(dict(language=language,text=bounds,new_texture_uploads=0))
            g.set_language('fr');assert g.save_slot(0);g.draw();pg.image.save(g.capture(),output/'triomphe-save.png')
            g.cycle=10;g.menu.message='';g.prepare_results_labels();g.draw();pg.image.save(g.capture(),output/'triomphe-cycle10.png')
            report=dict(gpu=g.native_canvas.gpu,renderer=g.presentation.renderer,languages=reports,private_data=True)
            (output/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
            print(json.dumps(dict(gpu=report['gpu'],renderer=report['renderer'],languages=len(reports))),flush=True)
        finally:g.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native-check',action='store_true');parser.add_argument('--all-languages',action='store_true')
    args=parser.parse_args();preview(args.native_check,args.all_languages)
