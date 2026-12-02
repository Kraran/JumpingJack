"""Dedicated heavier M-16 explosion and short electrical impact crackle."""
import json,math,wave,subprocess
from pathlib import Path
import numpy as np
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parents[1];RATE=48000;OUT=ROOT/'assets/audio'

def write(name,audio,peak):
    audio=np.asarray(audio,dtype=float);audio-=audio.mean(axis=0)
    audio*=10**(peak/20)/max(1e-9,float(np.max(np.abs(audio))))
    fade=min(round(.04*RATE),len(audio)//4);audio[:96]*=np.linspace(0,1,96)[:,None] if audio.ndim==2 else np.linspace(0,1,96)
    audio[-fade:]*=np.linspace(1,0,fade)[:,None] if audio.ndim==2 else np.linspace(1,0,fade)
    pcm=np.rint(np.clip(audio,-1,1)*32767).astype('<i2')
    with wave.open(str(OUT/name),'wb') as output:
        output.setnchannels(2 if audio.ndim==2 else 1);output.setsampwidth(2);output.setframerate(RATE);output.writeframes(pcm.tobytes())
    return dict(file=name,duration=len(audio)/RATE,peak_dbfs=round(20*math.log10(np.max(np.abs(audio))),2),rms_dbfs=round(20*math.log10(np.sqrt(np.mean(audio**2))),2))

def prepare():
    result=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-i',str(OUT/'robot-explosion-scorpion-v1.ogg'),'-ar',str(RATE),'-ac','2','-f','f32le','-'],capture_output=True,check=True)
    source=np.frombuffer(result.stdout,dtype='<f4').reshape(-1,2).astype(float)
    positions=np.arange(0,len(source)-1,.96);base=np.column_stack([np.interp(positions,np.arange(len(source)),source[:,i]) for i in range(2)])
    boom=np.zeros((RATE*2,2));boom[:len(base)]+=base
    freq=np.fft.rfftfreq(len(base),1/RATE);tail=np.fft.irfft(np.fft.rfft(base,axis=0)/(1+(freq/2200)**2)[:,None],n=len(base),axis=0)
    for delay,gain in ((.12,.17),(.24,.10),(.38,.05)):
        start=round(delay*RATE);length=min(len(tail),len(boom)-start);boom[start:start+length]+=tail[:length]*gain
    t=np.arange(len(boom))/RATE
    bass=(np.sin(math.tau*(54*t+14*(1-np.exp(-6*t))))+.3*np.sin(math.tau*83*t))*np.exp(-t/ .40)*np.minimum(1,t/.01)
    boom+=bass[:,None]*float(np.max(np.abs(base)))*.12
    explosion=write('m16-explosion-v1.wav',np.tanh(boom*.85),-2.5)
    rng=np.random.default_rng(161612);t=np.arange(round(.13*RATE))/RATE
    noise=rng.standard_normal(len(t));noise=np.r_[0,np.diff(noise)]
    pulses=sum(np.exp(-np.maximum(0,t-a)*600)*(t>=a) for a in (.004,.019,.032,.051,.068))
    zap=(noise*.25*pulses+.12*np.sin(math.tau*(1400*t-2200*t*t)))*np.exp(-t*18)
    impact=write('m16-laser-impact-v1.wav',np.tanh(zap*4),-13)
    report=dict(explosion=explosion,impact=impact,source='robot-explosion-scorpion-v1.ogg',rate=RATE)
    (OUT/'m16-audio-v1.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))

if __name__=='__main__':prepare()
