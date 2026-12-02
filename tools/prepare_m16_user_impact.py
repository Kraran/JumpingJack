"""Optimize the user's impact.mp3 without changing its original recording."""
import json,hashlib,subprocess,wave
from pathlib import Path
import numpy as np
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parents[1];RATE=48000;DURATION=.40

def run(args,data=None):
    result=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-nostdin',*args],input=data,capture_output=True,check=True)
    return result.stdout

def prepare():
    source=ROOT/'reference/audio/m16-impact-user-v1.mp3';original_sha=hashlib.sha256(source.read_bytes()).hexdigest()
    stereo=np.frombuffer(run(['-i',str(source),'-map','0:a:0','-vn','-ar',str(RATE),'-ac','2','-f','f32le','-']),dtype='<f4').reshape(-1,2)
    mono=stereo.mean(axis=1);block=240;levels=np.sqrt(np.mean(mono[:len(mono)//block*block].reshape(-1,block)**2,axis=1))
    first=int(np.flatnonzero(levels>levels.max()*.035)[0]);start=max(0,first*block-round(.003*RATE))
    trimmed=np.pad(mono[start:start+round(DURATION*RATE)],(0,max(0,round(DURATION*RATE)-len(mono[start:]))))
    filters='highpass=f=75,lowpass=f=10500,equalizer=f=2600:t=q:w=1:g=2,acompressor=threshold=0.09:ratio=2.2:attack=0.4:release=45:makeup=1.3'
    audio=np.frombuffer(run(['-f','f32le','-ar',str(RATE),'-ac','1','-i','-','-af',filters,'-f','f32le','-'],trimmed.astype('<f4').tobytes()),dtype='<f4').astype(float)
    audio=audio[:round(DURATION*RATE)];audio-=audio.mean();audio*=10**(-10/20)/max(1e-9,float(np.max(np.abs(audio))))
    attack=round(.0015*RATE);release=round(.035*RATE)
    audio[:attack]*=np.linspace(0,1,attack);audio[-release:]*=np.linspace(1,0,release)
    path=ROOT/'assets/audio/m16-laser-impact-user-v1.wav';pcm=np.rint(audio*32767).astype('<i2')
    with wave.open(str(path),'wb') as output:
        output.setnchannels(1);output.setsampwidth(2);output.setframerate(RATE);output.writeframes(pcm.tobytes())
    report=dict(source=str(source.relative_to(ROOT)),source_sha256=original_sha,original_duration=len(stereo)/RATE,
        trimmed_lead_seconds=start/RATE,duration=len(audio)/RATE,rate=RATE,channels=1,format='PCM signed 16-bit',
        filters=filters,peak_dbfs=round(20*np.log10(float(np.max(np.abs(audio)))),2),
        rms_dbfs=round(20*np.log10(float(np.sqrt(np.mean(audio**2)))),2),file=str(path.relative_to(ROOT)),bytes=path.stat().st_size)
    assert hashlib.sha256(source.read_bytes()).hexdigest()==original_sha
    (ROOT/'assets/audio/m16-laser-impact-user-v1.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))

if __name__=='__main__':prepare()
