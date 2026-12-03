"""Read-only syntax, asset and publication-boundary checks for a release."""
import ast
import json
from pathlib import Path
import re
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def audit():
    paths=subprocess.check_output(['git','ls-files','-co','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')
    paths=sorted({p for p in paths if p and not p.startswith('output/') and (ROOT/p).is_file()})
    errors=[];python_files=0;comments=0;assets=0;largest=[]
    secret=re.compile(r'\b(?:gh[pousr]_[A-Za-z0-9]{32,}|github_pat_[A-Za-z0-9_]{40,}|sk-[A-Za-z0-9]{32,})\b')
    for name in paths:
        path=ROOT/name;size=path.stat().st_size
        if size>=100*1024*1024:errors.append(f'GitHub file size limit: {name}')
        largest.append((size,name))
        if name.startswith(('saves/','reference/','.env')) or Path(name).name in ('settings.json','highscores.json'):
            errors.append(f'Private data in publication inventory: {name}')
        if path.suffix=='.py':
            source=path.read_text(encoding='utf-8-sig');ast.parse(source,filename=name);compile(source,name,'exec')
            python_files+=1;comments+=sum(line.lstrip().startswith('#') for line in source.splitlines())
            if secret.search(source):errors.append(f'Credential-like literal: {name}')
        if name.startswith('assets/') and path.suffix.lower() in ('.png','.jpg','.webp'):
            from PIL import Image
            with Image.open(path) as image:image.verify()
            assets+=1
    from jumpingjack.ui_catalog import ROWS
    from jumpingjack.localization import CODES
    if set(ROWS)!=set(CODES):errors.append('UI language coverage mismatch')
    from jumpingjack.version import VERSION
    result=dict(version=VERSION,python_files=python_files,comment_lines=comments,verified_images=assets,languages=len(ROWS),
                largest_files=[dict(path=name,bytes=size) for size,name in sorted(largest,reverse=True)[:8]],errors=errors)
    return result


if __name__=='__main__':
    report=audit();destination=ROOT/'output/release-0.9.0/static-audit.json';destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report),flush=True)
    if report['errors']:raise SystemExit(1)
