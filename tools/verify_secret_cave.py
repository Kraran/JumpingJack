"""Separate no-energy geometry audit and bounded live-scorpion combat replay."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jumpingjack.main import Game,Platform,ROOT
from jumpingjack import secret_cave_level as cave
from tools.audit_balance import crossing,jump_windows
from tools.verify_greek_gameplay import replay


def audit():
    platforms,gems=cave.build(Platform);floors=[p for p in platforms if p.kind=='cave_floor']
    gaps=[crossing(platforms,a,b,3) for a,b in zip(floors,floors[1:])]
    medals=[]
    for floor,path in ((1840,(2010,2260,2530,2770)),(5390,(6640,6880,7120,7330)),
                       (10940,(11080,11230,11470,11700))):
        source=next(p for p in platforms if p.x==floor and p.ground);steps=[]
        for x in path:
            target=next(p for p in platforms if p.x==x and not p.ground)
            steps.append(jump_windows(platforms,source,target,3));source=target
        medals.append(steps)
    result=dict(gaps=gaps,medals=medals,scorpions=len(cave.SCORPIONS),shards=len(gems),
                energy_available=len(gems)*10,ray_cost=30,scope='Real hero geometry only, no enemies or glide.')
    assert all(r['valid'] for r in gaps) and all(r['valid'] for route in medals for r in route)
    return result


def combat():
    with tempfile.TemporaryDirectory(prefix='jj-secret-combat-') as directory:
        root=Path(directory);g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
        try:
            def setup(game):game.enter_secret_cave();game.energy.value=0
            last={}
            def finished(game):
                if game.in_secret_cave:
                    last.update(scorpions_defeated=sum(not e.alive for e in game.scorpions),
                                shards_collected=len(game.taken),medals_collected=len(game.secret_cave['collected']),
                                cave_checkpoint=game.check_index)
                    return False
                return True
            result=replay(g,3,setup=setup,finished=finished)
            result.update(last,initial_energy=0,scorpions_total=len(cave.SCORPIONS),
                          scope='Complete optional main route with live enemies; does not prove all-medal combat balance.')
            return result
        finally:g.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--combat',action='store_true');args=parser.parse_args()
    output=ROOT/'output/secret-cave-03';output.mkdir(exist_ok=True)
    result=audit();(output/'geometry.json').write_text(json.dumps(result,indent=2))
    print({k:v for k,v in result.items() if k not in ('gaps','medals')},flush=True)
    if args.combat:
        result=combat();(output/'combat.json').write_text(json.dumps(result,indent=2))
        if not result['completed']:raise SystemExit('Bounded combat pilot did not return to the temple')
