"""Bake an original dry pressure-air whoosh for the solar ray, without tonal beeps."""
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from jumpingjack.plasma_fx import FX_DURATION
from jumpingjack.solar import WINDUP
RATE=48000
FF=imageio_ffmpeg.get_ffmpeg_exe()


def filtered_noise(rng,count,low,high):
    data=rng.normal(0,1,count)
    frequencies=np.fft.rfftfreq(count,1/RATE)
    response=1/np.sqrt(1+(frequencies/high)**8)
    response*=1/np.sqrt(1+(low/np.maximum(frequencies,.01))**6)
    result=np.fft.irfft(np.fft.rfft(data)*response,n=count)
    return result/(np.sqrt(np.mean(result**2))+1e-12)


def run(args,data=None):
    result=subprocess.run([FF,'-hide_banner','-nostdin',*map(str,args)],input=data,capture_output=True)
    if result.returncode:raise RuntimeError(result.stderr.decode(errors='replace')[-2500:])
    return result


def prepare():
    rng=np.random.default_rng(271126)
    duration=FX_DURATION-WINDUP
    count=round(duration*RATE);t=np.arange(count)/RATE
    # One almost silent visual frame at the end absorbs Vorbis block ringing.
    release=np.cos(np.clip((t-(duration-.018-.085))/.085,0,1)*np.pi/2)**2
    def sustain(attack):return (1-np.exp(-t/attack))*release
    # Keep pressurized air alive through the plasma's visible tail, rather than
    # extending a short burst with silence. The last 85 ms follow its extinction.
    air=filtered_noise(rng,count,1100,12000)*sustain(.008)*.85
    body=filtered_noise(rng,count,150,2900)*sustain(.014)*.83
    pressure=filtered_noise(rng,count,48,650)*sustain(.018)*.40
    turbulence=np.interp(t,np.linspace(0,duration,25),rng.uniform(.85,1.12,25))
    center=(air+body+pressure)*turbulence
    left=filtered_noise(rng,count,800,9500)*sustain(.010)*.19
    right=filtered_noise(rng,count,800,9500)*sustain(.011)*.19
    audio=np.column_stack((center+left,center+right))
    audio-=np.mean(audio,axis=0)
    audio[:96]*=np.linspace(0,1,96)[:,None]
    fade_samples=round(.025*RATE)
    audio[-fade_samples:]*=np.linspace(1,0,fade_samples)[:,None]**2
    audio*=.40/np.max(np.abs(audio))
    audio=audio.astype('<f4')
    assets=ROOT/'assets/audio';wav=assets/'solar-whoosh-master-v2.wav';ogg=assets/'solar-whoosh-v2.ogg'
    inputs=['-f','f32le','-ar',RATE,'-ac','2','-i','-']
    run(['-y',*inputs,'-c:a','pcm_s24le',wav],audio.tobytes())
    run(['-y','-i',wav,'-map_metadata','-1','-c:a','libvorbis','-q:a','6',ogg])
    decoded=run(['-i',ogg,'-ar',RATE,'-ac','2','-f','f32le','-']).stdout
    decoded=np.frombuffer(decoded,dtype='<f4').reshape(-1,2)
    assert np.isfinite(decoded).all() and np.max(np.abs(decoded))<.6
    assert abs(len(decoded)/RATE-duration)<.003
    early=decoded[round(.08*RATE):round(.18*RATE)]
    late=decoded[round(.26*RATE):round(.36*RATE)]
    sustain_ratio=float(np.sqrt(np.mean(late**2))/np.sqrt(np.mean(early**2)))
    assert sustain_ratio>.6,'The whoosh must retain its air through the beam'
    assert np.max(np.abs(decoded[-96:]))<.001,'Clean extinction without an audible cutoff'
    demo=np.zeros((round(3.3*RATE),2),dtype='<f4')
    for start in (.25,1.25,2.25):
        index=round(start*RATE);demo[index:index+len(decoded)]+=decoded
    run(['-y',*inputs,'-c:a','libmp3lame','-b:a','256k',ROOT/'output/solar-whoosh-long-demo-v2.mp3'],demo.tobytes())
    report={'duration':len(decoded)/RATE,'sample_rate':RATE,'channels':2,'peak':float(np.max(np.abs(decoded))),
            'rms':float(np.sqrt(np.mean(decoded**2))),'end_peak':float(np.max(np.abs(decoded[-96:]))),
            'design':'Original layered turbulent air and pressure noise; sustained body through visible plasma, short extinction, no reverb or pitched oscillator',
            'runtime':ogg.name,'sound_starts_at':WINDUP,'visual_ends_at':FX_DURATION,
            'sustained_air_rms_ratio':sustain_ratio,'trigger':'Existing emission event after WINDUP, once per powered shot'}
    (ROOT/'output/solar-whoosh-v2-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':prepare()
