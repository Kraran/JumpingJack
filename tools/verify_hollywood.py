"""Separate real-physics geometry audits from finite-resource combat replays."""
import argparse
import json
import sys
import tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.audit_balance import audit_level,audit_balconies


def verify():
    levels=[audit_level(i) for i in range(17,21)]
    for row in levels:
        assert all(g['valid'] and g['window']>=32 for g in row['gaps']),row
        assert all(p['supported'] and p['edge_margin']>=60 for p in row['respawns']),row
        assert row['medallion_vertical_jump'],row
    report=dict(levels=levels,optional_routes=audit_balconies((17,18,19,20)),
                scope='Hero.update at fixed step, all ledges, pits, blades, medals and spawn supports; no enemies or energy.')
    (ROOT/'output/hollywood-layout-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(dict(levels=4,crossings=sum(len(r['gaps']) for r in levels),
               ledges=sum(r['balconies'] for r in report['optional_routes'])),flush=True)
    return report


def combat(adaptive=False):
    from jumpingjack.main import Game,STEP
    from tools.verify_greek_gameplay import replay
    from jumpingjack.attract import Pilot
    def aimed_replay(game,stage):
        game.new_game();game.start_level(stage);game.state='play';game.sound_on=False;game.invuln=0
        pilot=Pilot();events=[];previous_deaths=0
        for tick in range(120*240):  # noqa: B007 — tick is read after the loop
            axis,held,jump,fire,down=pilot.controls(game)
            game.time+=STEP;game.update(STEP,axis,held,jump,fire=fire,down=down)
            if game.deaths>previous_deaths:
                events.append(dict(kind=game.hero_death.kind,x=round(game.hero.x,2),y=round(game.hero.y,2)))
                previous_deaths=game.deaths
            if game.state in ('win','game_over'):break
        result=dict(level=stage,state=game.state,frames=tick+1,deaths=game.deaths,lives=game.lives,
                    energy=round(game.energy.value,2),crystals=len(game.taken),checkpoint=game.check_index,
                    hero=[round(game.hero.x,2),round(game.hero.y,2)],death_events=events,
                    enemies_active=True,initial_protection=False,pilot='existing attract.Pilot with actual ray bounds',
                    jumps=pilot.jumps,shots=pilot.shots)
        print(result,flush=True);return result
    with tempfile.TemporaryDirectory(prefix='jumpingjack-hollywood-combat-') as directory:
        root=Path(directory)
        game=Game(True,settings_path=root/'settings.json',saves_path=root/'saves',highscores_path=root/'scores.json')
        try:results=[(aimed_replay if adaptive else replay)(game,i) for i in range(17,21)]
        finally:game.close()
    filename='hollywood-adaptive-gameplay-validation.json' if adaptive else 'hollywood-gameplay-validation.json'
    (ROOT/'output'/filename).write_text(json.dumps(results,indent=2),encoding='utf-8')
    return results


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--combat',action='store_true')
    parser.add_argument('--adaptive-combat',action='store_true');args=parser.parse_args()
    verify()
    if args.combat or args.adaptive_combat:
        results=combat(adaptive=args.adaptive_combat)
        if any(r['state']!='win' for r in results):sys.exit('A bounded combat pilot did not finish every level; see report.')
