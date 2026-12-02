"""Local, validated top-15 scores with atomic writes and stable run identities."""
from campaign import LAST_LEVEL
import json
import os
from pathlib import Path
import tempfile

LIMIT=15
ALPHABET='ABCDEFGHIJKLMNOPQRSTUVWXYZ'


def valid_initials(value):
    return isinstance(value,str) and len(value)==3 and all(c in ALPHABET for c in value)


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
                    and row.get('outcome') in ('game_over','win')):
                    rows.append({k:row[k] for k in ('initials','score','level','outcome','run_id')})
            rows.sort(key=lambda row:-row['score']);seen=set();self.entries=[]
            for row in rows:
                if row['run_id'] not in seen:self.entries.append(row);seen.add(row['run_id'])
            self.entries=self.entries[:LIMIT]
        except (OSError,ValueError,UnicodeError):return

    def qualifies(self,score,run_id):
        if type(score) is not int or not 0<score<=10**9 or not valid_run_id(run_id):return False
        old=next((r for r in self.entries if r['run_id']==run_id),None)
        if old is not None and score<=old['score']:return False
        others=[r for r in self.entries if r['run_id']!=run_id]
        return len(others)<LIMIT or score>others[-1]['score']

    def submit(self,initials,score,level,outcome,run_id):
        if not valid_initials(initials) or type(level) is not int or not 1<=level<=LAST_LEVEL or outcome not in ('game_over','win'):
            raise ValueError('Score invalide')
        if self.path is not None:self.load()
        if not self.qualifies(score,run_id):return False
        rows=[dict(row) for row in self.entries if row['run_id']!=run_id]
        rows.append(dict(initials=initials,score=score,level=level,outcome=outcome,run_id=run_id))
        rows.sort(key=lambda row:-row['score']);rows=rows[:LIMIT]
        if self.path is not None:
            self.path.parent.mkdir(parents=True,exist_ok=True)
            temporary=None
            try:
                with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=self.path.parent,
                                                 prefix=self.path.name+'.',suffix='.tmp',delete=False) as file:
                    temporary=Path(file.name)
                    json.dump({'version':1,'entries':rows},file,ensure_ascii=False,indent=2)
                    file.flush();os.fsync(file.fileno())
                os.replace(temporary,self.path)
            finally:
                if temporary is not None and temporary.exists():temporary.unlink()
        self.entries=rows
        return True


class Initials:
    def __init__(self):self.text='AAA';self.index=0;self.direction=(0,0)

    def type_letter(self,letter):
        letter=letter.upper()
        if len(letter)!=1 or letter not in ALPHABET:return False
        self.text=self.text[:self.index]+letter+self.text[self.index+1:]
        self.index=min(2,self.index+1)
        return True

    def step(self,horizontal=0,vertical=0):
        self.index=(self.index+horizontal)%3
        if vertical:
            value=ALPHABET[(ALPHABET.index(self.text[self.index])-vertical)%len(ALPHABET)]
            self.text=self.text[:self.index]+value+self.text[self.index+1:]
