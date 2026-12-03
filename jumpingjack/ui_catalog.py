"""Complete offline catalogs for help, input bindings, credits and demo notice."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'assets/i18n'
ROWS=json.loads((ROOT/'interface.json').read_text(encoding='utf-8'))
for path in sorted(ROOT.glob('*.json')):
    if path.stem!='interface':ROWS[path.stem]={key:value.split('|') for key,value in json.loads(path.read_text(encoding='utf-8')).items()}
for code,groups in ROWS.items():
    if set(groups)!=set(ROWS['fr']):raise ValueError(f'Incomplete UI catalog: {code}')
    for group,values in groups.items():
        if len(values)!=len(ROWS['fr'][group]) or any(not v.strip() for v in values):
            raise ValueError(f'Incomplete UI catalog: {code}/{group}')
INDEX={}
for group,sources in ROWS['fr'].items():
    for i,source in enumerate(sources):
        INDEX[source]=(group,i)
        INDEX[ROWS['en'][group][i]]=(group,i)


def translated(text,language):
    position=INDEX.get(text)
    if position is None or language not in ROWS:return None
    group,index=position
    return ROWS[language][group][index]
