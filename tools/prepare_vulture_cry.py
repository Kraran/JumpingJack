"""Extract the central cry from the user's recording without changing its pitch."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from prepare_pylon_sound import ROOT,RATE,run

START=7.78
END=10.98


def prepare(source):
    source=Path(source);fingerprint=hashlib.sha256(source.read_bytes()).hexdigest()
    decode=['-ar',RATE,'-ac','2','-f','f32le','-']
    filters=f'atrim=start={START}:end={END},asetpts=PTS-STARTPTS,highpass=f=120,lowpass=f=10000,acompressor=threshold=0.15:ratio=1.6:attack=5:release=90'
    samples=np.frombuffer(run(['-i',source,'-af',filters,*decode]),dtype='<f4').reshape(-1,2).astype(np.float64)
    samples-=samples.mean(axis=0)
    attack=round(.008*RATE);release=round(.45*RATE)
    samples[:attack]*=np.linspace(0,1,attack)[:,None]
    samples[-release:]*=np.linspace(1,0,release)[:,None]**2
    samples*=.38/max(float(np.max(np.abs(samples))),1e-9)
    master=ROOT/'assets/audio/vulture-dive-cry-master-v1.wav'
    runtime=ROOT/'assets/audio/vulture-dive-cry-v1.ogg'
    run(['-y','-f','f32le','-ar',RATE,'-ac','2','-i','-','-map_metadata','-1','-c:a','pcm_s24le',master],samples.astype('<f4').tobytes())
    run(['-y','-i',master,'-map_metadata','-1','-c:a','libvorbis','-q:a','6',runtime])
    run(['-y','-i',runtime,'-c:a','libmp3lame','-b:a','256k',ROOT/'output/vulture-dive-cry-demo-v1.mp3'])
    decoded=np.frombuffer(run(['-i',runtime,*decode]),dtype='<f4').reshape(-1,2)
    report=dict(source=source.name,source_sha256=fingerprint,source_unchanged=fingerprint==hashlib.sha256(source.read_bytes()).hexdigest(),
                trim_start=START,trim_end=END,tempo_factor_pitch_preserved=1.,decoded_seconds=len(decoded)/RATE,
                peak=float(np.max(np.abs(decoded))),end_peak=float(np.max(np.abs(decoded[-96:]))),runtime=runtime.name)
    assert report['source_unchanged'] and np.isfinite(decoded).all()
    assert report['peak']<.6 and report['end_peak']<.001
    (ROOT/'output/vulture-dive-cry-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('source',type=Path)
    prepare(parser.parse_args().source)
