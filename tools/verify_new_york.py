"""Audit every New York crossing, checkpoint and vertical step with real physics."""
import json
import argparse
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from unittest.mock import patch
from tools.audit_balance import audit_level,audit_balconies
from jumpingjack.campaign import TOWERS
import tools.verify_tower as tower_verifier


def optional_routes():return audit_balconies((13,14,15))


def verify():
    levels=[audit_level(i) for i in range(13,17)]
    for row in levels:
        assert all(g['valid'] for g in row['gaps']),row
        assert all(p['supported'] and p['edge_margin']>=60 for p in row['respawns']),row
        assert row['medallion_vertical_jump'],row
    with patch.object(tower_verifier,'tower',TOWERS[16]):tower=tower_verifier.verify(inspect_spikes=True)
    assert not tower['unsafe_spike_rows'],tower
    report=dict(levels=levels,tower=tower,optional_routes=optional_routes(),scope='Real hero physics; no enemies, glide, teleports or energy expenditure.')
    (ROOT/'output').mkdir(exist_ok=True)
    (ROOT/'output/new-york-layout-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(dict(levels=4,horizontal_crossings=sum(len(r['gaps']) for r in levels),tower_steps=tower['platforms_reached'],
               unsafe_spike_rows=tower['unsafe_spike_rows']),flush=True)
    return report


def combat():
    from jumpingjack.main import Game
    from tools.verify_greek_gameplay import replay
    from tools.verify_tower_gameplay import replay as tower_replay
    game=Game(True)
    try:results=[replay(game,i) for i in (13,14,15)]
    finally:game.close()
    try:results.append(dict(level=16,**tower_replay(16)))
    except AssertionError as error:results.append(dict(level=16,state='incomplete',error=str(error)))
    (ROOT/'output').mkdir(exist_ok=True)
    (ROOT/'output/new-york-gameplay-validation.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print({r['level']:r['state'] for r in results},flush=True)
    return results


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--combat',action='store_true');args=parser.parse_args()
    verify()
    if args.combat:
        results=combat()
        if any(r['state']!='win' for r in results):sys.exit('A bounded combat pilot did not complete every level.')
