"""Render three earthenware breaks and a short comparison reel."""
import numpy as np
from prepare_movement_audio import Clip,ROOT,RATE,save


def pottery(index):
    clip=Clip(.8,821+index)
    rng=clip.rng
    pitch=(1.,.88,1.13)[index]
    # Hollow body, rapidly damped as the pot splits.
    clip.layer(0,.0007,.024,.95,178*pitch,bend=106)
    for f,level in ((386,.62),(718,.54),(1207,.32),(1970,.22)):
        clip.layer(.001,.0004,.018,level,f*pitch,bend=34)
    for t in (0,.007,.018,.032,.057):
        clip.layer(t,.00016,.009,.68*np.exp(-t*23),band=(520,6900))
    clip.layer(.012,.009,.084,.145,band=(380,3900))
    # Early cracks followed by larger pieces striking the floor, then bouncing.
    for i,t in enumerate((.019,.044,.069,.136,.207,.269,.324,.398,.487)):
        t+=rng.uniform(-.012,.012)
        freq=rng.uniform(870,2240)*pitch
        gain=rng.uniform(.36,.6)*(1-.55*t)
        for bounce in range(1 if i<3 else 3):
            clip.layer(t,.00025,.008,.5*gain,band=(800,6200))
            clip.layer(t,.0006,.018,gain*.65,freq*.34)
            for ratio,amp in ((1,1),(1.72,.55),(2.64,.26)):
                clip.layer(t,.00035,.024/ratio,gain*amp,freq*ratio)
            t+=rng.uniform(.042,.098)/(bounce+1)
            gain*=.39
    return clip.finish(.088)


if __name__=='__main__':
    reel=[]
    for index in range(3):
        data=pottery(index)
        save(ROOT/f'assets/audio/pottery-break-{index}.wav',data)
        reel.append(np.pad(data,(0,RATE-len(data))))
    save(ROOT/'output/pottery-demo.wav',np.concatenate(reel)*2)
