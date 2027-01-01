"""JSON extension for simultaneous play. Each live run uses the solo save schema."""
from jumpingjack.boss_encounters import SAVED_LEVELS, class_for_key
from jumpingjack.savegame import capture, indices, number, restore, validate

ENEMIES = ('crocodiles', 'vultures', 'scorpions', 'gyrospheres', 'hoplites', 'sharks')
SECRETS = {'secret_cave': 3, 'secret_olympus': 8, 'secret_hades': 8,
           'secret_crypt': 12, 'sewer': 13, 'secret_malibu': 17}


def room_delta(room):
    if 'sobek' in room:
        return {'boss': room['sobek'].document()}
    return dict(taken=sorted(room['taken']), dead_beetles=sorted(room['dead_beetles']),
                vases=[i for i, vase in enumerate(room['vases']) if vase.broken],
                **{name: [i for i, enemy in enumerate(room[name]) if not enemy.alive]
                   for name in ENEMIES})


def apply_room(p, delta):
    """Inactive rooms need no art or live actors until a player enters again."""
    if p.sobek is not None:
        p.sobek = type(p.sobek).from_document(delta['boss'])
        return
    p.taken.update(i for i in delta['taken'] if i < len(p.gems))
    p.dead_beetles.update(i for i in delta['dead_beetles'] if i < len(p.beetle_motions))
    for i, vase in enumerate(p.vases):
        if i in delta['vases']:
            vase.shatter()
            vase.update(10.)
    for name in ENEMIES:
        for i, enemy in enumerate(getattr(p, name)):
            if i in delta[name]:
                if name == 'gyrospheres':
                    enemy.destroy()
                else:
                    enemy.ignite()


def capture_duo(duo):
    from jumpingjack.duo import location
    duo.bind()
    runs = []
    transitions = []
    for p in duo.players:
        run = capture(p, session=False)
        if p.sobek is not None:
            boss = run[p.sobek.save_key]
            boss['ray_active'] = p.solar.active
            boss['ray_touched'] = getattr(p, 'boss_ray_touched', False)
            if not p.lives:
                run['between_levels'] = False
        # Later stages may have been collected by the partner already.
        if p.in_sewers and p.sewer_stage < 3:
            run['sewers']['collected'] = []
        if p.in_hades:
            hades = run['secret_hades']
            hades['collected'] = [i for i in hades['collected'] if i < hades['stage']]
        runs.append(run)
        transitions.append(dict(state=p.state, travel=p.world_journey.elapsed,
                                victory=p.secret_victory, duration=p.secret_duration,
                                fade=p.malibu_fade, crouch_fire=p.crouch_fire))
    active = {location(p) for p in duo.players}
    archived = dict(duo.archive)
    archived.update((key, room_delta(room)) for key, room in duo.rooms.items() if key not in active)
    runs[0]['duo'] = dict(jenny=runs[1], transitions=transitions, friendly_fire=duo.friendly_fire,
                          claims=[[cycle, sorted(ids)] for cycle, ids in duo.claims.items()],
                          secrets=[[*key, list(ids)] for key, ids in duo.secret_claims.items()],
                          rooms=[[*key, delta] for key, delta in archived.items()],
                          clocks=[[*key, t] for key, t in duo.clocks.items()])
    return runs[0]


def room_key(cycle, level, area):
    number(cycle, 1, 10**9, integer=True)
    number(level, 1, 20, integer=True)
    if isinstance(area, (tuple, list)):
        if len(area) != 2 or (area[0], level) not in (('sewer', 13), ('hades', 8)):
            raise ValueError('Zone invalide')
        number(area[1], 1, 4, integer=True)
        area = tuple(area)
    elif area != 'main' and SAVED_LEVELS.get(area) != level and SECRETS.get(area) != level:
        raise ValueError('Zone inconnue')
    return cycle, level, area


def validate_duo(data):
    jack = data.copy()
    session = jack.pop('duo')
    if not isinstance(session, dict) or set(session)-{'friendly_fire'} != {'jenny', 'transitions', 'claims', 'secrets', 'rooms', 'clocks'}:
        raise ValueError('Session duo incomplète')
    if type(session.get('friendly_fire', False)) is not bool:
        raise ValueError('Option de tir allié invalide')
    if any(not isinstance(session[k], list) for k in ('claims', 'secrets', 'rooms', 'clocks')):
        raise ValueError('Inventaire duo invalide')
    transitions = session['transitions']
    if not isinstance(transitions, list) or len(transitions) != 2:
        raise ValueError('Deux parcours requis')
    runs = []
    for name, run, info in zip(('jack', 'jenny'), (jack, session['jenny']), transitions):
        if (not isinstance(run, dict) or 'hotseat' in run or 'duo' in run
                or run.get('character', 'jack') != name or run.get('player') != name.upper()
                or run['difficulty'] != jack['difficulty'] or not isinstance(info, dict)
                or info['state'] not in ('play', 'win', 'travel', 'game_over')
                or info['victory'] not in (None, 'hades', 'zeus') or type(info['crouch_fire']) is not bool):
            raise ValueError('Parcours duo invalide')
        number(run['cycle'], 1, 10**9, integer=True)
        number(info['travel'], 0)
        number(info['duration'], 0)
        number(info['fade'], -1, 1)
        if info['state'] == 'travel' and run['level'] not in (1, 4, 8, 12, 16):
            raise ValueError('Trajet invalide')
        if info['state'] == 'game_over' and run['lives'] != 0:
            raise ValueError('Fin de partie invalide')
        runs.append(validate(run, eliminated=info['state'] == 'game_over', simultaneous=True))
    for cycle, ids in session['claims']:
        number(cycle, 1, 10**9, integer=True)
        indices(ids, 21)
        if 0 in ids:
            raise ValueError('Médaillon invalide')
    claims = dict(session['claims'])
    if any(claims.get(run['cycle']) != run['medallions']['claimed'] for run in runs):
        raise ValueError('Médaillons incohérents')
    for cycle, level, group, ids in session['secrets']:
        room_key(cycle, level, group)
        if group not in SECRETS:
            raise ValueError('Passage inconnu')
        indices(ids, 4 if group == 'secret_hades' else 3)
    for cycle, level, area, t in session['clocks']:
        room_key(cycle, level, area)
        number(t, 0)
    for cycle, level, area, delta in session['rooms']:
        key = room_key(cycle, level, area)
        if key[2] in SAVED_LEVELS:
            class_for_key(area).from_document(delta['boss'])
        else:
            for field in ('taken', 'dead_beetles', 'vases', *ENEMIES):
                indices(delta[field], 100000)
    return dict(runs[0], duo=dict(session, jenny=runs[1]))


def restore_duo(duo, data):
    jack = data.copy()
    session = jack.pop('duo')
    # Older campaigns started without friendly fire.
    duo.friendly_fire = session.get('friendly_fire', False)
    duo.rooms.clear()
    duo.archive = {room_key(c, n, area): delta for c, n, area, delta in session['rooms']}
    duo.clocks = {room_key(c, n, area): t for c, n, area, t in session['clocks']}
    duo.claims = {cycle: set(ids) for cycle, ids in session['claims']}
    duo.secret_claims = {(c, n, group): list(ids) for c, n, group, ids in session['secrets']}
    for p, run, info in zip(duo.players, (jack, session['jenny']), session['transitions']):
        restore(p, run, restore_session=False, eliminated=info['state'] == 'game_over')
        p.boss_ray_touched = p.sobek is not None and p.sobek.ray_touched
        p.state = info['state']
        p.secret_victory = info['victory']
        p.secret_duration = info['duration']
        p.malibu_fade = info['fade']
        p.crouch_fire = info['crouch_fire']
        if p.state == 'travel':
            target = p.level_id//4
            if p.level_id == 1:
                p.world_journey.begin_intro()
            else:
                p.world_journey.begin(target-1, target)
            p.world_journey.elapsed = info['travel']
        elif p.state == 'win':
            p.victory_started = p.time
            p.victory_lives = p.lives
            p.menu.results_boss = bool(p.sobek or p.secret_victory)
            p.prepare_results_labels()
    duo.bind()
    duo.paused = True
