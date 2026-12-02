"""Original layered robot-explosion sound designs; previews only, no game changes.

Developer dependencies: numpy and imageio-ffmpeg. No recordings or external samples.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess

import imageio_ffmpeg
import numpy as np

RATE=48000
ROOT=Path(__file__).resolve().parents[1]
FF=imageio_ffmpeg.get_ffmpeg_exe()


def noise(rng,duration,low=30,high=10000):
    count=round(duration*RATE)
    data=rng.normal(0,1,count)
    frequencies=np.fft.rfftfreq(count,1/RATE)
    lowpass=1/np.sqrt(1+(frequencies/high)**8)
    highpass=1/np.sqrt(1+(low/np.maximum(frequencies,.01))**8)
    filtered=np.fft.irfft(np.fft.rfft(data)*lowpass*highpass,n=count)
    return filtered/(np.sqrt(np.mean(filtered**2))+1e-12)


def envelope(duration,decay,attack=.0015):
    t=np.arange(round(duration*RATE))/RATE
    env=(1-np.exp(-t/attack))*np.exp(-t/decay)
    fade=min(960,len(t)//5)
    env[-fade:]*=np.linspace(1,0,fade)**2
    return env


def pitch_drop(duration,start,end,speed,decay,drive=1):
    t=np.arange(round(duration*RATE))/RATE
    phase=2*np.pi*(end*t+(start-end)*speed*(1-np.exp(-t/speed)))
    tone=np.sin(phase)+.18*np.sin(phase*2.03)
    return np.tanh(tone*drive)/np.tanh(drive)*envelope(duration,decay,.0008)


def metal(rng,duration,base=380,decay=.12):
    t=np.arange(round(duration*RATE))/RATE
    result=np.zeros_like(t)
    for index,ratio in enumerate((1.,1.47,2.19,3.13,4.71,6.83)):
        frequency=base*ratio*rng.uniform(.98,1.02)
        phase=2*np.pi*(frequency*t+frequency*.025*.018*(1-np.exp(-t/.018)))
        result+=np.sin(phase+rng.uniform(-np.pi,np.pi))*envelope(duration,decay/(1+index*.22),.0004)/(1+index*.7)
    return result*.5


def add(target,sound,at=0,pan=0,gain=1):
    start=round(at*RATE);length=min(len(sound),len(target)-start)
    if length<=0:return
    angle=(pan+1)*np.pi/4
    target[start:start+length,0]+=sound[:length]*np.cos(angle)*gain
    target[start:start+length,1]+=sound[:length]*np.sin(angle)*gain


def debris(target,rng,count,until,amount=.12,base=900):
    for index,at in enumerate(np.linspace(.075,until,count)+rng.uniform(-.015,.015,count)):
        length=rng.uniform(.055,.14)
        fragment=metal(rng,length,base*rng.uniform(.8,2.4),rng.uniform(.014,.04))
        fragment+=noise(rng,length,1400,10500)*envelope(length,.008,.0003)*.3
        add(target,fragment,max(0,at),rng.uniform(-.8,.8),amount*(1-index/(count+1)))


def space_and_finish(sound,wet=.06):
    dry=sound.copy()
    for channel,delay in ((0,.027),(1,.041),(0,.071),(1,.089)):
        offset=round(delay*RATE)
        sound[offset:,channel]+=dry[:-offset,1-channel]*wet
    # Common DC removal and gentle saturation; transients remain short and audible.
    sound-=np.mean(sound,axis=0)
    sound=np.tanh(sound*1.45)
    sound*=.88/max(np.max(np.abs(sound)),1e-9)
    sound[:96]*=np.linspace(0,1,96)[:,None]
    sound[-1440:]*=np.linspace(1,0,1440)[:,None]**2
    return sound.astype('<f4')


def design(code):
    rng=np.random.default_rng(2700+ord(code))
    duration={'A':.95,'B':1.12,'C':1.4,'D':.64}[code]
    sound=np.zeros((round(duration*RATE),2))
    if code=='A':
        # Hard casing fracture, low concussion, loose metal bouncing and dying out.
        add(sound,pitch_drop(.48,148,48,.018,.095),gain=.9)
        add(sound,noise(rng,.30,110,3100)*envelope(.30,.045),gain=.48)
        add(sound,noise(rng,.10,2100,14000)*envelope(.10,.009,.00025),gain=.36)
        add(sound,metal(rng,.54,310,.115),at=.004,gain=.62)
        add(sound,noise(rng,.30,900,7000)*envelope(.30,.065),at=.025,pan=-.25,gain=.10)
        debris(sound,rng,8,.67,.25,1050)
    elif code=='B':
        # A capacitor rupture followed by unstable arcs and a collapsing motor whine.
        add(sound,pitch_drop(.55,215,52,.035,.14,1.5),gain=.8)
        add(sound,noise(rng,.24,180,8500)*envelope(.24,.027,.0005),gain=.5)
        t=np.arange(round(.72*RATE))/RATE
        phase=2*np.pi*(110*t+1700*.065*(1-np.exp(-t/.065)))
        electric=np.sin(phase+3.2*np.sin(phase*.713))*np.exp(-t/.13)
        electric*=.65+.35*np.sin(2*np.pi*(44*t+12*t*t))**2
        add(sound,electric,at=.008,pan=.05,gain=.26)
        for at,pan in ((.035,-.65),(.09,.55),(.17,-.3),(.28,.75),(.42,-.65)):
            arc=noise(rng,.09,1600,11000)*envelope(.09,.012,.0003)
            arc*=np.tanh(3*np.sin(np.arange(len(arc))/RATE*2*np.pi*130))
            add(sound,arc,at,pan,.18*np.exp(-at*2))
        add(sound,metal(rng,.45,690,.08),at=.02,gain=.22)
        debris(sound,rng,5,.70,.15,1500)
    elif code=='C':
        # Large pressure wave and chassis rupture: broad body, restrained metallic tail.
        add(sound,pitch_drop(.88,132,34,.038,.20,1.6),gain=1.05)
        add(sound,pitch_drop(.46,310,76,.022,.075),at=.004,gain=.25)
        add(sound,noise(rng,.92,35,420)*envelope(.92,.18),gain=.51)
        add(sound,noise(rng,.65,180,3800)*envelope(.65,.115),at=.005,gain=.42)
        add(sound,noise(rng,.12,1700,12000)*envelope(.12,.013,.0004),gain=.32)
        add(sound,metal(rng,.75,215,.16),at=.01,gain=.33)
        add(sound,noise(rng,.50,80,1900)*envelope(.50,.12),at=.045,pan=-.4,gain=.12)
        add(sound,noise(rng,.48,90,2400)*envelope(.48,.115),at=.065,pan=.4,gain=.10)
        debris(sound,rng,9,.95,.22,620)
    else:
        # Tight modern arcade burst: crushed noise and a fast downward digital fracture.
        add(sound,pitch_drop(.32,192,57,.017,.075,1.7),gain=.9)
        t=np.arange(round(.26*RATE))/RATE
        phase=2*np.pi*(135*t+1450*.023*(1-np.exp(-t/.023)))
        digital=np.sin(phase+1.1*np.sin(phase*1.91))
        digital=np.round(digital*10)/10*envelope(.26,.045,.0006)
        add(sound,digital,gain=.22)
        crack=noise(rng,.24,230,11500)
        crushed=np.repeat(crack[::3],3)[:len(crack)]
        add(sound,np.tanh(crushed*1.8)*envelope(.24,.04,.0003),gain=.70)
        add(sound,metal(rng,.26,520,.045),at=.008,gain=.27)
        debris(sound,rng,4,.32,.16,1700)
    return space_and_finish(sound,.10 if code=='C' else .045)


def command(args,data=None):
    result=subprocess.run([FF,'-hide_banner','-nostdin',*map(str,args)],input=data,capture_output=True)
    if result.returncode:raise RuntimeError(result.stderr.decode(errors='replace')[-2500:])
    return result


def stats(result):
    return json.loads(re.findall(r'\{[^{}]+\}',result.stderr.decode(errors='replace'))[-1])


def export(sound,name,directory,target_lufs=-18):
    raw=sound.tobytes()
    inputs=['-f','f32le','-ar',RATE,'-ac','2','-i','-']
    measure=stats(command([*inputs,'-af',f'loudnorm=I={target_lufs}:TP=-1.5:LRA=11:print_format=json','-f','null','-'],raw))
    normalization=(f'loudnorm=I={target_lufs}:TP=-1.5:LRA=11:linear=true:'
                   f'measured_I={measure["input_i"]}:measured_TP={measure["input_tp"]}:'
                   f'measured_LRA={measure["input_lra"]}:measured_thresh={measure["input_thresh"]}:'
                   f'offset={measure["target_offset"]}')
    wav=directory/f'{name}.wav'
    command(['-y',*inputs,'-af',normalization,'-ar',RATE,'-c:a','pcm_s24le',wav],raw)
    command(['-y','-i',wav,'-c:a','libmp3lame','-b:a','256k',directory/f'{name}.mp3'])
    measured=stats(command(['-i',wav,'-af',f'loudnorm=I={target_lufs}:TP=-1.5:LRA=11:print_format=json','-f','null','-']))
    decoded=command(['-i',wav,'-f','f32le','-ar',RATE,'-ac','2','-']).stdout
    audio=np.frombuffer(decoded,dtype='<f4').reshape(-1,2)
    assert np.isfinite(audio).all() and np.max(np.abs(audio))<1
    assert len(audio)==len(sound),(name,len(audio),len(sound))
    report={'name':name,'seconds':len(audio)/RATE,'sample_rate':RATE,'channels':2,'master':'24-bit PCM WAV',
            'lufs':float(measured['input_i']),'true_peak_dbtp':float(measured['input_tp']),
            'peak':float(np.max(np.abs(audio))),'ending_peak':float(np.max(np.abs(audio[-96:]))) }
    print(json.dumps(report),flush=True)
    return audio,report


def build(directory):
    directory.mkdir(parents=True,exist_ok=True)
    names={'A':'A-rupture-metallique','B':'B-surcharge-electrique','C':'C-deflagration-lourde','D':'D-arcade-seche'}
    comparison=np.zeros((RATE*10,2),dtype='<f4');reports=[]
    for index,(code,name) in enumerate(names.items()):
        audio,report=export(design(code),'robot-explosion-'+name,directory)
        start=round((.3+index*2.4)*RATE)
        comparison[start:start+len(audio)]+=audio
        report['comparison_start']=.3+index*2.4;reports.append(report)
    command(['-y','-f','f32le','-ar',RATE,'-ac','2','-i','-','-c:a','libmp3lame','-b:a','256k',
             directory/'comparatif-explosions-robots.mp3'],comparison.tobytes())
    (directory/'validation.json').write_text(json.dumps({'origin':'Original procedural synthesis, no external samples',
        'status':'Listening proposals only; not integrated into the game','sounds':reports},indent=2),encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=ROOT/'output/audio-proposals')
    build(parser.parse_args().output)
