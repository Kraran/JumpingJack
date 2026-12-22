"""Local time trials, stored separately from point rankings and save slots."""
import json
from jumpingjack.atomic_io import write_text
from jumpingjack.high_scores import valid_initials


def centiseconds(seconds):
    # Round once at the precision shown, including carries across minute boundaries.
    return int(seconds*100+.5+1e-8)


def clock_text(value):
    minutes,rest=divmod(value,6000)
    return f'{minutes:02}:{rest//100:02}.{rest%100:02}'


def course(game):
    if game.in_secret_zeus:return 'boss-zeus'
    if game.in_hades and game.secret_hades['stage']==4 and (game.sobek or game.secret_hades['completed']):
        return 'boss-hades'
    if game.in_secret_excursion:return None
    if game.sobek is not None:return f'world-{game.level_id//4}'
    return f'level-{game.level_id}'


class BestTimes:
    def __init__(self,path=None):
        self.path=path
        self.entries={}
        if path is not None:
            try:self.entries=self.read()
            except (ValueError,OSError):pass

    def read(self):
        try:data=json.loads(self.path.read_text(encoding='utf-8'))
        except FileNotFoundError:return {}
        if not isinstance(data,dict) or data.get('version')!=1 or not isinstance(data.get('times'),dict):
            raise ValueError('Invalid best times')
        return {key:row for key,row in data['times'].items()
                if isinstance(row,dict) and type(row.get('cs')) is int and row['cs']>0
                and valid_initials(row.get('player'))}

    def submit(self,key,value,player):
        if value<=0 or not valid_initials(player):return False
        entries=self.read() if self.path is not None else self.entries
        if key in entries and entries[key]['cs']<=value:
            self.entries=entries
            return False
        updated={**entries,key:{'cs':value,'player':player}}
        if self.path is not None:
            write_text(self.path,json.dumps({'version':1,'times':updated},ensure_ascii=False,indent=2)+'\n')
        self.entries=updated
        return key in entries
