"""Native HD presentation of the approved trophy and boss victory layouts."""
from jumpingjack.menu_footer import confirm_label
from jumpingjack.difficulty import label as difficulty_label
from jumpingjack.localization import translate
from jumpingjack.level_bonus import sample as sample_life_bonus
from jumpingjack.balance import cycle_multiplier
from jumpingjack.results_art import THEMES
from jumpingjack.world_journey import DESTINATIONS
from jumpingjack.gpu_render import SCALE
import math
from jumpingjack.best_times import clock_text,centiseconds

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


def best_label(game,key):
    record=game.best_times.entries.get(key)
    value=clock_text(record['cs'])+'   ·   '+record['player'] if record else '—'
    return translate('Meilleur temps',game.settings.language)+'   '+value


def record_banner(game,x,y,age):
    # A short overshoot followed by two bursts of gold glints.
    y-=round(23*math.exp(-6*age)*math.cos(12*age))
    game.canvas.blit_native(game.results_art.ribbon,(x,y+4),'center')
    game.text('Nouveau record !',(x,y-1),20,(255,225,137),True,center=True,max_width=193,outlined=True)
    for side in (-1,1):
        for i in range(3):
            phase=age-.1*i
            if not 0<phase<1.3:continue
            radius=round((13 if i==1 else 8)*math.sin(math.pi*phase/1.3)**2)
            if not radius:continue
            cx,cy=game.canvas.point((x+side*(135+14*i+round(8*phase)),y+(i-1)*15-round(9*phase)))
            game.native_canvas.blit(game.results_art.sparkle,(cx-radius,cy-radius,2*radius,2*radius))


def draw_results(game):
    game.menu.results_cycle=False
    secret=game.secret_victory
    boss_layout=bool(secret or game.sobek is not None)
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
        game.canvas.blit_native(art.stages[secret or game.level_id],(0,0))
        game.animation_bank.clips['idle'][0].draw(game.canvas,185,650,1)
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
    subtitle+=' · '+difficulty_label(game.difficulty,language)
    stats=summary
    counts=(game.lives,round(stats['shards']*fraction),round(stats['medallions']*fraction),
            round(stats['kills']*fraction),stats['deaths'])
    seconds=game.secret_duration if secret else game.timer_seconds()
    if seconds is not None:best=best_label(game,game.time_key())
    enemy=('croc','hoplite','knight','guard','film')[world]
    props=game.secret_prop_kind or ('vase','vase','barrel','press','bin')[world]
    rows=(('Vies restantes','life',counts[0]),('Éclats ramassés','shard',counts[1]),
          ('Médaillons ramassés','medal',counts[2]),('Ennemis vaincus',enemy,counts[3]),
          ('Vies perdues','lost',counts[4]))
    if seconds is None:rows+=(('Objets brisés',props,round(stats['props']*fraction)),)
    else:
        label=translate('Temps',language)+' · '+translate('ZEUS' if secret=='zeus' else 'HADÈS',language) if secret else 'Temps'
        rows+=((label,'time',clock_text(centiseconds(seconds))),)
    points_label=translate('Points du monde : ' if boss_layout and not secret else 'Points du niveau : ',language).split(' : ')[0].upper()
    if boss_layout:
        from jumpingjack.boss_encounters import encounter_class,class_for_key
        title=(class_for_key(secret) if secret else encounter_class(game.level_id)).defeat_title
        text(title,(382,49),36,gold,center=True,serif=True,max_width=690,outlined=bool(secret))
        if secret:
            from jumpingjack.secret_olympus_catalog import LABELS
            location=LABELS[language] if secret=='zeus' else translate('LES ABÎMES D’HADÈS',language)+' · H1–H4'
            caption=f'{location} · {difficulty_label(game.difficulty,language)}'
        else:
            world_heading=translate('MONDE {world} TERMINÉ',language).format(world=world+1)
            caption=f'{world_heading} · {subtitle}'
        game.text(caption,(382,108),16,center=True,max_width=690,outlined=bool(secret),translated=True)
        game.canvas.blit_native(art.wings,(382,154),'midtop')
        art.number(game,f'{shown:,}'.replace(',',' '),(1012,30),68,450)
        game.canvas.blit_native(art.small_wings,(1012,111),'midtop')
        text(points_label,(1012,160),17,gold,center=True,max_width=430)
        inline('Score total : ',f'{shown_total:,}'.replace(',',' '),1012,192,16)
        if secret:
            art.icon(game,'life',(909,243),True)
            text('VIE +1 OBTENUE',(1025,242),16,gold,center=True,max_width=185)
        else:
            text('Bonus de vies inclus',(1012,222),13,MUTED,center=True,max_width=430)
            art.number(game,f'+{bonus.points if bonus else 0}',(1012,241),18,340)
        game.canvas.blit_native(art.divider,(1012,273),'center')
        listed=(*rows[:4],('Objets brisés',props,round(stats['props']*fraction)),*rows[4:])
        for index,(label,icon,value) in enumerate(listed):
            y=288+index*39
            art.icon(game,icon,(799,y+11),True)
            text(label,(829,y),16,WHITE,max_width=290)
            art.number(game,value,(1225,y-3),24,145 if icon=='time' else 95,'topright')
        if seconds is not None:game.text(best,(1012,569),16,gold,center=True,max_width=440,translated=True)
        if secret=='zeus':
            destination=translate('Prochaine étape',language)+' · '+LABELS[language].split('/')[-1].strip()
        else:destination=next_stage(game)
        text(destination,(1012,598),13,MUTED,center=True,max_width=445)
    else:
        text(heading,(640,36),36,gold,center=True,serif=True,max_width=1090)
        game.text(subtitle,(640,93),17,center=True,max_width=1050,translated=True)
        game.canvas.blit_native(art.wings,(640,125),'midtop')
        for index,(label,icon,value) in enumerate(rows):
            x=128+index%3*346;y=201+index//3*106
            game.canvas.blit_native(art.frames[world]['tile'],(x,y))
            art.icon(game,icon,(x+52,y+47))
            text(label,(x+111,y+16),17,WHITE,max_width=204)
            art.number(game,value,(x+112,y+46),35,205,'topleft')
        if seconds is not None:
            inline('Objets brisés',stats['props'],296,422,15)
            game.text(best,(815,431),18,gold,center=True,max_width=650,translated=True,outlined=True)
        text(points_label,(640,457),16,WHITE,center=True,max_width=1000)
        art.number(game,f'{shown:,}'.replace(',',' '),(640,478),76,850)
        inline('Score total : ',f'{shown_total:,}'.replace(',',' '),640,564)
        inline('Bonus de vies inclus',f'{game.victory_lives} × {100*factor} = +{bonus.points if bonus else 0}',640,594,14,18)
        text(next_stage(game),(640,619),14,MUTED,center=True,max_width=1000)
    if seconds is not None and game.new_record:
        record_banner(game,382 if boss_layout else 984,251 if boss_layout else 148,elapsed)
    if getattr(game,'duo_player',False):return
    for index,(rect,label) in enumerate(zip(game.menu.rectangles('win'),('Continuer','Sauvegarder'))):
        active=game.menu.selected['win']==index
        name=('button_c' if boss_layout else 'button_a')+('_active' if active else '')
        game.canvas.blit_native(art.frames[world][name],rect.topleft)
        game.text(confirm_label(game,label) if active else label,rect.center,21,gold if active else WHITE,
                  center=True,max_width=rect.w-24,translated=active)
    if game.menu.message:
        text(game.menu.message,(1012,687) if boss_layout else (640,696),12,gold,center=True,max_width=460 if boss_layout else 1080)
