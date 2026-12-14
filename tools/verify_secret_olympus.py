"""Keep the no-energy geometry audit separate from a live-enemy combat pilot."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from jumpingjack.main import Game,Platform,ROOT
from jumpingjack import secret_olympus_level as olympus
from tools.audit_balance import crossing,jump_windows
from tools.verify_greek_gameplay import replay


def audit():
    platforms,gems=olympus.build(Platform);floors=[p for p in platforms if p.ground]
    gaps=[crossing(platforms,a,b,8) for a,b in zip(floors,floors[1:])]
    medals=[]
    for floor,path in olympus.MEDAL_ROUTES:
        source=next(p for p in floors if p.x==floor);steps=[]
        for x in path:
            target=next(p for p in platforms if p.x==x and not p.ground)
            steps.append(jump_windows(platforms,source,target,8));source=target
        medals.append(steps)
    result=dict(gaps=gaps,medals=medals,hoplites=len(olympus.HOPLITES),gyrospheres=len(olympus.GYROSPHERES),
                shards=len(gems),energy_available=len(gems)*10,ray_cost=30,
                scope='Real hero geometry without glide or enemies; not combat balance.')
    assert all(r['valid'] for r in gaps) and all(r['valid'] for route in medals for r in route)
    return result


def combat():
    with tempfile.TemporaryDirectory(prefix='jj-olympus-combat-') as directory:
        root=Path(directory);g=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
        try:
            def setup(game):game.enter_secret_olympus();game.energy.value=0
            last={}
            def finished(game):
                if game.in_secret_olympus:
                    last.update(olympus_x=game.hero.x,hoplites_defeated=sum(not e.alive for e in game.hoplites),
                                gyrospheres_defeated=sum(not e.alive for e in game.gyrospheres),
                                shards_collected=len(game.taken),medals_collected=len(game.secret_state['collected']))
                    return False
                return True
            result=replay(g,8,setup=setup,finished=finished)
            result.update(last,initial_energy=0,
                          exit_reached=last.get('olympus_x',0)>olympus.EXIT_X-10,
                          scope='Live enemies and finite energy, unprotected main route; not all-medal balance.')
            return result
        finally:g.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--combat',action='store_true');args=parser.parse_args()
    output=ROOT/'output/secret-olympus-08';output.mkdir(exist_ok=True)
    result=audit();(output/'geometry.json').write_text(json.dumps(result,indent=2))
    print({k:v for k,v in result.items() if k not in ('gaps','medals')},flush=True)
    if args.combat:
        result=combat();(output/'combat.json').write_text(json.dumps(result,indent=2))
        if not result['completed'] or not result['exit_reached']:raise SystemExit('Combat pilot did not reach the Olympus exit')
