"""Render menu and discovery cues with a separate audition reel."""
import numpy as np
from prepare_movement_audio import Clip,ROOT,RATE,save


def chime(clip,t,f,gain,decay):
    for ratio,amp in ((1,1),(2,.18),(3.01,.07)):
        clip.layer(t,.003,decay/ratio,gain*amp,f*ratio)


def sounds():
    medal=Clip(.78,340)
    for t,pitch,volume in ((0,1,.65),(.067,.91,1),(.165,1,.28)):
        medal.layer(t,.0002,.006,.42*volume,band=(900,7100))
        for f,amp,decay in ((486,.45,.045),(1390,1,.14),(2150,.57,.11),(3537,.27,.078),(4810,.18,.04)):
            medal.layer(t,.00035,decay,amp*volume,f*pitch)
    yield 'veteran_medal',medal.finish(.079)

    for mode,notes in (('novice',(784,988)),('normal',(523,784)),('veteran',(330,494,659))):
        cue=Clip(.32,1)
        for i,note in enumerate(notes):
            chime(cue,.052*i,note,1,.056)
            if mode=='veteran':cue.layer(.052*i,.001,.025,.5,note/2,bend=80)
        yield 'menu_difficulty_'+mode,cue.finish(.056)

    for name,pitch,gain in (('cursor',1175,.006),('key',860,.014),('erase',570,.023)):
        click=Clip(.12,32)
        click.layer(0,.0003,.005,.33,band=(740,5100))
        click.layer(0,.0007,.009,1,pitch,bend=180)
        if name=='erase':click.layer(.03,.001,.016,.9,345,bend=120)
        yield 'menu_'+name,click.finish(gain)
    ok=Clip(.32,1)
    for i,f in enumerate((659,988,1318)):chime(ok,i*.04,f,1,.051)
    yield 'menu_name_ok',ok.finish(.047)
    secret=Clip(1.13,77)
    for i,f in enumerate((587.33,880,1108.73,1318.51,1760)):
        chime(secret,i*.095,f,.8,.125)
        chime(secret,i*.095+.141,f,.16,.13)
    for f in (293.66,440,554.37):chime(secret,.38,f,.33,.18)
    yield 'secret_discovery',secret.finish(.111)
    record=Clip(1.02,340)
    for i,f in enumerate((523.25,659.26,784,1046.5,1568)):
        t=i*.082
        chime(record,t,f,.9,.09 if i<3 else .155)
        chime(record,t+.012,f/2,.55,.13)
    for f in (523.25,659.26,1046.5):chime(record,.328,f,.46,.16)
    yield 'new_record',record.finish(.125)


if __name__=='__main__':
    reel=[]
    for name,data in sounds():
        save(ROOT/'assets/audio/feedback'/f'{name}.wav',data)
        reel.append(np.pad(data,(0,max(0,RATE-len(data)))))
    save(ROOT/'output/feedback-demo.wav',np.concatenate(reel)*2.5)
