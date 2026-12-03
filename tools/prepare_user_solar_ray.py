"""Adapt the user's Rayon.mp3 to the existing visible solar-ray timeline.

The original stays untouched; tempo adjustment preserves pitch. No new noise,
oscillator, synthetic effect or other recording is mixed into this version.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import imageio_ffmpeg
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from jumpingjack.plasma_fx import FX_DURATION
from jumpingjack.solar import WINDUP

RATE=48000
FF=imageio_ffmpeg.get_ffmpeg_exe()


def run(args,data=None):
    result=subprocess.run([FF,'-hide_banner','-nostdin',*map(str,args)],input=data,capture_output=True)
    if result.returncode:raise RuntimeError(result.stderr.decode(errors='replace')[-2500:])
    return result


def prepare(source):
    source=Path(source);source_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    decoded=run(['-i',source,'-map','0:a:0','-vn','-ar',RATE,'-ac','2','-f','f32le','-']).stdout
    original=np.frombuffer(decoded,dtype='<f4').reshape(-1,2)
    frames=original[:len(original)//240*240].reshape(-1,240,2)
    rms=np.sqrt(np.mean(frames**2,axis=(1,2)))
    peaks=np.max(np.abs(frames),axis=(1,2))
    start=max(0,int(np.flatnonzero(rms>rms.max()*.16)[0])*240/RATE-.025)
    end=min(len(original)/RATE,(int(np.flatnonzero(peaks>10**(-42/20))[-1])+1)*240/RATE+.005)
    duration=FX_DURATION-WINDUP;tempo=(end-start)/duration
    filters=(f'atrim=start={start}:end={end},asetpts=PTS-STARTPTS,atempo={tempo},'
             'highpass=f=32,acompressor=threshold=0.07:ratio=2.5:attack=6:release=40:makeup=1,'
             f'apad,atrim=duration={duration}')
    shaped=run(['-i',source,'-map','0:a:0','-vn','-af',filters,'-ar',RATE,'-ac','2','-f','f32le','-']).stdout
    audio=np.frombuffer(shaped,dtype='<f4').reshape(-1,2).astype(np.float64)
    time=np.arange(len(audio))/RATE
    # Support the recorded breath after the initial burst, keeping its own texture.
    ride=np.interp(time,[0,.08,.20,.32,duration],[1,1,1.7,3.,3.])
    audio*=ride[:,None]
    audio-=np.mean(audio,axis=0)
    audio[:96]*=np.linspace(0,1,96)[:,None]
    release=np.cos(np.clip((time-(duration-.018-.065))/.065,0,1)*np.pi/2)**2
    audio*=release[:,None]
    audio[-1200:]*=np.linspace(1,0,1200)[:,None]**2
    audio*=.40/max(np.max(np.abs(audio)),1e-9)
    audio=audio.astype('<f4')
    assets=ROOT/'assets/audio';wav=assets/'solar-ray-user-master-v1.wav';ogg=assets/'solar-ray-user-v1.ogg'
    inputs=['-f','f32le','-ar',RATE,'-ac','2','-i','-']
    run(['-y',*inputs,'-map_metadata','-1','-c:a','pcm_s24le',wav],audio.tobytes())
    run(['-y','-i',wav,'-map_metadata','-1','-c:a','libvorbis','-q:a','6',ogg])
    result=run(['-i',ogg,'-ar',RATE,'-ac','2','-f','f32le','-']).stdout
    result=np.frombuffer(result,dtype='<f4').reshape(-1,2)
    early=result[round(.08*RATE):round(.18*RATE)]
    late=result[round(.26*RATE):round(.36*RATE)]
    ratio=float(np.sqrt(np.mean(late**2))/np.sqrt(np.mean(early**2)))
    assert np.isfinite(result).all() and np.max(np.abs(result))<.6
    assert abs(len(result)/RATE-duration)<.003
    assert ratio>.6,'Recorded breath must remain audible through the beam'
    demo=np.zeros((round(3.3*RATE),2),dtype='<f4')
    for at in (.25,1.25,2.25):
        index=round(at*RATE);demo[index:index+len(result)]+=result
    run(['-y',*inputs,'-c:a','libmp3lame','-b:a','256k',ROOT/'output/solar-ray-user-demo-v1.mp3'],demo.tobytes())
    assert hashlib.sha256(source.read_bytes()).hexdigest()==source_hash
    report={'source':source.name,'source_sha256':source_hash,'source_seconds':len(original)/RATE,
            'source_trim_start':start,'source_trim_end':end,'tempo_factor_pitch_preserved':tempo,
            'runtime':ogg.name,'duration':len(result)/RATE,'sound_starts_at':WINDUP,'visual_ends_at':FX_DURATION,
            'peak':float(np.max(np.abs(result))),'rms':float(np.sqrt(np.mean(result**2))),
            'end_peak':float(np.max(np.abs(result[-96:]))),'sustained_breath_ratio':ratio,
            'source_unchanged':True,'processing':'Silence/onset trim, pitch-preserving tempo, mild compression, breath support, short fades, level matched'}
    (ROOT/'output/user-solar-ray-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('source',nargs='?',type=Path,default=ROOT/'reference/audio/Rayon.mp3')
    prepare(parser.parse_args().source)
