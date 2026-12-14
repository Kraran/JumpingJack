"""Native HD presentation of the approved trophy and boss victory layouts."""
from jumpingjack.localization import translate
from jumpingjack.level_bonus import sample as sample_life_bonus
from jumpingjack.balance import cycle_multiplier
from jumpingjack.results_art import THEMES
from jumpingjack.world_journey import DESTINATIONS
from jumpingjack.gpu_render import SCALE

WHITE=(246,236,210)
MUTED=(184,195,191)


def next_stage(game):
    if game.in_sewers and game.sewer_stage<4:
        from jumpingjack.sewer_levels import title
        stage=game.sewer_stage+1
        return f'{stage} · '+title(stage,game.settings.language)
    if game.in_hades:
        from jumpingjack.hades_levels import TITLES
        return '08 · '+translate(DESTINATIONS[1].city,game.settings.language) if game.secret_hades['stage']==4 else f'HADÈS {game.secret_hades["stage"]+1} · '+translate(TITLES[game.secret_hades['stage']],game.settings.language)
    if game.boss_pending():
        return translate('Boss : {name}',game.settings.language).format(name=game.encounter_class().name)
    level=1 if game.level_id==20 else game.level_id+1
    language=game.settings.language
    place=translate(DESTINATIONS[(level-1)//4].city,language)
    if game.level_id==20:
        return f'{translate("Cycle suivant",language)} : {game.cycle+1} · {place} · {translate("Niveau",language)} 01'
    return f'{translate("Prochaine étape",language)} : {place} · {translate("Niveau",language)} {level:02}'


def draw_results(game):
    game.menu.results_cycle=False
    boss_layout=game.sobek is not None
    game.menu.results_boss=boss_layout
    art=game.results_art;world=(game.level_id-1)//4
    gold=THEMES[world][1];language=game.settings.language
    def text(source,position,size=18,color=WHITE,**kwargs):
        game.text(translate(source,language),position,size,color,**kwargs)
    def inline(label,value,center,y,label_size=18,number_size=24):
        label=translate(label,language)
        width=game.font(label_size).size(label)[0]/SCALE
        left=center-(width+14+art.number_width(value,number_size))/2
        text(label,(left,y),label_size,MUTED)
        art.number(game,value,(left+width+14,y-1),number_size,anchor='topleft')
    if boss_layout:
        game.canvas.blit_native(art.stages[game.level_id],(0,0))
        game.canvas.blit_native(art.header_shade,(0,0))
        game.canvas.blit_native(art.frames[world]['panel'],(765,16))
    else:game.canvas.blit_native(art.shade,(0,0))
    elapsed=max(0.,game.time-game.victory_started) if game.victory_started is not None else 20.
    fraction=1-(1-min(1.,elapsed/1.25))**3
    factor=cycle_multiplier(game.cycle)
    bonus_lives=game.results_bonus_lives()
    bonus=sample_life_bonus(elapsed*2,bonus_lives,factor) if game.victory_started is not None else None
    if bonus and bonus.counted>game.victory_lives_sounded:
        for _ in range(bonus.counted-game.victory_lives_sounded):game.sound('life')
        game.victory_lives_sounded=bonus.counted
    summary=game.results_summary()
    life_points=bonus_lives*100*factor if bonus else 0
    shown=round((summary['score']-life_points)*fraction)+(bonus.points if bonus else 0)
    shown_total=game.score-summary['score']+shown
    heading=translate('NIVEAU {level} TERMINÉ',language).format(level=f'{game.level_id:02}')
    subtitle=f'{translate(DESTINATIONS[world].city,language)} · {translate("CYCLE",language)} {game.cycle}'
    if game.in_hades:
        from jumpingjack.hades_levels import TITLES
        heading=translate('NIVEAU {level} TERMINÉ',language).format(level=f'H{game.secret_hades["stage"]}')
        subtitle=translate(TITLES[game.secret_hades['stage']-1],language)
    stats=summary
    counts=(game.lives,round(stats['shards']*fraction),round(stats['medallions']*fraction),
            round(stats['kills']*fraction),stats['deaths'],f'{int(stats["elapsed"])//60:02}:{int(stats["elapsed"])%60:02}')
    enemy=('croc','hoplite','knight','guard','film')[world]
    props=('vase','vase','barrel','press','bin')[world]
    rows=(('Vies restantes','life',counts[0]),('Éclats ramassés','shard',counts[1]),
          ('Médaillons ramassés','medal',counts[2]),('Ennemis vaincus',enemy,counts[3]),
          ('Vies perdues','lost',counts[4]),('Temps','time',counts[5]))
    points_label=translate('Points du monde : ' if boss_layout else 'Points du niveau : ',language).split(' : ')[0].upper()
    if boss_layout:
        from jumpingjack.boss_encounters import encounter_class
        title=encounter_class(game.level_id).defeat_title
        text(title,(382,49),36,gold,center=True,serif=True,max_width=690)
        world_heading=translate('MONDE {world} TERMINÉ',language).format(world=world+1)
        text(f'{world_heading} · {subtitle}',(382,108),16,center=True,max_width=690)
        game.canvas.blit_native(art.wings,(382,154),'midtop')
        art.number(game,f'{shown:,}'.replace(',',' '),(1012,30),68,450)
        game.canvas.blit_native(art.small_wings,(1012,111),'midtop')
        text(points_label,(1012,160),17,gold,center=True,max_width=430)
        inline('Score total : ',f'{shown_total:,}'.replace(',',' '),1012,192,16)
        text('Bonus de vies inclus',(1012,222),13,MUTED,center=True,max_width=430)
        art.number(game,f'+{bonus.points if bonus else 0}',(1012,241),18,340)
        game.canvas.blit_native(art.divider,(1012,273),'center')
        listed=(*rows[:4],('Objets brisés',props,round(stats['props']*fraction)),*rows[4:])
        for index,(label,icon,value) in enumerate(listed):
            y=298+index*42
            art.icon(game,icon,(799,y+11),True)
            text(label,(829,y),16,WHITE,max_width=290)
            art.number(game,value,(1225,y-3),24,95,'topright')
        text(next_stage(game),(1012,598),13,MUTED,center=True,max_width=445)
    else:
        text(heading,(640,36),36,gold,center=True,serif=True,max_width=1090)
        text(subtitle,(640,93),17,center=True,max_width=1050)
        game.canvas.blit_native(art.wings,(640,125),'midtop')
        for index,(label,icon,value) in enumerate(rows):
            x=128+index%3*346;y=201+index//3*106
            game.canvas.blit_native(art.frames[world]['tile'],(x,y))
            art.icon(game,icon,(x+52,y+47))
            text(label,(x+111,y+16),17,WHITE,max_width=204)
            art.number(game,value,(x+112,y+46),35,205,'topleft')
        inline('Objets brisés',stats['props'],640,422,15)
        text(points_label,(640,457),16,WHITE,center=True,max_width=1000)
        art.number(game,f'{shown:,}'.replace(',',' '),(640,478),76,850)
        inline('Score total : ',f'{shown_total:,}'.replace(',',' '),640,564)
        inline('Bonus de vies inclus',f'{game.victory_lives} × {100*factor} = +{bonus.points if bonus else 0}',640,594,14,18)
        text(next_stage(game),(640,619),14,MUTED,center=True,max_width=1000)
    for index,(rect,label) in enumerate(zip(game.menu.rectangles('win'),('Continuer','Sauvegarder'))):
        active=game.menu.selected['win']==index
        name=('button_c' if boss_layout else 'button_a')+('_active' if active else '')
        game.canvas.blit_native(art.frames[world][name],rect.topleft)
        text(label,rect.center,21,gold if active else WHITE,center=True,max_width=rect.w-24)
    if game.menu.message:
        text(game.menu.message,(1012,687) if boss_layout else (640,696),12,gold,center=True,max_width=460 if boss_layout else 1080)
