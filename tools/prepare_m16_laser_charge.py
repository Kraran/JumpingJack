"""Offline electrical pre-shot crackle, deterministic mono PCM with headroom."""
import math,wave,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
RATE=48000;DURATION=.28

def prepare():
    rng=np.random.default_rng(161602);count=round(RATE*DURATION);t=np.arange(count)/RATE
    noise=rng.standard_normal(count);noise=np.r_[0,np.diff(noise)]*.3
    buzz=np.sin(math.tau*(320*t+1400*t*t))*.09
    clicks=np.zeros(count)
    for onset in (.006,.026,.057,.086,.112,.137,.157,.178,.194,.211,.226,.238,.251):
        start=round(onset*RATE);length=min(count-start,round(.012*RATE));age=np.arange(length)/RATE
        burst=rng.standard_normal(length)*np.exp(-age*600)
        clicks[start:start+length]+=burst*(.25+onset*2)
    envelope=np.minimum(1,t/.004)*np.minimum(1,(DURATION-t)/.018)*(.35+.65*t/DURATION)
    audio=(noise*.12+buzz+clicks)*envelope;audio=np.tanh(audio*1.6)
    audio*=10**(-9/20)/max(1e-9,float(np.max(np.abs(audio))))
    pcm=np.rint(audio*32767).astype('<i2');path=ROOT/'assets/audio/m16-laser-charge-v1.wav'
    with wave.open(str(path),'wb') as output:
        output.setnchannels(1);output.setsampwidth(2);output.setframerate(RATE);output.writeframes(pcm.tobytes())
    report=dict(file=str(path),duration=DURATION,rate=RATE,channels=1,peak_dbfs=round(20*math.log10(float(np.max(np.abs(audio))))),
                rms_dbfs=round(20*math.log10(float(np.sqrt(np.mean(audio**2)))),2),lead_before_shot=.32)
    (ROOT/'assets/audio/m16-laser-charge-v1.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))

if __name__=='__main__':prepare()
