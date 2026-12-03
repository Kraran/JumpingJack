"""Shape the user's fall scream with a receding voice and a short stereo reverb."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from prepare_pylon_sound import ROOT,RATE,run
from jumpingjack.hero_death import PIT_DURATION


def prepare(source):
    source=Path(source);fingerprint=hashlib.sha256(source.read_bytes()).hexdigest()
    decode=['-map','0:a:0','-vn','-ar',RATE,'-ac','2','-f','f32le','-']
    original=np.frombuffer(run(['-i',source,*decode]),dtype='<f4').reshape(-1,2)
    blocks=original[:len(original)//240*240].reshape(-1,240,2)
    rms=np.sqrt(np.mean(blocks**2,axis=(1,2)))
    start=max(0,int(np.flatnonzero(rms>rms.max()*.04)[0])*.005-.01)
    # Keep a natural vocal attack rather than squeezing the entire long scream.
    excerpt=PIT_DURATION*1.2
    filters=(f'atrim=start={start}:end={start+excerpt},asetpts=PTS-STARTPTS,atempo=1.2,'
             f'highpass=f=70,lowpass=f=6800,apad,atrim=duration={PIT_DURATION}')
    dry=np.frombuffer(run(['-i',source,'-af',filters,*decode]),dtype='<f4').reshape(-1,2).astype(np.float64)
    dry-=dry.mean(axis=0)
    time=np.arange(len(dry))/RATE
    dry*=np.minimum(1,time/.006)[:,None]
    dry*=np.cos(np.clip((time-.20)/(PIT_DURATION-.20),0,1)*np.pi/2)[:,None]**2
    total=PIT_DURATION+.25;frames=round(total*RATE)
    audio=np.zeros((frames,2));audio[:len(dry)]=dry
    # Diffuse reflections from this recording only; independent stereo walls.
    rng=np.random.default_rng(7318);fft_size=1<<(frames-1).bit_length()
    frequencies=np.fft.rfftfreq(fft_size,1/RATE)
    damping=1/np.sqrt(1+(frequencies/3200)**4)
    for channel in range(2):
        impulse=np.zeros(round(.35*RATE))
        for delay in np.linspace(.035,.34,90)+rng.uniform(-.002,.002,90):
            index=round(delay*RATE)
            impulse[index]+=rng.choice((-1.,1.))*np.exp(-delay/.11)*rng.uniform(.7,1.)
        impulse*=.38/np.sqrt(np.sum(impulse**2))
        wet=np.fft.irfft(np.fft.rfft(dry[:,channel],fft_size)*np.fft.rfft(impulse,fft_size)*damping,fft_size)
        audio[:,channel]+=wet[:frames]
    tail=round(.15*RATE)
    audio[-tail:]*=np.linspace(1,0,tail)[:,None]**2
    audio[-480:]*=np.linspace(1,0,480)[:,None]**2
    audio*=.38/max(np.max(np.abs(audio)),1e-9)
    audio=audio.astype('<f4')
    assets=ROOT/'assets/audio';stem='hero-pit-death'
    master=assets/f'{stem}-master-v1.wav';runtime=assets/f'{stem}-v1.ogg'
    inputs=['-f','f32le','-ar',RATE,'-ac','2','-i','-']
    run(['-y',*inputs,'-map_metadata','-1','-c:a','pcm_s24le',master],audio.tobytes())
    run(['-y','-i',master,'-map_metadata','-1','-c:a','libvorbis','-q:a','6',runtime])
    decoded=np.frombuffer(run(['-i',runtime,*decode]),dtype='<f4').reshape(-1,2)
    assert np.isfinite(decoded).all() and np.max(np.abs(decoded))<.6
    assert abs(len(decoded)/RATE-total)<.003
    assert np.max(np.abs(decoded[-96:]))<.001
    tail_rms=float(np.sqrt(np.mean(decoded[round(PIT_DURATION*RATE):round(.9*RATE)]**2)))
    assert tail_rms>1e-5,'The reverb must remain audible after the dry fall'
    demo=np.zeros((round((total+.5)*RATE),2),dtype='<f4')
    offset=round(.2*RATE);demo[offset:offset+len(decoded)]=decoded
    run(['-y',*inputs,'-c:a','libmp3lame','-b:a','256k',ROOT/f'output/{stem}-demo-v1.mp3'],demo.tobytes())
    assert fingerprint==hashlib.sha256(source.read_bytes()).hexdigest()
    report={'source':source.name,'source_sha256':fingerprint,'source_unchanged':True,
            'source_seconds':len(original)/RATE,'excerpt_start':start,'excerpt_seconds':excerpt,
            'tempo_factor_pitch_preserved':1.2,'animation_seconds':PIT_DURATION,'reverb_tail_seconds':.25,
            'decoded_seconds':len(decoded)/RATE,'peak':float(np.max(np.abs(decoded))),
            'end_peak':float(np.max(np.abs(decoded[-96:]))),'reverb_tail_rms':tail_rms,'runtime':runtime.name}
    (ROOT/f'output/{stem}-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('source',nargs='?',type=Path,default=ROOT/'reference/audio/chute.mp3')
    prepare(parser.parse_args().source)
