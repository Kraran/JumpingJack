"""Adapt the user-provided pylone.mp3 to the checkpoint activation animation."""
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
from jumpingjack.obelisk import ACTIVATION_TIME

RATE=48000


def run(args,data=None):
    result=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-nostdin',*map(str,args)],
                          input=data,capture_output=True)
    if result.returncode:raise RuntimeError(result.stderr.decode(errors='replace')[-2500:])
    return result.stdout


def prepare(source,duration=ACTIVATION_TIME,stem='pylon-activation',fade_in=.012,fade_out=.04,source_end=None,tone_filters=()):
    source=Path(source);fingerprint=hashlib.sha256(source.read_bytes()).hexdigest()
    decode=['-map','0:a:0','-vn','-ar',RATE,'-ac','2','-f','f32le','-']
    original=np.frombuffer(run(['-i',source,*decode]),dtype='<f4').reshape(-1,2)
    excerpt=original if source_end is None else original[:round(source_end*RATE)]
    blocks=excerpt[:len(excerpt)//240*240].reshape(-1,240,2)
    rms=np.sqrt(np.mean(blocks**2,axis=(1,2)))
    peaks=np.max(np.abs(blocks),axis=(1,2))
    start=max(0,int(np.flatnonzero(rms>rms.max()*.04)[0])*.005-.015)
    end=min(len(excerpt)/RATE,(int(np.flatnonzero(peaks>10**(-45/20))[-1])+1)*.005+.01)
    tempo=(end-start)/duration
    factors=[];remaining=tempo
    while remaining>2:factors.append(2);remaining/=2
    while remaining<.5:factors.append(.5);remaining/=.5
    factors.append(remaining)
    filters=[f'atrim=start={start}:end={end}','asetpts=PTS-STARTPTS']
    filters.extend(f'atempo={factor}' for factor in factors)
    filters.extend(['highpass=f=35',*tone_filters,'acompressor=threshold=0.06:ratio=1.8:attack=8:release=60',
                    'apad',f'atrim=duration={duration}'])
    raw=run(['-i',source,'-af',','.join(filters),*decode])
    audio=np.frombuffer(raw,dtype='<f4').reshape(-1,2).astype(np.float64)
    audio-=np.mean(audio,axis=0)
    attack=round(fade_in*RATE);release=round(fade_out*RATE)
    audio[:attack]*=np.linspace(0,1,attack)[:,None]
    audio[-release:]*=np.linspace(1,0,release)[:,None]**2
    audio*=.38/max(np.max(np.abs(audio)),1e-9)
    audio=audio.astype('<f4')
    assets=ROOT/'assets/audio'
    master=assets/f'{stem}-master-v1.wav';runtime=assets/f'{stem}-v1.ogg'
    inputs=['-f','f32le','-ar',RATE,'-ac','2','-i','-']
    run(['-y',*inputs,'-map_metadata','-1','-c:a','pcm_s24le',master],audio.tobytes())
    run(['-y','-i',master,'-map_metadata','-1','-c:a','libvorbis','-q:a','6',runtime])
    decoded=np.frombuffer(run(['-i',runtime,*decode]),dtype='<f4').reshape(-1,2)
    assert np.isfinite(decoded).all() and np.max(np.abs(decoded))<.6
    assert abs(len(decoded)/RATE-duration)<.003
    assert np.max(np.abs(decoded[-96:]))<.001
    demo=np.zeros((round((duration+.5)*RATE),2),dtype='<f4')
    offset=round(.2*RATE);demo[offset:offset+len(decoded)]=decoded
    run(['-y',*inputs,'-c:a','libmp3lame','-b:a','256k',ROOT/f'output/{stem}-demo-v1.mp3'],demo.tobytes())
    assert fingerprint==hashlib.sha256(source.read_bytes()).hexdigest()
    report={'source':source.name,'source_sha256':fingerprint,'source_unchanged':True,
            'source_seconds':len(original)/RATE,'trim_start':start,'trim_end':end,
            'tempo_factor_pitch_preserved':tempo,'animation_seconds':duration,
            'decoded_seconds':len(decoded)/RATE,'peak':float(np.max(np.abs(decoded))),
            'end_peak':float(np.max(np.abs(decoded[-96:]))),'runtime':runtime.name,'tone_filters':list(tone_filters),
            'runtime_bytes':runtime.stat().st_size}
    (ROOT/f'output/{stem}-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='?',type=Path,default=ROOT/'reference/audio/pylone.mp3')
    prepare(parser.parse_args().source)
