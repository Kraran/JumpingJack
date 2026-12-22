"""Local, validated top-15 scores with atomic writes and stable run identities."""
from jumpingjack.campaign import LAST_LEVEL
import json
from jumpingjack.atomic_io import write_text
from pathlib import Path

LIMIT=15
MAX_NAME=12


def name_character(c):
    return c in "0123456789 -_.'" or (c.isalpha() and c.isupper() and
            ('A'<=c<='Z' or 'À'<=c<='ɏ' or 'Ѐ'<=c<='ӿ'))


def valid_initials(value):
    return isinstance(value,str) and 1<=len(value)<=MAX_NAME and value==value.strip() and all(name_character(c) for c in value)


def valid_run_id(value):
    return isinstance(value,str) and len(value)==32 and all(c in '0123456789abcdef' for c in value)


class HighScores:
    def __init__(self,path=None):
        self.path=Path(path) if path is not None else None
        self.entries=[]
        self.load()

    def load(self):
        if self.path is None:return
        try:
            data=json.loads(self.path.read_text(encoding='utf-8'))
            if not isinstance(data,dict) or data.get('version')!=1 or not isinstance(data.get('entries'),list):return
            rows=[]
            for row in data['entries'][:1000]:
                if (isinstance(row,dict) and valid_initials(row.get('initials')) and valid_run_id(row.get('run_id'))
                    and type(row.get('score')) is int and 0<row['score']<=10**9
                    and type(row.get('level')) is int and 1<=row['level']<=LAST_LEVEL
                    and row.get('difficulty','normal') in ('normal','veteran') and row.get('outcome') in ('game_over','win')):
                    rows.append({k:row[k] for k in ('initials','score','level','outcome','run_id')})
                    if row.get('difficulty')=='veteran':rows[-1]['difficulty']='veteran'
            rows.sort(key=lambda row:-row['score']);seen=set();self.entries=[]
            for row in rows:
                if row['run_id'] not in seen:self.entries.append(row);seen.add(row['run_id'])
            self.entries=self.entries[:LIMIT]
        except (OSError,ValueError,UnicodeError):return

    def qualifies(self,score,run_id,difficulty='normal'):
        if difficulty not in ('normal','veteran'):return False
        if type(score) is not int or not 0<score<=10**9 or not valid_run_id(run_id):return False
        old=next((r for r in self.entries if r['run_id']==run_id),None)
        if old is not None and score<=old['score']:return False
        others=[r for r in self.entries if r['run_id']!=run_id]
        return len(others)<LIMIT or score>others[-1]['score']

    def submit(self,initials,score,level,outcome,run_id,difficulty='normal'):
        if not valid_initials(initials) or type(level) is not int or not 1<=level<=LAST_LEVEL or outcome not in ('game_over','win'):
            raise ValueError('Score invalide')
        if self.path is not None:self.load()
        if not self.qualifies(score,run_id,difficulty):return False
        rows=[dict(row) for row in self.entries if row['run_id']!=run_id]
        rows.append(dict(initials=initials,score=score,level=level,outcome=outcome,run_id=run_id))
        if difficulty=='veteran':rows[-1]['difficulty']='veteran'
        rows.sort(key=lambda row:-row['score']);rows=rows[:LIMIT]
        if self.path is not None:
            write_text(self.path,json.dumps({'version':1,'entries':rows},ensure_ascii=False,indent=2)+'\n')
        self.entries=rows
        return True


class Initials:
    """Name editor. The saved suggestion is selected until typing begins."""
    def __init__(self,text=None):
        self.text=text if valid_initials(text) else 'JACK'
        self.replace=True
        self.index=10
        self.direction=(0,0)
        self.next_repeat=0.

    def type_letter(self,letter):
        letter=letter.upper()
        if len(letter)!=1 or not name_character(letter):return False
        prefix='' if self.replace and letter!=' ' else self.text
        if len(prefix)>=MAX_NAME or (letter==' ' and (not prefix or prefix.endswith(' '))):return False
        self.text=prefix+letter
        self.replace=False
        return True

    def erase(self,selection=False):
        self.text='' if selection and self.replace else self.text[:-1]
        self.replace=False
