"""Run every test module in a fresh process, with deterministic CI sharding."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]


def selected_modules(directory,index=0,count=1,pattern='test*.py'):
    if count<1 or not 0<=index<count:raise ValueError('Invalid test shard')
    files=sorted(Path(directory).glob(pattern))
    if not files:raise ValueError('No test modules found')
    return [path for position,path in enumerate(files) if position%count==index]


def run_modules(files,runner=subprocess.run):
    records=[];environment=os.environ.copy();environment['PYTHONUTF8']='1'
    environment['SDL_VIDEODRIVER']='dummy';environment['SDL_AUDIODRIVER']='dummy'
    for path in files:
        print(f'\n=== {path.name} ===',flush=True)
        result=runner([sys.executable,'-X','utf8','-m','unittest','discover','-s',str(path.parent),'-p',path.name,'-v'],
                      cwd=ROOT,env=environment,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
        print(result.stdout,flush=True)
        counts=re.findall(r'Ran (\d+) tests? in ',result.stdout)
        count=int(counts[-1]) if counts else 0
        records.append(dict(module=path.name,tests=count,passed=result.returncode==0 and count>0,exit_code=result.returncode))
    return records


if __name__=='__main__':
    # A Windows console (cp1252) cannot print ← or Cyrillic from a failing test: replace, don't crash.
    sys.stdout.reconfigure(errors='replace')
    parser=argparse.ArgumentParser();parser.add_argument('--shard-index',type=int,default=0)
    parser.add_argument('--shard-count',type=int,default=1);parser.add_argument('--pattern',default='test*.py')
    args=parser.parse_args();files=selected_modules(ROOT/'tests',args.shard_index,args.shard_count,args.pattern)
    records=run_modules(files)
    report=dict(shard=args.shard_index,shards=args.shard_count,modules=len(records),tests=sum(r['tests'] for r in records),
                failures=[r['module'] for r in records if not r['passed']],results=records)
    output=ROOT/'output/test-results';output.mkdir(parents=True,exist_ok=True)
    (output/f'shard-{args.shard_index}.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('SHARD_RESULT '+json.dumps({k:v for k,v in report.items() if k!='results'}),flush=True)
    if not records or report['failures']:raise SystemExit(1)
