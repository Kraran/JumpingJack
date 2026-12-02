"""Deterministic warm flame rush and sustained final inferno, prepared offline."""
import sys,json,math
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from prepare_m16_audio import write,RATE,OUT

def fire(duration,seed):
    rng=np.random.default_rng(seed);t=np.arange(round(duration*RATE))/RATE
    noise=rng.standard_normal(len(t));freq=np.fft.rfftfreq(len(t),1/RATE)
    warm=np.fft.irfft(np.fft.rfft(noise)/(1+(freq/1800)**2),n=len(t))
    warm*=1+.25*np.sin(math.tau*8*t)+.12*np.sin(math.tau*13*t)
    low=np.sin(math.tau*(55*t+2*np.sin(t*4)))+.3*np.sin(math.tau*89*t)
    attack=np.minimum(1,t/.09);tail=np.minimum(1,(duration-t)/.35)
    return np.tanh((warm*.8+low*.12)*attack*tail)

if __name__=='__main__':
    report=[write('pyroclaste-flame-v1.wav',fire(1.7,2020),-10),write('pyroclaste-inferno-v1.wav',fire(5.1,2021),-6)]
    (OUT/'pyroclaste-audio-v1.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report))
