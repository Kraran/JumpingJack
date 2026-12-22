"""Two independent runs, played in alternating turns through shared inputs."""
from jumpingjack.campaign import LAST_LEVEL
import copy


class HotSeat:
    def __init__(self):
        self.active=0
        self.runs=[None,None]
        self.finished=[False,False]
        self.results=[dict(score=0,level=1),dict(score=0,level=1)]
        # Each player's initials, kept after their run ends (None in older saves).
        self.names=[None,None]
        self.characters=['jack','jack']
        self.difficulties=['normal','normal']

    def document(self,game):
        from jumpingjack.savegame import capture
        data=copy.deepcopy(vars(self))
        data['runs'][self.active]=capture(game,session=False)
        return data

    def next_turn(self,game,finished=False):
        from jumpingjack.savegame import capture,restore
        current=self.active
        self.results[current]=dict(score=game.score,level=game.level_id)
        self.finished[current]=finished
        self.runs[current]=None if finished else capture(game,session=False)
        other=1-current
        if self.finished[other]:
            if finished:game.enter_menu('matchover')
            return
        self.active=other
        restore(game,self.runs[other],restore_session=False)
        game.enter_menu('handoff')


def validate(data):
    from jumpingjack.savegame import validate as validate_run,number
    from jumpingjack.high_scores import valid_initials
    if not isinstance(data,dict) or data.keys()-{'names','characters','difficulties'}!={'active','runs','finished','results'}:raise ValueError('Session invalide')
    from jumpingjack.difficulty import MODES
    difficulties=data.get('difficulties',['normal','normal'])
    if not isinstance(difficulties,list) or len(difficulties)!=2 or any(d not in MODES for d in difficulties):
        raise ValueError('Difficultés invalides')
    characters=data.get('characters',['jack','jack'])
    if not isinstance(characters,list) or len(characters)!=2 or any(c not in ('jack','jenny') for c in characters):
        raise ValueError('Personnages invalides')
    names=data.get('names',[None,None])
    if not isinstance(names,list) or len(names)!=2 or any(name is not None and not valid_initials(name) for name in names):
        raise ValueError('Joueurs invalides')
    number(data['active'],0,1,integer=True)
    for key in ('runs','finished','results'):
        if not isinstance(data[key],list) or len(data[key])!=2:raise ValueError('Joueurs invalides')
    for index in range(2):
        done=data['finished'][index]
        if type(done) is not bool:raise ValueError('Joueur invalide')
        run=data['runs'][index]
        if run is None:
            if not done:raise ValueError('Partie absente')
        else:
            if not isinstance(run,dict) or 'hotseat' in run:raise ValueError('Partie imbriquée')
            data['runs'][index]=validate_run(run)
            if run.get('difficulty','normal')!=difficulties[index]:raise ValueError('Difficulté incohérente')
            if run.get('character','jack')!=characters[index]:raise ValueError('Personnage incohérent')
        result=data['results'][index]
        if not isinstance(result,dict) or result.keys()!={'score','level'}:raise ValueError('Résultat invalide')
        number(result['score'],0,10**12,integer=True);number(result['level'],1,LAST_LEVEL,integer=True)
    if data['finished'][data['active']]:raise ValueError('Joueur actif éliminé')
    return data
