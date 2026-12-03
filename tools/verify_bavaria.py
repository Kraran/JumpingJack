"""Acropolis and World 3 routes; bounded combat replays reported separately."""
import argparse
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from jumpingjack.campaign import TOWERS
from tools.audit_balance import audit_level,audit_balconies
import tools.verify_tower as tower_verifier


def verify():
    levels=[audit_level(level) for level in range(9,13)]
    old=tower_verifier.tower
    try:
        tower_verifier.tower=TOWERS[12]
        tower=tower_verifier.verify(inspect_spikes=True)
    finally:tower_verifier.tower=old
    for row in levels:
        assert all(gap['valid'] for gap in row['gaps']),row
        assert all(point['supported'] for point in row['respawns']),row
        assert row['medallion_vertical_jump'],row
    assert not tower['unsafe_spike_rows'],tower
    report=dict(levels=levels,tower=tower,balconies=audit_balconies((8,9,10,11)),
                acropolis=audit_level(8),scope='Real hero physics; no enemies, glide, teleports or energy expenditure.')
    assert all(gap['valid'] for gap in report['acropolis']['gaps'])
    assert report['acropolis']['medallion_vertical_jump']
    (ROOT/'output'/'bavaria-layout-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(dict(levels=len(levels)+1,horizontal_crossings=sum(len(row['gaps']) for row in levels)+len(report['acropolis']['gaps']),
               medallions=sum(row['medallion_vertical_jump'] for row in levels)+int(report['acropolis']['medallion_vertical_jump']),
               balconies=sum(row['balconies'] for row in report['balconies']),
               tower_steps=tower['platforms_reached'],unsafe_spike_rows=tower['unsafe_spike_rows']),flush=True)
    return report


def combat():
    from jumpingjack.main import Game
    from tools.verify_greek_gameplay import replay
    from tools.verify_tower_gameplay import replay as tower_replay
    game=Game(True)
    try:results=[replay(game,level) for level in (8,9,10,11)]
    finally:game.close()
    try:results.append(dict(level=12,**tower_replay(12)))
    except AssertionError as error:results.append(dict(level=12,error=str(error),state='incomplete'))
    (ROOT/'output'/'bavaria-gameplay-validation.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print({row['level']:row.get('state') for row in results},flush=True)
    return results


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--combat',action='store_true');args=parser.parse_args()
    verify()
    if args.combat:
        results=combat()
        if any(row.get('state')!='win' for row in results):sys.exit('A bounded combat pilot did not complete every level.')
