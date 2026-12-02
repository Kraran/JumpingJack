"""Realistic listening proposals assembled from credited CC0 sound recordings.

Sources remain in output/audio-proposals-realistic/sources, outside runtime assets.
See SOURCES.txt in that directory for author, download and license provenance.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from create_robot_explosion_proposals import RATE,command,export

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/audio-proposals-realistic'
SOURCES=OUT/'sources'


def read(name):
    path=SOURCES/name
    raw=command(['-i',path,'-ar',RATE,'-ac','2','-f','f32le','-']).stdout
    audio=np.frombuffer(raw,dtype='<f4').reshape(-1,2).astype(np.float64)
    audio-=np.mean(audio,axis=0)
    # Remove recording pre-roll, retaining a millisecond before the first impact.
    mono=np.mean(audio**2,axis=1)
    block=240;pad=(-len(mono))%block
    rms=np.sqrt(np.mean(np.pad(mono,(0,pad)).reshape(-1,block),axis=1))
    onset=max(0,int(np.flatnonzero(rms>max(rms)*.1)[0])*block-48)
    audio=audio[onset:]
    return audio/max(np.max(np.abs(audio)),1e-9)


def pitch(audio,ratio):
    positions=np.arange(0,len(audio)-1,ratio)
    return np.column_stack([np.interp(positions,np.arange(len(audio)),audio[:,channel]) for channel in range(2)])


def equalize(audio,low=38,high=13000):
    frequency=np.fft.rfftfreq(len(audio),1/RATE)
    response=1/np.sqrt(1+(frequency/high)**8)
    response*=1/np.sqrt(1+(low/np.maximum(frequency,.01))**4)
    return np.fft.irfft(np.fft.rfft(audio,axis=0)*response[:,None],n=len(audio),axis=0)


def layer(mix,audio,at=0,gain=1,decay=None,pan=0):
    start=round(at*RATE);length=min(len(audio),len(mix)-start)
    if length<=0:return
    audio=audio[:length].copy()
    if decay:audio*=np.exp(-np.arange(length)/RATE/decay)[:,None]
    audio[:,0]*=1-max(0,pan)*.65;audio[:,1]*=1+min(0,pan)*.65
    audio[:min(24,length)]*=np.linspace(0,1,min(24,length))[:,None]
    fade=min(1440,length//4)
    audio[-fade:]*=np.linspace(1,0,fade)[:,None]**2
    mix[start:start+length]+=audio*gain


def design(code,materials):
    duration={'A':1.10,'B':1.40,'C':1.80}[code]
    mix=np.zeros((round(duration*RATE),2),dtype=np.float64)
    metal=materials['metal']
    if code=='A':
        # Small explosive charge: close crack, brief body, two small pieces of casing.
        layer(mix,equalize(materials['bang7'],60,11000),gain=.88,decay=.20)
        layer(mix,equalize(metal,90,11000),gain=.40,decay=.22)
        layer(mix,metal[round(.17*RATE):round(.55*RATE)],.12,.28,.15,-.35)
        layer(mix,pitch(metal[round(.30*RATE):round(.65*RATE)],1.12),.26,.13,.12,.35)
    elif code=='B':
        # Chassis-first design, retaining the recorded clattering metal texture.
        layer(mix,equalize(metal,45,13500),gain=.94)
        layer(mix,equalize(materials['cannon1'],40,7500),.002,.52,.24)
        layer(mix,pitch(metal[round(.22*RATE):],.91),.20,.34,.35,-.35)
        layer(mix,metal[round(.40*RATE):],.35,.16,.28,.4)
    else:
        # Larger pressure wave, deeper natural tail and heavy pieces falling afterward.
        layer(mix,equalize(pitch(materials['cannon2'],.82),28,10500),gain=1.,decay=.48)
        layer(mix,equalize(pitch(metal,.79),38,9500),.009,.70,.65)
        layer(mix,equalize(pitch(materials['bang3'],.86),30,2400),.018,.28,.20)
        layer(mix,pitch(metal[round(.18*RATE):round(.65*RATE)],.78),.29,.23,.30,-.45)
        layer(mix,pitch(metal[round(.42*RATE):],.91),.53,.17,.36,.45)
    # No oscillators, synthetic zaps, digital crushing, or artificial metal resonators.
    mix=equalize(mix,28,15000)
    mix*=.88/max(np.max(np.abs(mix)),1e-9)
    mix[:48]*=np.linspace(0,1,48)[:,None]
    mix[-2400:]*=np.linspace(1,0,2400)[:,None]**2
    return mix.astype('<f4')


def build():
    OUT.mkdir(exist_ok=True)
    materials={'metal':read('mechanical_explosion.wav'),'bang7':read('fireworks/bang_07.ogg'),
               'bang3':read('fireworks/bang_03.ogg'),'cannon1':read('fireworks/cannon_01.ogg'),
               'cannon2':read('fireworks/cannon_02.ogg')}
    names={'A':'A-petite-charge','B':'B-carcasse-mecanique','C':'C-explosion-lourde'}
    comparison=np.zeros((round(9.6*RATE),2),dtype='<f4');reports=[]
    for index,(code,name) in enumerate(names.items()):
        audio,report=export(design(code,materials),'explosion-realiste-'+name,OUT,target_lufs=-21.5)
        start=round((.3+index*3.1)*RATE)
        comparison[start:start+len(audio)]+=audio
        report['comparison_start']=.3+index*3.1;reports.append(report)
    command(['-y','-f','f32le','-ar',RATE,'-ac','2','-i','-','-c:a','libmp3lame','-b:a','256k',
             OUT/'comparatif-explosions-realistes.mp3'],comparison.tobytes())
    report={'method':'Layered CC0 recordings; onset editing, EQ, mild pitch changes, decay envelopes; no synthesizers',
            'sources':{'rubberduck':'https://opengameart.org/content/25-cc0-bang-firework-sfx',
                       'Spring Spring':'https://opengameart.org/content/mechanical-explosion'},
            'license':'CC0 1.0','sounds':reports}
    (OUT/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')


def build_metallic_c():
    # Version 2 uses the recorded mechanical texture exclusively, with no fireworks.
    metal=read('mechanical_explosion.wav')
    mix=np.zeros((round(1.95*RATE),2),dtype=np.float64)
    t=np.arange(len(metal))/RATE
    # Soften the first sharp strike; spread the casing rupture over several contacts.
    softened=metal*(.14+.86*(1-np.exp(-t/.020)))[:,None]
    layer(mix,equalize(pitch(softened,.92),85,11500),gain=.95,decay=.72)
    layer(mix,equalize(pitch(softened,.60),32,650),.012,.28,.26)
    layer(mix,equalize(metal[round(.026*RATE):round(.29*RATE)],250,9500),.018,.62,.16,-.18)
    layer(mix,pitch(metal[round(.045*RATE):round(.34*RATE)],.81),.052,.42,.21,.2)
    layer(mix,pitch(metal[round(.17*RATE):round(.68*RATE)],.82),.19,.38,.38,-.45)
    layer(mix,pitch(metal[round(.32*RATE):round(.96*RATE)],1.10),.43,.28,.35,.45)
    layer(mix,pitch(metal[round(.56*RATE):],.88),.76,.22,.42,-.30)
    mix=equalize(mix,32,14500)
    mix*=.88/max(np.max(np.abs(mix)),1e-9)
    mix[:144]*=np.linspace(0,1,144)[:,None]
    mix[-3840:]*=np.linspace(1,0,3840)[:,None]**2
    _,report=export(mix.astype('<f4'),'explosion-realiste-C-v2-rupture-metallique',OUT,target_lufs=-21.5)
    report['source']='mechanical_explosion.wav — Spring Spring, CC0'
    report['changes']='No cannon or bang recordings; softened initial transient; layered casing fractures and falling metal'
    (OUT/'C-v2-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--metallic-c',action='store_true')
    if parser.parse_args().metallic_c:build_metallic_c()
    else:build()
