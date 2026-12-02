"""Pitch-preserving edit of the supplied flamethrower sound; original intact."""
import json,hashlib,subprocess,wave,math
from pathlib import Path
import numpy as np
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parents[1];RATE=48000;DURATION=1.53

def run(args,data=None):
    return subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-nostdin',*args],input=data,capture_output=True,check=True).stdout

def prepare():
    source=ROOT/'reference/audio/pyroclaste-flame-user-v1.m4a';digest=hashlib.sha256(source.read_bytes()).hexdigest()
    stereo=np.frombuffer(run(['-i',str(source),'-map','0:a:0','-vn','-ar',str(RATE),'-ac','2','-f','f32le','-']),dtype='<f4').reshape(-1,2)
    mono=stereo.mean(axis=1);block=240;usable=len(mono)//block*block
    levels=np.sqrt(np.mean(mono[:usable].reshape(-1,block)**2,axis=1));maximum=levels.max()
    start=max(0,int(np.flatnonzero(levels>maximum*.08)[0])*block-round(.006*RATE))
    stop=min(len(mono),(int(np.flatnonzero(levels>maximum*.05)[-1])+1)*block+round(.055*RATE))
    # Fit the 1.45-second emission with an 80ms natural release. Two tempo
    # stages preserve the original pitch and avoid an over-2x skip operation.
    tempo=(stop-start)/RATE/DURATION;factor=math.sqrt(tempo)
    filters=f'highpass=f=65,lowpass=f=12000,equalizer=f=180:t=q:w=0.8:g=1.5,equalizer=f=3400:t=q:w=0.8:g=-2,acompressor=threshold=0.12:ratio=1.8:attack=6:release=90,atempo={factor:.9f},atempo={factor:.9f}'
    processed=np.frombuffer(run(['-f','f32le','-ar',str(RATE),'-ac','1','-i','-','-af',filters,'-f','f32le','-'],mono[start:stop].astype('<f4').tobytes()),dtype='<f4').astype(float)
    count=round(DURATION*RATE);processed=processed[:count];processed=np.pad(processed,(0,count-len(processed)))
    processed-=processed.mean();processed*=10**(-8/20)/max(1e-9,float(np.max(np.abs(processed))))
    attack=round(.005*RATE);release=round(.08*RATE)
    processed[:attack]*=np.linspace(0,1,attack);processed[-release:]*=np.linspace(1,0,release)
    target=ROOT/'assets/audio/pyroclaste-flame-user-v1.wav'
    with wave.open(str(target),'wb') as output:
        output.setnchannels(1);output.setsampwidth(2);output.setframerate(RATE);output.writeframes(np.rint(processed*32767).astype('<i2').tobytes())
    report=dict(source=str(source.relative_to(ROOT)),source_sha256=digest,original_duration=len(stereo)/RATE,
                original_peak_dbfs=round(float(20*np.log10(abs(stereo).max())),2),stereo_correlation=round(float(np.corrcoef(stereo.T)[0,1]),6),
                trim_start=start/RATE,trim_stop=stop/RATE,tempo=tempo,pitch_preserved=True,filters=filters,
                file=str(target.relative_to(ROOT)),duration=DURATION,rate=RATE,channels=1,format='PCM signed 16-bit',
                peak_dbfs=round(float(20*np.log10(abs(processed).max())),2),rms_dbfs=round(float(20*np.log10(np.sqrt(np.mean(processed**2)))),2),
                bytes=target.stat().st_size,decoded_memory_reduction_percent=round(100*(1-count/(len(stereo)*2)),1))
    assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
    (ROOT/'assets/audio/pyroclaste-flame-user-v1.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))

if __name__=='__main__':prepare()
