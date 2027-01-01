"""Five manual slots and a separate automatic save, with atomic replacement."""
import copy
import json
import math
from jumpingjack.atomic_io import write_text
import hashlib
from jumpingjack.high_scores import valid_initials,valid_run_id
from jumpingjack import greece_levels
from jumpingjack.campaign import CONFIGS,TOWERS,TERRACED,LAST_LEVEL
from jumpingjack.cheat_codes import LEVELS as CHEAT_LEVELS
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from jumpingjack.royal_barrel import create_obstacles,SPARSE_LEVELS

VERSION=1
SLOT_COUNT=5
AUTO_SAVE='auto'
MAX_SAVE_BYTES=512*1024
SKIP={
    'hero':{'contacts','drop_support','ignored_platform','landing_surface','landing_variant'},
    'energy':{'difficulty'}, 'solar':{'effect','impact'}, 'rest':set(),
    'animation':{'solar','rest','hero'},'temple_exit':set(),'hero_death':set(),'resurrection':set(),
    'beetles':{'index','spawns'}, 'vultures':{'index','home'},
    'crocodiles':{'spawn_x','patrol_left','patrol_right','floor_left','floor_right','y','initial_facing'},
    'hoplites':{'spawn_x','patrol_left','patrol_right','floor_left','floor_right','y','initial_facing'},
    'obelisks':{'x','y'},'vases':{'index','center','floor'},
    'scorpions':{'index','spawn','left','right','y'},'laser_bolts':set(),
    'gyrospheres':{'index','home','route','plan_timer','trail'},
    'sharks':{'index','home'},
}
for _kind in ('beetles','vultures','crocodiles','hoplites','scorpions'):SKIP[_kind].add('difficulty')
STATES={
    'hero':{'landing_kind':{'land','land_medium','land_heavy'}},
    'beetles':{'state':{'patrol','chase','return'}},
    'vultures':{'state':{'patrol','warning','dive','pullup','return','death'}},
    'crocodiles':{key:{'patrol','turn','warning','lunge','recover','burn'} for key in ('state','previous_state','turn_next')},
    'hoplites':{key:{'patrol','turn','alert','chase','return','attack','dead'} for key in ('state','previous_state','turn_next')},
    'rest':{'state':{'awake','sitting','seated','rising'}},
    'hero_death':{'kind':{'crocodile','beetle','vulture','scorpion','gyrosphere','shark','lightning','blade','sword','laser','fire','water','water_fall','pit','secret_pit'}},
    'scorpions':{key:{'patrol','turn','charge','recoil','dead'} for key in ('state','previous_state')},
    'gyrospheres':{'state':{'idle','chase','dead'}},
    'sharks':{'state':{'patrol','approach','warning','charge','brake','return','dead'}},
}


def record(obj,kind):
    return {key:copy.deepcopy(value) for key,value in vars(obj).items() if key not in SKIP[kind]}


def platform_key(platform):
    if hasattr(platform,'save_reference'):return dict(platform.save_reference)
    return {key:getattr(platform,key) for key in ('x','y','w','kind')}


def resolve_platform(reference,level_id,platforms):
    if reference is None:return None
    if type(reference) is int:
        # Original saves used list indices, before the final rock and ledge
        # were removed. Resolve against that geometry, then match by identity.
        legacy=platforms
        if level_id==2:
            from jumpingjack.main import Platform
            from jumpingjack import desert_level as desert
            legacy=desert.build(Platform,rocks=desert.ROCKS+(desert.REMOVED_ROCK,),
                                ledges=desert.LEDGES+(desert.REMOVED_LEDGE,))[0]
        number(reference,0,len(legacy)-1,integer=True)
        reference=platform_key(legacy[reference])
    if not isinstance(reference,dict) or reference.keys()!={'x','y','w','kind'}:raise ValueError('Plateforme invalide')
    for key in ('x','y','w'):number(reference[key])
    match=next((p for p in platforms if platform_key(p)==reference),None)
    if match is None:
        from jumpingjack import desert_level as desert
        from jumpingjack.main import Platform
        legacy=desert.build(Platform,rocks=desert.ROCKS+(desert.REMOVED_ROCK,),
                            ledges=desert.LEDGES+(desert.REMOVED_LEDGE,))[0]
        removed=[platform_key(p) for p in legacy if (p.x,p.kind) in
                 ((desert.REMOVED_ROCK[0],'rock'),(desert.REMOVED_LEDGE[0],'stone'))]
        if level_id!=2 or reference not in removed:raise ValueError('Plateforme inconnue')
    return match


def capture(game,session=True):
    if session and getattr(game,'state',None)=='duo':
        from jumpingjack.duo_save import capture_duo
        return capture_duo(game.duo)
    tower=getattr(game,'tower_config',TOWERS.get(game.level_id))
    references={name:next((platform_key(p) for p in game.collision_platforms() if p is getattr(game.hero,name)),None)
                for name in ('drop_support','ignored_platform')}
    data={
        'level':game.level_id,
        'cycle':game.cycle,'difficulty':game.difficulty,
        'tower_layout':tower.LAYOUT_VERSION if tower is not None else 0,'lives':game.lives,'deaths':game.deaths,'elapsed':game.elapsed,
        'run_totals':copy.deepcopy(game.run_totals),'achievements':game.achievements.document(),
        'run_id':game.run_id,
        'cheats':list(game.cheats),
        'time_assisted':game.time_assisted,
        'score':game.score,'level_score':game.level_score,'level_bonus_awarded':game.level_bonus_awarded,
        'between_levels':game.level_bonus_awarded and (game.sobek is None or game.sobek.rewarded),
        'level_stats':copy.deepcopy(game.level_stats),
        'world_totals':copy.deepcopy(game.world_totals),
        'cycle_totals':copy.deepcopy(game.cycle_totals),'cycle_finale':game.cycle_finale,
        'camera':game.cam,'camera_y':game.cam_y,'invuln':game.invuln,'checkpoint':list(game.checkpoint),'check_index':game.check_index,
        'medallions':{'count':game.medallions.count,'claimed':sorted(game.medallions.claimed_levels)},
        'taken':sorted(game.taken),'dead_beetles':sorted(game.dead_beetles),'platform_refs':references,
        **{kind:record(getattr(game,attr),kind) for kind,attr in
           (('hero','hero'),('energy','energy'),('solar','solar'),('rest','rest'),('animation','hero_animation'),('temple_exit','temple_exit'),('hero_death','hero_death'),('resurrection','resurrection'))},
        **{kind:[record(obj,kind) for obj in getattr(game,attr)] for kind,attr in
           (('beetles','beetle_motions'),('vultures','vultures'),('crocodiles','crocodiles'),('hoplites','hoplites'),('obelisks','obelisks'),
            ('scorpions','scorpions'),('gyrospheres','gyrospheres'),('sharks','sharks'),('laser_bolts','laser_bolts'),('vases','vases'))},
    }
    # Deterministic regional props store only changed state. An empty collection
    # is a complete intact world, including in current saves and hot-seat runs.
    if game.level_id in SPARSE_LEVELS:data['vases']=[dict(index=v.index,**record(v,'vases')) for v in game.vases if v.broken]
    if game.timer_offset:data['timer_offset']=game.timer_offset
    if getattr(game,'sobek',None) is not None:data[game.sobek.save_key]=game.sobek.document()
    if getattr(game,'sewer_stage',0):
        data['sewers']={'stage':game.sewer_stage,'collected':list(game.sewer_medals)}
    for key in ('secret_cave','secret_olympus','secret_zeus','secret_hades','secret_crypt','secret_malibu'):
        if getattr(game,key,None) is not None:data[key]=copy.deepcopy(getattr(game,key))
    if getattr(game,'player',None) is not None:data['player']=game.player
    if getattr(game,'character','jack')!='jack':data['character']=game.character
    if session and getattr(game,'hotseat',None) is not None:data['hotseat']=game.hotseat.document(game)
    return data


def number(value,low=-1e9,high=1e9,integer=False):
    if type(value) not in ((int,) if integer else (int,float)) or not math.isfinite(value) or not low<=value<=high:
        raise ValueError('Nombre invalide')


def indices(values,length):
    if not isinstance(values,list) or len(values)!=len(set(values)):raise ValueError('Liste invalide')
    for value in values:number(value,0,length-1,integer=True)


def validate_record(data,obj,kind):
    template=record(obj,kind)
    if not isinstance(data,dict) or data.keys()!=template.keys():raise ValueError('État incomplet')
    for key,default in template.items():
        value=data[key]
        if default is None:
            if value is None:continue
            if key in ('target','tail_root'):
                if not isinstance(value,(list,tuple)) or len(value)!=2:raise ValueError('Position invalide')
                for coordinate in value:number(coordinate)
            else:number(value,0)
        elif type(default) is bool:
            if type(value) is not bool:raise ValueError('Booléen invalide')
        elif isinstance(default,(int,float)):number(value)
        elif isinstance(default,str):
            allowed=STATES.get(kind,{}).get(key)
            if not isinstance(value,str) or len(value)>40 or (allowed and value not in allowed):raise ValueError('Animation invalide')
        else:raise ValueError('Type inconnu')
    for key in ('face','facing','previous_facing','turn_to','initial_facing'):
        if key in data and data[key] not in (-1,1):raise ValueError('Orientation invalide')
    if kind=='vultures':
        if data['dive_angle'] not in (15,30,45,60,75,90):raise ValueError('Angle invalide')
        if data['state']=='dive' and data['target'] is None:raise ValueError('Cible absente')
    if kind=='scorpions':
        for key in ('angle','previous_angle'):number(data[key],0,90)
        number(data['turn_from'],-1,1,integer=True)
        if data['turn_from']==0:raise ValueError('Orientation invalide')


def validate(data, *, parked_malibu=False, eliminated=False, simultaneous=False):
    if not parked_malibu and isinstance(data,dict) and 'duo' in data:
        from jumpingjack.duo_save import validate_duo
        return validate_duo(data)
    if parked_malibu and (not isinstance(data,dict) or data.get('level')!=17
                          or any(not isinstance(k,str) or k.startswith('secret_') for k in data)
                          or 'level_stats' not in data or 'hotseat' in data or 'sewers' in data):
        raise ValueError('État de Malibu invalide')
    session=None
    if isinstance(data,dict) and 'hotseat' in data:
        from jumpingjack.hotseat import validate as validate_session
        data=copy.deepcopy(data)
        session=validate_session(data.pop('hotseat'))
    hades_state=None;hades_active=False
    if isinstance(data,dict) and 'secret_hades' in data:
        from jumpingjack.level_results import empty_cycle_stats
        data=copy.deepcopy(data);hades_state=data.pop('secret_hades')
        if (data.get('level')!=8 or not isinstance(hades_state,dict)
                or set(hades_state)!={'active','stage','collected','banked','parent','return_to','completed'}
                or type(hades_state['active']) is not bool or type(hades_state['completed']) is not bool
                or not isinstance(data.get('secret_olympus'),dict) or not data['secret_olympus'].get('active',False)):
            raise ValueError('Parcours Hadès invalide')
        number(hades_state['stage'],1,4,integer=True);indices(hades_state['collected'],hades_state['stage'])
        bank=hades_state['banked']
        if not isinstance(bank,dict) or set(bank)!=set(empty_cycle_stats()):raise ValueError('Bilan Hadès invalide')
        for key,value in bank.items():number(value,0,10**12,integer=key!='elapsed')
        anchor=hades_state['return_to']
        if not isinstance(anchor,list) or len(anchor)!=2:raise ValueError('Retour Hadès invalide')
        number(anchor[0],0,13200);number(anchor[1],620,620)
        from jumpingjack.secret_olympus_level import FLOORS
        if not any(a+80<=anchor[0]<=b-80 for a,b in FLOORS):raise ValueError('Retour Hadès sans appui')
        hades_active=hades_state['active'];parent=hades_state['parent']
        if hades_active:
            if (not isinstance(parent,dict) or any(k in parent for k in ('secret_hades','hotseat','zeus'))
                    or not isinstance(parent.get('secret_olympus'),dict) or not parent['secret_olympus'].get('active',False)
                    or parent.get('level')!=8 or parent.get('run_id')!=data.get('run_id')
                    or parent.get('cycle',1)!=data.get('cycle',1) or parent.get('between_levels',False)):
                raise ValueError('Parent Hadès invalide')
            hades_state['parent']=validate(parent)
            if hades_state['completed']!=data.get('level_bonus_awarded',False):raise ValueError('Étape Hadès incohérente')
        elif parent is not None or any(bank.values()) or hades_state['stage']!=4 or not hades_state['completed']:
            raise ValueError('Parcours Hadès terminé invalide')
    zeus_state=None
    if isinstance(data,dict) and 'secret_zeus' in data:
        data=copy.deepcopy(data);zeus_state=data.pop('secret_zeus')
        if (data.get('level')!=8 or not isinstance(zeus_state,dict)
                or set(zeus_state)!={'active','parent'} or type(zeus_state['active']) is not bool):
            raise ValueError('Rencontre secrète invalide')
        if not isinstance(data.get('secret_olympus'),dict) or not data['secret_olympus'].get('active',False):
            raise ValueError('Zeus hors Olympe')
        if zeus_state['active']:
            parent=zeus_state['parent']
            if (not isinstance(parent,dict) or any(k in parent for k in ('secret_zeus','zeus','hotseat'))
                    or not isinstance(parent.get('secret_olympus'),dict)
                    or not parent['secret_olympus'].get('active',False)
                    or parent.get('level')!=8 or parent.get('run_id')!=data.get('run_id')
                    or parent.get('cycle',1)!=data.get('cycle',1) or parent.get('between_levels',False)):
                raise ValueError('Retour de Zeus invalide')
            zeus_state['parent']=validate(parent)
        elif zeus_state['parent'] is not None:raise ValueError('Rencontre terminée invalide')
        if ('zeus' in data)!=zeus_state['active']:raise ValueError('État Zeus incohérent')
    elif isinstance(data,dict) and 'zeus' in data:raise ValueError('Retour de Zeus absent')
    secret=None;secret_active=parked_malibu;secret_key=None
    secret_keys=[k for k in ('secret_cave','secret_olympus','secret_crypt','secret_malibu') if isinstance(data,dict) and k in data]
    if len(secret_keys)>1:raise ValueError('Deux excursions secrètes')
    if secret_keys:secret_key=secret_keys[0]
    from jumpingjack import secret_cave_level as cave
    from jumpingjack import secret_olympus_level as olympus
    from jumpingjack import secret_crypt as crypt
    from jumpingjack import malibu_level as malibu
    is_crypt=secret_key=='secret_crypt'
    parent_level,branch={'secret_crypt':(12,crypt),'secret_malibu':(17,malibu),
                         'secret_olympus':(8,olympus)}.get(secret_key,(17,malibu) if parked_malibu else (3,cave))
    if secret_key is not None:
        data=copy.deepcopy(data);secret=data.pop(secret_key)
        from jumpingjack.level_results import empty_cycle_stats
        fields={'active','collected','banked','parent'}
        if is_crypt:fields.update(('taken','defeated'))
        if secret_key=='secret_malibu' and isinstance(secret,dict) and 'beach' in secret:
            fields.add('beach')
        if (data.get('level')!=parent_level or not isinstance(secret,dict)
                or set(secret)!=fields
                or type(secret['active']) is not bool):raise ValueError('Excursion secrète invalide')
        indices(secret['collected'],3)
        if is_crypt:
            indices(secret['taken'],len(crypt.GEMS))
            indices(secret['defeated'],len(crypt.HOPLITES))
        if not isinstance(secret['banked'],dict) or set(secret['banked'])!=set(empty_cycle_stats()):
            raise ValueError('Bilan secret invalide')
        for key,value in secret['banked'].items():number(value,0,10**12,integer=key!='elapsed')
        secret_active=secret['active'];parent=secret['parent']
        if secret_active:
            if ('beach' in secret or not isinstance(parent,dict)
                    or any(k in parent for k in ('secret_cave','secret_olympus','secret_crypt','secret_malibu','hotseat'))):
                raise ValueError('Retour du niveau invalide')
            if is_crypt and 'lohengrin' not in parent:raise ValueError('Retour de la crypte sans boss')
            if (parent.get('level')!=parent_level or parent.get('run_id')!=data.get('run_id')
                    or parent.get('cycle',1)!=data.get('cycle',1) or parent.get('between_levels',False)):
                raise ValueError('Retour du niveau incohérent')
            secret['parent']=validate(parent)
        elif parent is not None:raise ValueError('Excursion terminée invalide')
        elif 'beach' in secret:
            beach=validate(secret['beach'],parked_malibu=True)
            if beach['run_id']!=data.get('run_id') or beach.get('cycle',1)!=data.get('cycle',1):
                raise ValueError('Partie de Malibu incohérente')
            secret['beach']=beach
        elif any(secret['banked'].values()):raise ValueError('Excursion terminée invalide')
    sewers=None
    if isinstance(data,dict) and 'sewers' in data:
        from jumpingjack.sewer_levels import LEVELS as SEWERS
        data=copy.deepcopy(data)
        sewers=data.pop('sewers')
        if data.get('level')!=13 or secret_key is not None or not isinstance(sewers,dict) or set(sewers)!={'stage','collected'}:
            raise ValueError('Égouts invalides')
        number(sewers['stage'],1,4,integer=True)
        indices(sewers['collected'],3 if sewers['stage']>=3 else 0)
        branch=SEWERS[sewers['stage']]
        secret_active=True
    encounter=None;encounter_key=None
    if hades_active:
        from jumpingjack.hades_levels import LEVELS as HADES_LEVELS
        branch=HADES_LEVELS[hades_state['stage']]
    from jumpingjack.boss_encounters import SAVED_LEVELS as BOSS_LEVELS,class_for_key,encounter_keys
    if isinstance(data,dict) and encounter_keys(data):
        data=copy.deepcopy(data)
        keys=encounter_keys(data)
        if len(keys)!=1:raise ValueError('Deux boss actifs')
        encounter_key=keys[0];boss_level=BOSS_LEVELS[encounter_key]
        encounter=class_for_key(encounter_key).from_document(data.pop(encounter_key))
        if data.get('level')!=boss_level:raise ValueError('Arène hors niveau')
    summit=hades_active and hades_state['stage']==4 and not hades_state['completed']
    if encounter_key=='hades':
        if not summit:raise ValueError('Hadès hors de la tour')
    elif encounter is not None and (hades_active or (secret_active and encounter_key!='zeus')):
        raise ValueError('Boss dans une excursion secrète')
    tower_entry=summit and encounter is None
    # Construct lightweight physics models only; never create a display or touch
    # the current game until the whole file has passed validation.
    from jumpingjack.main import Hero,level,HeroAnimator,WORLD,EXIT_MARGIN
    from jumpingjack.beetle import BeetleMotion,SPAWNS
    from jumpingjack.crocodile import Crocodile,create_crocodiles
    from jumpingjack.hoplite import Hoplite,DEATH_TIME as HOPLITE_DEATH_TIME
    from jumpingjack.vulture import Vulture,SPAWNS as VULTURES
    from jumpingjack.obelisk import Obelisk,CHECKPOINT_X
    from jumpingjack.solar import SolarRay
    from jumpingjack.energy import SolarEnergy
    from jumpingjack.rest import RestPose
    from jumpingjack.scorpion import Scorpion,LaserBolt,SPAWNS as SCORPION_SPAWNS
    from jumpingjack.gyrosphere import Gyrosphere,Titan,create_gyrospheres,DEATH_TIME as GYRO_DEATH_TIME
    from jumpingjack.shark import Shark,REARM as SHARK_REARM,spawns as shark_spawns_for
    from jumpingjack import desert_level as desert
    from jumpingjack import temple_level as temple
    from jumpingjack import tower_level as tower
    from jumpingjack.temple_exit import TempleExit,DURATION
    from jumpingjack.hero_death import CrocodileDeath,DURATION as DEATH_DURATION,BEETLE_DURATION,BLADE_DURATION,LASER_LIMIT,FIRE_REACTION,WATER_DURATION,WATER_FALL_DURATION,PIT_DURATION
    from jumpingjack.resurrection import Resurrection,DURATION as RESURRECTION_DURATION,REAPPEAR
    from jumpingjack.vase import Vase,SPAWNS as VASE_SPAWNS,BREAK_TIME
    required={'run_id','cheats','time_assisted','level','lives','deaths','elapsed','camera','invuln','checkpoint','check_index','medallions',
              'taken','dead_beetles','platform_refs','camera_y','tower_layout','run_totals',
              'score','level_score','level_bonus_awarded',*SKIP}
    if isinstance(data,dict):
        if 'time_assisted' not in data:
            data=copy.deepcopy(data);data['time_assisted']=False
        if type(data['time_assisted']) is not bool:raise ValueError('Assistance temporelle invalide')
    if isinstance(data,dict) and 'cheats' not in data:
        data=copy.deepcopy(data);data['cheats']=[]
    if isinstance(data,dict):
        cheats=data['cheats']
        allowed=CHEAT_LEVELS
        if not isinstance(cheats,list) or any(not isinstance(code,str) or code not in allowed for code in cheats) or len(cheats)!=len(set(cheats)):
            raise ValueError('Codes de triche invalides')
    if isinstance(data,dict) and 'run_id' not in data:
        data=copy.deepcopy(data)
        try:data['run_id']=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()[:32]
        except (ValueError,TypeError):raise ValueError('Sauvegarde invalide') from None
    if isinstance(data,dict) and 'hoplites' not in data:
        data=copy.deepcopy(data)
        config=greece_levels.LEVELS.get(data.get('level'))
        data['hoplites']=[record(Hoplite(*spawn),'hoplites') for spawn in getattr(config,'HOPLITES',())]
        # An older Greek slot may resume exactly where a newly added guard
        # spawns. Give that overlap the normal two-second reappearance grace.
        hero=data.get('hero',{})
        if (isinstance(hero,dict) and type(hero.get('x')) in (int,float)
                and type(hero.get('y')) in (int,float) and type(data.get('invuln')) in (int,float)
                and 0<=data['invuln']<=100):
            if any(abs(hero['x']-spawn[0])<80 and abs(hero['y']-spawn[5])<100
                   for spawn in getattr(config,'HOPLITES',())):
                data['invuln']=max(data['invuln'],2.)
    if isinstance(data,dict) and 'gyrospheres' not in data:
        data=copy.deepcopy(data)
        spawns=getattr(cave if secret_active else {2:desert,3:temple,4:tower}.get(data.get('level')),'GYROSPHERES',())
        data['gyrospheres']=[record(Gyrosphere(i,spawns),'gyrospheres') for i in range(len(spawns))]
    elif isinstance(data,dict) and isinstance(data.get('gyrospheres'),list):
        spawns=getattr(cave if secret_active else {2:desert,3:temple,4:tower}.get(data.get('level')),'GYROSPHERES',())
        old_count={2:0,3:0,4:3}.get(data.get('level'))
        if len(data['gyrospheres'])==old_count and len(spawns)>old_count:
            data=copy.deepcopy(data)
            data['gyrospheres'] += [record(Gyrosphere(i,spawns),'gyrospheres') for i in range(old_count,len(spawns))]
    if isinstance(data,dict):
        # Saves written before the robot sharks (Malibu), or before the
        # second-cycle sharks of levels 5 and 8, get the missing ones intact.
        shark_config=branch if secret_active else CONFIGS.get(data.get('level'))
        cycle=data.get('cycle',1) if type(data.get('cycle',1)) is int else 1
        spawns=shark_spawns_for(shark_config,cycle);base=len(shark_spawns_for(shark_config))
        stored=data.get('sharks')
        if stored is None or (isinstance(stored,list) and len(stored)==base<len(spawns)):
            data=copy.deepcopy(data);kept=data.get('sharks') or []
            data['sharks']=kept+[record(Shark(i,spawns),'sharks') for i in range(len(kept),len(spawns))]
        # Older sharks resume in profile, facing their saved direction.
        if isinstance(stored,list):
            for i, shark in enumerate(stored):
                if isinstance(shark,dict) and 'yaw' not in shark and 'previous_yaw' not in shark:
                    if data.get('sharks') is stored:
                        data = dict(data, sharks=stored.copy())
                    facing = shark.get('facing')
                    data['sharks'][i] = dict(shark, yaw=facing, previous_yaw=facing)
    if isinstance(data,dict) and not {'score','level_score','level_bonus_awarded'} & data.keys():
        data=copy.deepcopy(data)
        data.update(score=0,level_score=0,level_bonus_awarded=False)
    if isinstance(data,dict) and 'resurrection' not in data:
        data=copy.deepcopy(data);data['resurrection']=record(Resurrection(),'resurrection')
    if isinstance(data,dict) and 'hero_death' not in data:
        data=copy.deepcopy(data);data['hero_death']=record(CrocodileDeath(),'hero_death')
    if isinstance(data,dict) and isinstance(data.get('hero_death'),dict) and 'kind' not in data['hero_death']:
        data=copy.deepcopy(data);data['hero_death']['kind']='crocodile'
    if isinstance(data,dict) and isinstance(data.get('hero_death'),dict) and 'landed_at' not in data['hero_death']:
        data=copy.deepcopy(data);data['hero_death']['landed_at']=None
    if isinstance(data,dict) and 'run_totals' not in data:
        data=copy.deepcopy(data);data['run_totals']=dict(shards=0,elapsed=0.,deaths=0)
    if isinstance(data,dict) and 'tower_layout' not in data:
        data=copy.deepcopy(data);data['tower_layout']=1 if data.get('level')==4 else 0
    if isinstance(data,dict) and 'camera_y' not in data:
        data=copy.deepcopy(data);data['camera_y']=0.
    if isinstance(data,dict) and 'vases' not in data:
        data=copy.deepcopy(data)
        data['vases']=[record(Vase(i),'vases') for i in range(len(VASE_SPAWNS))] if data.get('level')==3 else []
    if isinstance(data,dict) and 'temple_exit' not in data:
        data=copy.deepcopy(data);data['temple_exit']=record(TempleExit(),'temple_exit')
    optional={'timer_offset','difficulty','cycle','between_levels','level_stats','world_totals','cycle_totals','cycle_finale','player','character','achievements'}
    if isinstance(data,dict) and data.keys()-optional==required-{'scorpions','laser_bolts'}:
        data=copy.deepcopy(data)
        data['scorpions']=[record(Scorpion(i),'scorpions') for i in range(len(SCORPION_SPAWNS))] if data['level']==3 else []
        data['laser_bolts']=[]
    if not isinstance(data,dict) or data.keys()-optional!=required:raise ValueError('Sauvegarde incomplète')
    from jumpingjack.difficulty import MODES
    if data.get('difficulty','normal') not in MODES:raise ValueError('Difficulté invalide')
    if data.get('character','jack') not in ('jack','jenny'):raise ValueError('Personnage invalide')
    if 'achievements' in data:
        from jumpingjack.achievements import Achievements
        Achievements.from_run(data)
    if 'cycle_finale' in data and type(data['cycle_finale']) is not bool:raise ValueError('Fin de cycle invalide')
    if 'player' in data and not valid_initials(data['player']):raise ValueError('Nom invalide')
    if 'cycle_totals' in data:
        from jumpingjack.level_results import empty_cycle_stats
        totals=data['cycle_totals']
        if not isinstance(totals,dict) or set(totals)!=set(empty_cycle_stats()):raise ValueError('Bilan du cycle invalide')
        for key,value in totals.items():number(value,0,10**12,integer=key!='elapsed')
    if 'world_totals' in data:
        from jumpingjack.level_results import empty_world_stats
        totals=data['world_totals']
        if not isinstance(totals,dict) or set(totals)!=set(empty_world_stats()):raise ValueError('Bilan du monde invalide')
        for key,value in totals.items():number(value,0,10**12,integer=key!='elapsed')
    if 'between_levels' in data:
        if type(data['between_levels']) is not bool:raise ValueError('Fin de niveau invalide')
    if 'level_stats' in data:
        from jumpingjack.level_results import STAT_KEYS
        stats=data['level_stats']
        if not isinstance(stats,dict) or set(stats)!=set(STAT_KEYS):raise ValueError('Bilan invalide')
        for value in stats.values():number(value,0,10**9,integer=True)
    number(data.get('cycle',1),1,integer=True)
    if not valid_run_id(data['run_id']):raise ValueError('Identifiant de partie invalide')
    # The first pottery revision had four ground vases. Preserve their state
    # and add the three later platform vases without invalidating those slots.
    if data['level']==3 and isinstance(data['vases'],list) and len(data['vases'])==4:
        data=copy.deepcopy(data)
        data['vases'] += [record(Vase(i),'vases') for i in range(4,len(VASE_SPAWNS))]
    number(data['level'],1,LAST_LEVEL,integer=True);level_id=data['level']
    if sewers is not None:
        tower_config=branch if branch.vertical else None
    else:
        tower_config=branch if hades_active and hades_state['stage']==4 else None if hades_active or (is_crypt and secret_active) else TOWERS.get(level_id)
    number(data['tower_layout'],1 if tower_config is not None else 0,tower_config.LAYOUT_VERSION if tower_config is not None else 0,integer=True)
    if level_id==4 and data['tower_layout']<tower.LAYOUT_VERSION:
        data=copy.deepcopy(data)
        if not isinstance(data['hero'],dict):raise ValueError('Héros invalide')
        old_guards=data['scorpions'];old_pots=data['vases']
        if not isinstance(old_guards,list) or len(old_guards) not in (0,3):raise ValueError('Scorpions incomplets')
        if not isinstance(old_pots,list) or len(old_pots) not in (0,len(tower.VASES)):raise ValueError('Vases incomplets')
        for i,value in enumerate(old_guards):validate_record(value,Scorpion(i,tower.SCORPIONS),'scorpions')
        for i,value in enumerate(old_pots):validate_record(value,Vase(i,tower.VASES),'vases')
        old_rows=100 if not old_pots else 95
        indices(data['taken'],205 if old_rows==100 else 237)
        rows={min(len(tower.LEDGES)-1,(index//2)*len(tower.LEDGES)//old_rows)
              for index in data['taken'] if index<old_rows*2}
        branches={(index-old_rows*2-5)//2 for index in data['taken'] if index>=old_rows*2+5}
        base=any(old_rows*2<=index<old_rows*2+3 for index in data['taken'])
        summit=any(old_rows*2+3<=index<old_rows*2+5 for index in data['taken'])
        data['taken']=[i for i,(kind,row,slot,gx,gy) in enumerate(tower.GEM_SITES)
                       if kind=='route' and row in rows or kind=='branch' and row in branches
                       or kind=='base' and base or kind=='summit' and summit]
        data['tower_layout']=tower.LAYOUT_VERSION
        old_y=data['hero'].get('y',tower.BASE_Y);number(old_y,-2000,tower.HEIGHT+1000)
        support=next(((x,y,w) for x,y,w in reversed(tower.LEDGES) if y>=old_y),None)
        x,y=(support[0]+support[2]/2,support[1]) if support else tower.START
        hero=Hero(x,y);hero.grounded=True
        data['hero']=record(hero,'hero');data['animation']=record(HeroAnimator(),'animation')
        data['solar']=record(SolarRay(),'solar');data['rest']=record(RestPose(),'rest')
        data['platform_refs']={'drop_support':None,'ignored_platform':None}
        data['camera_y']=tower.camera_target(y)
        number(data['check_index'],0,2,integer=True)
        data['checkpoint']=list(tower.START if data['check_index']==0 else
                                (tower.CHECKPOINTS[data['check_index']-1][0]-60,tower.CHECKPOINTS[data['check_index']-1][1]))
        data['scorpions']=[record(Scorpion(i,tower.SCORPIONS),'scorpions') for i in range(3)]
        data['vases']=[record(Vase(i,tower.VASES),'vases') for i in range(len(tower.VASES))]
        for i,value in enumerate(old_guards):
            if not value['alive']:data['scorpions'][i].update(alive=False,state='dead',previous_state='dead',death_timer=2.,previous_death_timer=2.)
        for i,value in enumerate(old_pots):
            if value['broken']:data['vases'][i].update(broken=True,age=BREAK_TIME,previous_age=BREAK_TIME)
        data['beetles']=[record(BeetleMotion(i,spawns=tower.BEETLES),'beetles') for i in range(len(tower.BEETLES))]
    if not isinstance(data['hero_death'],dict):raise ValueError('Mort invalide')
    number(data['lives'],0 if eliminated or data['hero_death'].get('active') is True else 1,99,integer=True);number(data['deaths'],0,100000,integer=True)
    number(data['elapsed'],0);number(data['invuln'],0,100)
    number(data.get('timer_offset',0),0,data['elapsed'])
    number(data['score'],0,10**12,integer=True)
    number(data['level_score'],0,data['score'],integer=True)
    if type(data['level_bonus_awarded']) is not bool:raise ValueError('Bonus invalide')
    if data.get('cycle_finale',False) and (data['level']!=20 or encounter_key!='pyroclaste' or not data['level_bonus_awarded']):
        raise ValueError('Cycle non terminé')
    if data.get('between_levels',False) and (not data['level_bonus_awarded'] or data['lives']<1):raise ValueError('Niveau non terminé')
    totals=data['run_totals']
    if not isinstance(totals,dict) or totals.keys()!={'shards','elapsed','deaths'}:raise ValueError('Bilan invalide')
    number(totals['shards'],0,100000,integer=True);number(totals['deaths'],0,100000,integer=True)
    number(totals['elapsed'],0)
    config=branch if secret_active else CONFIGS.get(level_id)
    height=getattr(config,'HEIGHT',720)
    length=config.LENGTH if config else WORLD
    number(data['camera'],0,0 if tower_config is not None else length)
    number(data['camera_y'],-240 if level_id in TERRACED and not hades_active else 0,height-720 if tower_config is not None else 0)
    if secret_active:
        from jumpingjack.main import Platform
        platforms,gems=branch.build(Platform)
    else:platforms,gems=level(level_id)
    if secret is not None and not secret_active:
        from jumpingjack.main import Platform
        if secret_key=='secret_cave':platforms.append(cave.entry_cover(Platform))
        elif secret_key=='secret_olympus':platforms=olympus.seal_platforms(platforms)
    homes=config.BEETLES if config else SPAWNS
    birds=config.VULTURES if config else VULTURES
    gyros = create_gyrospheres(config)
    if isinstance(data['gyrospheres'],list):
        stored = data['gyrospheres']
        if sewers and sewers['stage']==4 and len(stored)==2:
            data['gyrospheres'] = stored + [record(gyros[-1],'gyrospheres')]
        for i,(orb,model) in enumerate(zip(stored,gyros)):
            if not isinstance(model,Titan) or not isinstance(orb,dict) or 'yaw' in orb:
                continue
            # A saved small sphere may be too close to a wall for the new hull.
            validate_record(orb,Gyrosphere(i,config.GYROSPHERES),'gyrospheres')
            migrated = record(model,'gyrospheres')
            migrated.update(orb)
            if orb['alive'] and any(p.rect.inflate(78,78).collidepoint(orb['x'],orb['y']) for p in platforms):
                migrated.update(x=model.x,px=model.x,y=model.y,py=model.y,vx=0.,vy=0.)
            data = dict(data,gyrospheres=data['gyrospheres'].copy())
            data['gyrospheres'][i] = migrated
    shark_spawns=shark_spawns_for(config,data.get('cycle',1))
    models={'hero':Hero(),'energy':SolarEnergy(),'solar':SolarRay(),'rest':RestPose(),'animation':HeroAnimator(),'temple_exit':TempleExit(),'hero_death':CrocodileDeath(),'resurrection':Resurrection(),
            'beetles':[BeetleMotion(i,spawns=homes) for i in range(len(homes))],
            'vultures':[Vulture(i,birds) for i in range(len(birds))],
            'gyrospheres':gyros,
            'sharks':[Shark(i,shark_spawns) for i in range(len(shark_spawns))],
            'crocodiles':[Crocodile(*spawn) for spawn in config.CROCODILES] if config else create_crocodiles(),
            'hoplites':[Hoplite(*spawn) for spawn in getattr(config,'HOPLITES',())],
            'obelisks':([Obelisk(x,y) for x,y in config.CHECKPOINTS] if level_id>=4 else
                        [Obelisk(x) for x in (config.CHECKPOINTS if config else (CHECKPOINT_X,))]),
            'scorpions':([Scorpion(i,branch.SCORPIONS) for i in range(len(branch.SCORPIONS))] if secret_active else
                         [Scorpion(i,tower.SCORPIONS) for i in range(3)] if level_id==4 else
                         [Scorpion(i) for i in range(len(SCORPION_SPAWNS))] if level_id==3 else
                         [Scorpion(i,config.SCORPIONS) for i in range(len(config.SCORPIONS))] if level_id>=5 else []),
            'vases':create_obstacles(level_id,config)}
    for kind,model in models.items():
        if isinstance(model,list):
            values=data[kind]
            if kind=='vases' and level_id in SPARSE_LEVELS:
                if not isinstance(values,list):raise ValueError('Tonnelets invalides')
                seen=set()
                for value in values:
                    if not isinstance(value,dict):raise ValueError('Tonnelet invalide')
                    index=value.get('index');number(index,0,len(model)-1,integer=True)
                    if index in seen:raise ValueError('Tonnelet en double')
                    seen.add(index);validate_record({k:v for k,v in value.items() if k!='index'},model[index],kind)
                    if not value['broken']:raise ValueError('État de tonnelet inutile')
                continue
            if not isinstance(values,list) or len(values)!=len(model):raise ValueError('Ennemis incomplets')
            for value,obj in zip(values,model):validate_record(value,obj,kind)
        else:validate_record(data[kind],model,kind)
    revival=data['resurrection']
    number(revival['elapsed'],0,RESURRECTION_DURATION);number(revival['previous_elapsed'],0,revival['elapsed'])
    number(revival['life_index'],0,5,integer=True)
    if revival['active']:
        if data['hero_death']['active'] or data['lives']<1 or data['deaths']<1:raise ValueError('Résurrection invalide')
        if revival['spawned']!=(revival['elapsed']>=REAPPEAR-1e-9):raise ValueError('Résurrection incohérente')
    death=data['hero_death']
    electrical=death['kind'] in ('beetle','vulture','scorpion','gyrosphere','shark','lightning')
    if death['kind']=='lightning' and encounter_key!='zeus':raise ValueError('Foudre hors du combat de Zeus')
    number(death['elapsed'],0,PIT_DURATION if death['kind'] in ('pit','secret_pit') else WATER_DURATION if death['kind']=='water' else WATER_FALL_DURATION if death['kind']=='water_fall' else LASER_LIMIT if death['kind'] in ('laser','fire','sword') else BLADE_DURATION if death['kind']=='blade' else BEETLE_DURATION if electrical else DEATH_DURATION)
    number(death['previous_elapsed'],0,death['elapsed'])
    for key in ('facing','source_face','hero_face'):
        if death[key] not in (-1,1):raise ValueError('Orientation de mort invalide')
    for key in ('x','hero_x'):number(death[key],-100,length+EXIT_MARGIN+100)
    for key in ('y','hero_y'):number(death[key],-2000,15000)
    if death['landed_at'] is not None:
        number(death['landed_at'],FIRE_REACTION if death['kind']=='fire' else .28,death['elapsed'])
        if death['kind'] not in ('laser','fire','sword'):raise ValueError('Atterrissage de mort invalide')
    if death['kind'] in ('water','water_fall'):
        if level_id!=2 or not desert.RIVER[0]<=death['x']<=desert.RIVER[1] or death['y']!=desert.WATER_Y:raise ValueError('Noyade invalide')
    if death['kind']=='secret_pit' and (level_id!=3 or secret is not None or not cave.ENTRY[0]<death['hero_x']<cave.ENTRY[1]):
        raise ValueError('Entrée secrète invalide')
    maximum=(0 if death['kind'] in ('blade','laser','lightning','fire','water','water_fall','pit','secret_pit') else len(models['beetles'])-1 if death['kind']=='beetle' else
             len(models['vultures'])-1 if death['kind']=='vulture' else
             len(models['scorpions'])-1 if death['kind']=='scorpion' else
             len(models['gyrospheres'])-1 if death['kind']=='gyrosphere' else
             len(models['sharks'])-1 if death['kind']=='shark' else 2)
    if death['kind']=='sword':maximum=0 if encounter is not None and encounter.minion_kind=='hoplites' else len(models['hoplites'])-1
    if death['kind']=='crocodile' and sewers is not None:maximum=len(models['crocodiles'])-1
    if death['kind']=='vulture' and encounter is not None and encounter.save_key=='lohengrin':maximum=0
    if death['kind']=='scorpion' and encounter is not None and encounter.save_key=='pyroclaste':
        from jumpingjack.pyroclaste import MAX_SCORPIONS
        maximum=MAX_SCORPIONS-1
    if death['kind']=='gyrosphere' and encounter is not None and encounter.save_key=='m16':
        from jumpingjack.m16 import BODY_SOURCE
        maximum=BODY_SOURCE
    number(death['index'],0,maximum,integer=True)
    if death['active'] and data['lives']==0 and data['deaths']==0:raise ValueError('Mort invalide')
    # In a live shared room the other player can kill the attacker during the animation.
    if death['active'] and not simultaneous:
        if death['kind']=='beetle':
            indices(data['dead_beetles'],len(homes))
            if death['index'] in data['dead_beetles']:raise ValueError('Scarabée invalide')
        elif death['kind']=='vulture':
            if encounter is not None and encounter.save_key=='lohengrin':
                if encounter.vulture is None or not encounter.vulture.alive:raise ValueError('Invocation aérienne invalide')
            elif not data['vultures'][death['index']]['alive']:raise ValueError('Vautour invalide')
        elif death['kind']=='scorpion':
            if encounter is not None and encounter.save_key=='pyroclaste':
                enemy=encounter.scorpions[death['index']]
                if enemy is None or not enemy.alive:raise ValueError('Scorpion invoqué invalide')
            elif not data['scorpions'][death['index']]['alive']:raise ValueError('Scorpion invalide')
        elif death['kind']=='gyrosphere':
            if encounter is not None and encounter.save_key=='m16':
                from jumpingjack.m16 import BODY_SOURCE
                if death['index']!=BODY_SOURCE:
                    gyro=encounter.gyros[death['index']]
                    if gyro is None or not gyro.alive:raise ValueError('Gyrosphère invoquée invalide')
            elif not data['gyrospheres'][death['index']]['alive']:raise ValueError('Gyrosphère invalide')
        elif death['kind']=='shark':
            if not data['sharks'] or not data['sharks'][death['index']]['alive']:raise ValueError('Requin invalide')
        elif death['kind']=='sword':
            if encounter is not None and encounter.minion_kind=='hoplites':
                if encounter.minion is None or not encounter.minion.alive:raise ValueError('Invocation invalide')
            elif not data['hoplites'][death['index']]['alive']:raise ValueError('Hoplite invalide')
        elif death['kind']=='crocodile':
            if encounter is not None:
                if death['index']!=0 or encounter.minion is None or not encounter.minion.alive:raise ValueError('Invocation invalide')
            elif death['index']>=len(models['crocodiles']) or not data['crocodiles'][death['index']]['alive']:raise ValueError('Crocodile invalide')
    for vase in data['vases']:
        for key in ('age','previous_age'):number(vase[key],0,BREAK_TIME)
    for guard,spawn in zip(data['hoplites'],getattr(config,'HOPLITES',())):
        for key in ('x','px'):number(guard[key],spawn[3]+32,spawn[4]-32)
        for key in ('death_timer','previous_death_timer'):number(guard[key],0,HOPLITE_DEATH_TIME)
        number(guard['timer'],0);number(guard['previous_timer'],0)
        number(guard['lost'],0);number(guard['distance'],0);number(guard['previous_distance'],0)
        if guard['alive']!=(guard['state']!='dead'):raise ValueError('Hoplite incohérent')
    for orb,model in zip(data['gyrospheres'],gyros):
        for key in ('x','px'):number(orb[key],50 if tower_config is not None else -100,1230 if tower_config is not None else length+100)
        for key in ('y','py'):number(orb[key],-100,height+100 if tower_config is not None else 900)
        for key in ('vx','vy'):number(orb[key],-model.speed,model.speed)
        if isinstance(model,Titan):
            for key in ('yaw','previous_yaw'):number(orb[key],-1.12,1.12)
            for key in ('pitch','previous_pitch'):number(orb[key],-.12,.32)
        for key in ('death_timer','previous_death_timer'):number(orb[key],0,GYRO_DEATH_TIME)
        if orb['facing'] not in (-1,1):raise ValueError('Orientation de gyrosphère invalide')
        if orb['previous_death_timer']>orb['death_timer']:raise ValueError('Explosion de gyrosphère invalide')
        if orb['alive']!=(orb['state']!='dead'):raise ValueError('Gyrosphère incohérente')
    for shark in data['sharks']:
        for key in ('x','px'):number(shark[key],-400,length+400)
        for key in ('y','py','lane'):number(shark[key],-400,1400)
        for key in ('vx','vy'):number(shark[key],-1000,1000)
        for key in ('tilt','previous_tilt'):number(shark[key],-30,30)
        for key in ('yaw','previous_yaw'):number(shark[key],-1,1)
        number(shark['goal_x'],-1000,length+1000)
        for key in ('timer','previous_timer'):number(shark[key],0)
        if shark['previous_timer']>shark['timer']:raise ValueError('Requin incohérent')
        number(shark['cooldown'],0,SHARK_REARM);number(shark['attacks'],0,10**6,integer=True)
        if shark['alive']!=(shark['state']!='dead'):raise ValueError('Requin incohérent')
    ending=data['temple_exit']
    from jumpingjack.castle_exit import DURATION as CASTLE_DURATION
    ending_duration=CASTLE_DURATION if level_id in (10,14) else DURATION
    for key in ('elapsed','previous_elapsed'):number(ending[key],0,ending_duration)
    number(ending['start_x'],0,14600);number(ending['start_y'],-2000,1000)
    if ending['active'] and not tower_entry and level_id not in (3,10,14):raise ValueError('Entrée invalide')
    bolts=data['laser_bolts']
    if not isinstance(bolts,list) or len(bolts)>64 or (not models['scorpions'] and bolts):raise ValueError('Projectiles invalides')
    for bolt in bolts:
        validate_record(bolt,LaserBolt(0.,0.,1.,0.),'laser_bolts')
        number(bolt['age'],0,2.5);number(bolt['vy'],-2000,0)
        number(math.hypot(bolt['vx'],bolt['vy']),1,2000)
    for key in ('state','landing_clip'):
        allowed={'land','land_medium','land_heavy'}
        if key=='state':allowed|={'idle','run','rise','apex','fall','float','rest','drop','crouch','solar_ground','solar_air','solar_crouch'}
        if data['animation'][key] not in allowed:raise ValueError('Animation inconnue')
    for key in ('rise','previous_rise','turn','previous_turn'):number(data['animation'][key],0,1)
    number(data['hero']['x'],-100,length+EXIT_MARGIN+100)
    falling_death=(death['active'] or revival['active'] and not revival['spawned']) and (electrical or death['kind'] in ('blade','sword','laser','fire','pit','secret_pit'))
    number(data['hero']['y'],-2000,(height if tower_config is not None else 0)+(2000 if falling_death else 1000))
    number(data['energy']['value'],0,100)
    for key in ('crouch','previous_crouch'):number(data['hero'][key],0,1)
    number(data['rest']['progress'],0,1);number(data['rest']['previous_progress'],0,1)
    indices(data['taken'],len(gems));indices(data['dead_beetles'],len(homes))
    medals=data['medallions']
    if not isinstance(medals,dict) or medals.keys()!={'count','claimed'}:raise ValueError('Inventaire invalide')
    number(medals['count'],0,3,integer=True);indices(medals['claimed'],LAST_LEVEL+1)
    if 0 in medals['claimed']:raise ValueError('Niveau invalide')
    number(data['check_index'],0,len(models['obelisks']),integer=True)
    checkpoint=data['checkpoint']
    if not isinstance(checkpoint,(list,tuple)) or len(checkpoint)!=2:raise ValueError('Reprise invalide')
    number(checkpoint[0],0,length);number(checkpoint[1],-2000,height+200 if tower_config is not None else 720)
    refs=data['platform_refs']
    if not isinstance(refs,dict) or refs.keys()!={'drop_support','ignored_platform'}:raise ValueError('Plateforme invalide')
    if encounter is not None:
        from jumpingjack.main import Platform
        platforms=encounter.arena_platforms(Platform)
    for reference in refs.values():resolve_platform(reference,level_id,platforms)
    if secret_active and ((data['temple_exit']['active'] and not tower_entry) or (not hades_active and sewers is None and (data['level_bonus_awarded'] or data.get('between_levels',False)))):
        raise ValueError('Fin de niveau dans une excursion secrète')
    if sewers is not None:data['sewers']=sewers
    if secret is not None:data[secret_key]=secret
    if zeus_state is not None:data['secret_zeus']=zeus_state
    if hades_state is not None:data['secret_hades']=hades_state
    if encounter is not None:data[encounter_key]=encounter.document()
    if session is not None:
        if session['runs'][session['active']]!=data:raise ValueError('Partie active incohérente')
        data['hotseat']=session
    return data


def restore(game,data,restore_session=True,*,keep_achievements=False,eliminated=False):
    from jumpingjack.scorpion import LaserBolt
    data=validate(data,eliminated=eliminated,simultaneous=getattr(game,'duo_player',False))
    if restore_session and 'duo' in data:
        from jumpingjack.duo import Duo
        game.duo=Duo.from_save(game,data)
        game.state='duo'
        game.sync_menu_music()
        return
    if restore_session:
        from jumpingjack.hotseat import HotSeat
        game.hotseat=None
        if 'hotseat' in data:
            game.hotseat=HotSeat();vars(game.hotseat).update(copy.deepcopy(data['hotseat']))
            for run in game.hotseat.runs:
                if run is None:continue
                if run['time_assisted']:game.assisted_runs.add(run['run_id'])
                if run['run_id'] in game.assisted_runs:run['time_assisted']=True
    game.energy.difficulty=data.get('difficulty','normal')
    game.character=data.get('character','jack')
    if not keep_achievements:
        from jumpingjack.achievements import Achievements
        game.achievements=Achievements.from_run(data)
    game.cycle=data.get('cycle',1)
    game.start_level(data['level'])
    if 'sewers' in data:
        game.sewer_stage=data['sewers']['stage']
        game.sewer_medals=list(data['sewers']['collected'])
        game.reset()
    for key in ('secret_cave','secret_olympus','secret_crypt','secret_malibu'):
        if key not in data:continue
        setattr(game,key,copy.deepcopy(data[key]))
        if data[key]['active']:game.reset()
        elif key=='secret_cave':game.seal_secret_entry()
        elif key=='secret_olympus':game.seal_olympus_entry()
    if 'secret_zeus' in data:game.secret_zeus=copy.deepcopy(data['secret_zeus'])
    if 'secret_hades' in data:
        game.secret_hades=copy.deepcopy(data['secret_hades'])
        if game.secret_hades['active']:game.reset()
    from jumpingjack.boss_encounters import class_for_key,encounter_keys
    if encounter_keys(data):
        from jumpingjack.main import Platform
        key=encounter_keys(data)[0]
        game.sobek=class_for_key(key).from_document(data[key]);game.sobek_platforms=game.sobek.arena_platforms(Platform)
    game.run_id=data['run_id'];game.run_score_handled=False;game.player=data.get('player')
    game.time_assisted=data['time_assisted'] or game.run_id in game.assisted_runs
    if game.time_assisted:game.assisted_runs.add(game.run_id)
    game.cheats=list(data['cheats'])
    for kind,attr in (('hero','hero'),('energy','energy'),('solar','solar'),('rest','rest'),('animation','hero_animation'),('temple_exit','temple_exit'),('hero_death','hero_death'),('resurrection','resurrection')):
        vars(getattr(game,attr)).update(copy.deepcopy(data[kind]))
    for kind,attr in (('beetles','beetle_motions'),('vultures','vultures'),('crocodiles','crocodiles'),('hoplites','hoplites'),('obelisks','obelisks'),('scorpions','scorpions'),('gyrospheres','gyrospheres'),('sharks','sharks'),('vases','vases')):
        if kind=='vases' and game.level_id in SPARSE_LEVELS:
            for values in data[kind]:vars(game.vases[values['index']]).update(copy.deepcopy(values))
            continue
        for obj,values in zip(getattr(game,attr),data[kind]):vars(obj).update(copy.deepcopy(values))
    game.laser_bolts=[LaserBolt(**values) for values in data['laser_bolts']]
    for name,reference in data['platform_refs'].items():
        setattr(game.hero,name,resolve_platform(reference,data['level'],game.collision_platforms()))
    if data['platform_refs']['drop_support'] is not None and game.hero.drop_support is None:
        game.hero.drop_elapsed=None;game.hero.drop_jump_latched=False;game.hero.grounded=False
    game.hero_animation.hero=game.hero;game.hero_animation.solar=game.solar;game.hero_animation.rest=game.rest
    game.timer_offset=data.get('timer_offset',0.)
    game.lives=data['lives'];game.deaths=data['deaths'];game.elapsed=game.previous_elapsed=data['elapsed']
    game.run_totals=copy.deepcopy(data['run_totals'])
    from jumpingjack.level_results import empty_world_stats
    game.world_totals=copy.deepcopy(data.get('world_totals',empty_world_stats()))
    from jumpingjack.level_results import empty_cycle_stats
    game.cycle_totals=copy.deepcopy(data.get('cycle_totals',empty_cycle_stats()))
    game.cycle_finale=data.get('cycle_finale',False);game.menu.results_cycle=game.cycle_finale
    game.score=data['score'];game.level_score=data['level_score'];game.level_bonus_awarded=data['level_bonus_awarded']
    game.cam=game.prev_cam=data['camera'];game.cam_y=game.prev_cam_y=data['camera_y'];game.invuln=data['invuln']
    game.checkpoint=tuple(data['checkpoint']);game.check_index=data['check_index']
    game.medallions.count=data['medallions']['count'];game.medallions.claimed_levels=set(data['medallions']['claimed'])
    game.taken=set(data['taken']);game.dead_beetles=set(data['dead_beetles'])
    if 'level_stats' in data:game.level_stats=copy.deepcopy(data['level_stats'])
    else:
        # Existing slots keep their progress; reconstruct counters already represented in them.
        game.level_stats.update(shards=len(game.taken),medallions=int(game.level_id in game.medallions.claimed_levels),
                                kills=len(game.dead_beetles)+sum(not enemy.alive for enemies in
                                    (game.vultures,game.crocodiles,game.hoplites,game.scorpions,game.gyrospheres,game.sharks) for enemy in enemies),
                                props=sum(v.broken for v in game.vases))


@dataclass
class Slot:
    status:str='empty'
    timestamp:str=''
    data:dict|None=None


class SaveSlots:
    def __init__(self,directory=None):
        self.directory=Path(directory) if directory is not None else None
        self.memory={}

    def path(self,index):
        if index==AUTO_SAVE:return self.directory/'autosave.json' if self.directory else None
        if type(index) is not int or not 0<=index<SLOT_COUNT:raise ValueError('Emplacement invalide')
        return self.directory/f'slot-{index+1}.json' if self.directory else None

    def read(self,index):
        path=self.path(index)
        try:
            if path:
                if path.stat().st_size>MAX_SAVE_BYTES:raise ValueError('Fichier trop volumineux')
                document=json.loads(path.read_text(encoding='utf-8'))
            else:
                if index not in self.memory:return Slot()
                document=copy.deepcopy(self.memory[index])
            if not isinstance(document,dict):raise ValueError('Format invalide')
            if type(document.get('version')) is not int or document['version']!=VERSION:return Slot('incompatible')
            stamp=document['saved_at'];date=datetime.fromisoformat(stamp)
            if date.tzinfo is None:raise ValueError('Date invalide')
            return Slot('ready',stamp,validate(document['game']))
        except FileNotFoundError:return Slot()
        except (OSError,ValueError,TypeError,KeyError,OverflowError,RecursionError):return Slot('corrupt')

    def list(self):return [self.read(index) for index in range(SLOT_COUNT)]

    def write(self,index,data):
        path=self.path(index);validate(data)
        document={'version':VERSION,'saved_at':datetime.now().astimezone().isoformat(timespec='seconds'),'game':data}
        encoded=json.dumps(document,ensure_ascii=False,allow_nan=False,indent=None if index==AUTO_SAVE or 'duo' in data else 2)+'\n'
        if len(encoded.encode('utf-8'))>MAX_SAVE_BYTES:raise ValueError('Fichier trop volumineux')
        if path is None:self.memory[index]=json.loads(encoded);return
        write_text(path,encoded)
