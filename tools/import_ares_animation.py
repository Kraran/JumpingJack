"""Import the approved, baked Ares atlases without changing original resources."""
import argparse,hashlib,json,shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
FILES={'sword-atlas.png':'ares-morph-trial/atlas.png',
       'sword-geometry.json':'ares-morph-trial/geometry.json',
       'guard-atlas.png':'ares-guard-morph-trial/atlas.png',
       'guard-geometry.json':'ares-guard-morph-trial/geometry.json',
       'head-atlas.png':'ares-head-trial/atlas.png',
       'head-geometry.json':'ares-head-trial/geometry.json'}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('source_worktree',type=Path)
    args=parser.parse_args();target=ROOT/'assets/ares-animation';target.mkdir(exist_ok=True)
    report={'source_commit':'e60d812','files':{}}
    for name,relative in FILES.items():
        source=args.source_worktree/'assets'/relative;destination=target/name
        digest=hashlib.sha256(source.read_bytes()).hexdigest()
        if destination.exists() and hashlib.sha256(destination.read_bytes()).hexdigest()!=digest:
            raise RuntimeError(f'Refusing to overwrite a different resource: {destination}')
        shutil.copy2(source,destination)
        report['files'][name]={'source':relative,'sha256':digest}
    (target/'import-report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(f'Imported {len(FILES)} approved resources to {target}')

if __name__=='__main__':main()
