"""One-shot cues shared by regular levels and boss arenas."""
import pygame as pg

MATERIALS=('sand','stone','marble','wood','concrete','metal')
CUES=('glide_empty','ray_empty','ray_ready')


def load(directory):
    sounds={}
    names=[f'{clip}_{material}_{variant}' for material in MATERIALS
           for clip in ('land','land_medium','land_heavy') for variant in (0,1)]
    for name in (*CUES,*names):
        try:sounds[name]=pg.mixer.Sound(str(directory/(name+'.wav')))
        except (pg.error,OSError):pass
    return sounds


def material(kind,level):
    if kind in ('dune','malibu_floor') or (kind=='floor' and level==1):return 'sand'
    if kind in ('bridge','bavarian_bridge','bavarian_oak_ledge','film_wood'):return 'wood'
    if kind in ('city_maintenance','city_steel','film_marquee','film_catwalk'):return 'metal'
    if kind.startswith('sobek_'):
        if level in (16,20):return 'metal'
        if level==8:return 'marble'
    if kind=='film_floor' and level in (18,19):return 'wood' if level==18 else 'metal'
    if kind.startswith(('city_','sewer_','film_')):return 'concrete'
    if kind.startswith(('greek_','olympus_')) or (kind=='stone' and 5<=level<=8):return 'marble'
    return 'stone'


def movement(game,dt):
    hero,energy=game.hero,game.energy
    if hero.floating or hero.landed_gliding:
        energy.drain_glide(dt)
        if hero.floating and not energy.can_glide:game.sound('glide_empty')
    if hero.landing_surface and (hero.landed_gliding or hero.landed_height>=12):
        surface=material(hero.landing_surface,game.level_id)
        game.sound(f'{hero.landing_kind}_{surface}_{hero.landing_variant}')
        hero.landing_variant^=1


def update_ray(game,dt,fire):
    active=game.solar.active
    if game.solar.update(dt,game.hero,fire,game.energy):game.sound('solar')
    elif not active and game.solar.active and not game.solar.powered:game.sound('ray_empty')


def recharge(game,before):
    if before+1e-9<game.energy.ray_cost<=game.energy.value+1e-9:
        game.sound('ray_ready')
