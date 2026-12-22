"""Art grouped by world: what each world loads, and nothing that another world uses.

A world's lot holds the scenery, boss, guards, breakable props and secret area
of its four levels. Everything used by two worlds or more (hero, deaths,
shared enemies, HUD, menus, sounds) stays in the shared core built by
Game.__init__. Game.load_world(key) creates a lot's attributes on the game;
reading one of them before its lot is loaded loads it (AssetLoading.__getattr__).

Order inside a lot matters: some art is built from art loaded just before it.
"""
from dataclasses import dataclass
import json
from jumpingjack.campaign import LAST_LEVEL


@dataclass(frozen=True)
class World:
    key:str
    levels:range
    # Attributes this world creates on the game, in loading order.
    attributes:tuple
    # Loading screen label shown while the lot is prepared.
    label:str


WORLDS=(
    World('egypt',range(1,5),
          ('egypt_scenery','desert_art','temple_art','secret_cave_art','secret_entry_art','tower_art',
           'vase_sprites'),
          'Préparation : Gizeh…'),
    World('greece',range(5,9),
          ('greece_art','secret_olympus_art','hades_art','ares_art','zeus_art','hades_boss_art','hoplite_sprites',
           'amphora_sprites','reliquary_sprites'),
          'Préparation : Athènes…'),
    World('bavaria',range(9,13),
          ('bavaria_art','crypt_art','lohengrin_art','knight_sprites','barrel_sprites'),
          'Préparation : Neuschwanstein…'),
    World('new_york',range(13,17),
          ('new_york_art','sewer_art','m16_art','city_guard_sprites','press_sprites','tank_sprites'),
          'Préparation : New York…'),
    World('hollywood',range(17,LAST_LEVEL+1),
          ('hollywood_art','malibu_art','pyroclaste_art','film_guard_sprites','bin_sprites'),
          'Préparation : Hollywood…'))
BY_KEY={world.key:world for world in WORLDS}
ORDER=tuple(world.key for world in WORLDS)
ATTRIBUTE_WORLD={name:world.key for world in WORLDS for name in world.attributes}


def world_for_level(level_id):
    """The world of a campaign level; its secret area belongs to it too."""
    for world in WORLDS:
        if level_id in world.levels:return world.key
    raise ValueError(f'level {level_id} belongs to no world')


def load(game,key,assets):
    """Build the lot of world key; return {attribute: value} in loading order."""
    return dict(steps(game,key,assets))


def steps(game,key,assets):
    """Yield (attribute, value) one at a time, so a loader can pause between them."""
    return LOADERS[key](game,assets)


def _egypt(game,assets):
    from jumpingjack.desert_art import DesertArt
    from jumpingjack.egypt_scenery import EgyptScenery
    from jumpingjack.secret_cave_art import SecretCaveArt
    from jumpingjack.secret_entry_art import SecretEntryArt
    from jumpingjack.temple_art import TempleArt
    from jumpingjack.tower_art import TowerArt
    from jumpingjack.vase import VaseSprites
    yield 'egypt_scenery',EgyptScenery(assets,game.background_layers)
    yield 'desert_art',DesertArt.load(assets)
    temple=TempleArt.load(assets);yield 'temple_art',temple
    cave=SecretCaveArt.load(assets,temple.gate);yield 'secret_cave_art',cave
    yield 'secret_entry_art',SecretEntryArt(cave.ground)
    yield 'tower_art',TowerArt.load(assets)
    yield 'vase_sprites',VaseSprites.load(assets)


def _greece(game,assets):
    from jumpingjack.ares_art import AresArt
    from jumpingjack.greece_art import GreekWorldArt
    from jumpingjack.hades_art import HadesArt
    from jumpingjack.hades_boss_art import HadesBossArt
    from jumpingjack.hoplite import HopliteSprites
    from jumpingjack.secret_olympus_art import SecretOlympusArt
    from jumpingjack.zeus_art import ZeusArt
    yield 'greece_art',GreekWorldArt(assets)
    yield 'secret_olympus_art',SecretOlympusArt.load(assets)
    hades=HadesArt.load(assets);yield 'hades_art',hades
    yield 'ares_art',AresArt.load(assets)
    zeus=ZeusArt.load(assets);yield 'zeus_art',zeus
    # Hades reuses Sobek's fireballs (shared core) and Zeus's charge and health bar.
    yield 'hades_boss_art',HadesBossArt(assets,hades,game.sobek_art,zeus)
    yield 'hoplite_sprites',HopliteSprites.load(assets)
    from jumpingjack.royal_barrel import BakedPropSprites
    for kind in ('amphora','reliquary'):
        yield kind+'_sprites',BakedPropSprites(assets,kind)


def _bavaria(game,assets):
    from jumpingjack import secret_crypt
    from jumpingjack.bavaria_art import BavariaArt
    from jumpingjack.hoplite import HopliteSprites
    from jumpingjack.lohengrin_art import LohengrinArt
    from jumpingjack.royal_barrel import RoyalBarrelSprites
    yield 'bavaria_art',BavariaArt.load(assets)
    yield 'crypt_art',secret_crypt.CryptArt(assets)
    yield 'lohengrin_art',LohengrinArt.load(assets)
    yield 'knight_sprites',HopliteSprites.load(assets,'bavaria-knight')
    yield 'barrel_sprites',RoyalBarrelSprites.load(assets)


def _new_york(game,assets):
    from jumpingjack.city_press import CityPressSprites
    from jumpingjack.hoplite import HopliteSprites
    from jumpingjack.level_geometry import Platform
    from jumpingjack.m16_art import M16Art
    from jumpingjack.new_york_art import NewYorkArt
    from jumpingjack.sewer_art import SewerArt
    city=NewYorkArt.load(assets);yield 'new_york_art',city
    yield 'sewer_art',SewerArt(assets,city,Platform,game.pit_rims)
    yield 'm16_art',M16Art.load(assets)
    yield 'city_guard_sprites',HopliteSprites.load(assets,'new-york-guard')
    yield 'press_sprites',CityPressSprites.load(assets)
    from jumpingjack.royal_barrel import BakedPropSprites
    yield 'tank_sprites',BakedPropSprites(assets,'tank')


def _hollywood(game,assets):
    from jumpingjack.hollywood_art import HollywoodArt
    from jumpingjack.hollywood_bin import HollywoodBinSprites
    from jumpingjack.hoplite import HopliteSprites
    from jumpingjack.malibu_art import MalibuArt
    from jumpingjack.pyroclaste_art import PyroclasteArt
    studios=HollywoodArt.load(assets);yield 'hollywood_art',studios
    yield 'malibu_art',MalibuArt(assets,studios)
    yield 'pyroclaste_art',PyroclasteArt.load(assets)
    yield 'film_guard_sprites',HopliteSprites.load(assets,'hollywood-guard')
    yield 'bin_sprites',HollywoodBinSprites.load(assets)


LOADERS={'egypt':_egypt,'greece':_greece,'bavaria':_bavaria,'new_york':_new_york,'hollywood':_hollywood}


# PNG files each lot reads, in order, written by tools/world_image_plan.py.
IMAGE_PLAN='world-images.json'


def core_types(game):
    """Classes of the art loaded at startup and kept for the whole session."""
    return {type(value) for name,value in vars(game).items()
            if name.endswith(('_art','_sprites')) and name not in ATTRIBUTE_WORLD}


def image_plan(key,assets):
    """Names to decode ahead while key is prepared in the background, or None."""
    try:plans=json.loads((assets/IMAGE_PLAN).read_text(encoding='utf-8'))
    except (OSError,ValueError):return None
    names=plans.get(key) if isinstance(plans,dict) else None
    return names if isinstance(names,list) else None


def images(game,key,lot=None):
    """Every image of a lot (loaded on game, or the given dict), for the GPU."""
    source=game.__dict__ if lot is None else lot
    result=[]
    for name in BY_KEY[key].attributes:
        value=source.get(name)
        if value is not None:result+=list(value.images)
    return result


def next_world(key):
    """The world after key in the campaign, or None after Hollywood."""
    index=ORDER.index(key)+1
    return ORDER[index] if index<len(ORDER) else None


LABEL=(198,209,199)


def prepare_texts(game,key):
    """Warm the HUD titles, level labels and boss titles of world key."""
    text=game.cache_text;language=game.settings.language
    if key=='egypt':
        from jumpingjack.secret_cave_catalog import LABELS as CAVE_LABELS
        from jumpingjack.sobek import Sobek
        for label in ('NIVEAU 01  /  LE SEUIL DU DÉSERT','NIVEAU 02  /  LE DÉSERT','NIVEAU 03  /  LE TEMPLE','NIVEAU 04  /  LA TOUR'):
            text(label,11,LABEL,outlined=True)
        text(CAVE_LABELS[language],11,LABEL,outlined=True)
        bosses=(Sobek,)
    elif key=='greece':
        from jumpingjack import greece_levels
        from jumpingjack.ares import Ares
        from jumpingjack.hades import Hades
        from jumpingjack.hades_levels import TITLES as HADES_TITLES
        from jumpingjack.localization import translate
        from jumpingjack.secret_olympus_catalog import LABELS as OLYMPUS_LABELS
        from jumpingjack.zeus import Zeus
        text(OLYMPUS_LABELS[language],11,LABEL,outlined=True)
        text('LES HAUTEURS D’HÉLIOS',18,outlined=True)
        text('LES ABÎMES D’HADÈS',18,outlined=True)
        for stage,title in enumerate(HADES_TITLES,1):
            text(f'H{stage} / '+translate(title,language),11,LABEL,outlined=True)
        for label in greece_levels.HUD_LABELS.values():text(label,11,LABEL,outlined=True)
        bosses=(Ares,Zeus,Hades)
    elif key=='bavaria':
        from jumpingjack import bavaria_levels,secret_crypt
        from jumpingjack.lohengrin import Lohengrin
        text(secret_crypt.LABELS[language],11,LABEL,outlined=True)
        text('LES CIMES DU ROI',18,outlined=True)
        for label in bavaria_levels.HUD_LABELS.values():text(label,11,LABEL,outlined=True)
        bosses=(Lohengrin,)
    elif key=='new_york':
        from jumpingjack import new_york_levels,sewer_levels
        from jumpingjack.m16 import M16
        for stage in sewer_levels.LEVELS:
            text(f'{stage} / '+sewer_levels.title(stage,language),11,LABEL,outlined=True)
        text('LES HAUTS DE MANHATTAN',18,outlined=True)
        for label in new_york_levels.HUD_LABELS.values():text(label,11,LABEL,outlined=True)
        bosses=(M16,)
    else:
        from jumpingjack import hollywood_levels
        from jumpingjack.pyroclaste import Pyroclaste
        text('Malibu Beach',11,LABEL,outlined=True)
        text('HOLLYWOOD · L’ENVERS DU RÊVE',18,outlined=True)
        for label in hollywood_levels.HUD_LABELS.values():text(label,11,LABEL,outlined=True)
        bosses=(Pyroclaste,)
    for encounter in bosses:
        text(encounter.name,19,outlined=True)
        for label in (encounter.intro_title,encounter.phase_title,encounter.defeat_title):text(label,22,outlined=True)


def clear_load_caches(keep=('jumpingjack.localization',),keep_types=()):
    """Forget the art that loaders keep in lru_caches (DesertArt.load…).

    Those caches let tests build many games cheaply; in play they would keep
    a released world alive. keep_types: classes of the core art. The game
    keeps that art anyway, and boss lots load it again (SobekArt.load), so
    their caches stay."""
    import sys
    for name,module in list(sys.modules.items()):
        if not name.startswith('jumpingjack.') or name in keep or module is None:continue
        for value in list(vars(module).values()):
            if getattr(value,'__module__',None)!=name:continue
            if callable(getattr(value,'cache_clear',None)):value.cache_clear()
            elif isinstance(value,type) and value not in keep_types:
                for member in vars(value).values():
                    target=getattr(member,'__func__',member)
                    if callable(getattr(target,'cache_clear',None)):target.cache_clear()
