"""Bake Jenny's voice from the three clean hero masters, including cave tails."""
import numpy as np
from prepare_cave_reverb import RATE as CAVE_RATE,impulse,reverberate
from prepare_pylon_sound import ROOT,RATE,run


AUDIO=ROOT/'assets/audio'
# Pitch ratio and vocal-tract resonance ratio are deliberately independent.
VOICES={'crocodile':(1.265,1.155),'pit':(1.395,1.215),'fire':(1.41,1.21)}
PITCH_TRIM=2**(1/12)  # One semitone higher, keeping the same vocal resonances.


def decode(path,rate,filters='anull'):
    raw=run(['-i',path,'-af',filters,'-ac',2,'-ar',rate,'-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2).astype(float)


def encode(path,samples,rate):
    run(['-y','-f','f32le','-ar',rate,'-ac',2,'-i','-','-map_metadata','-1',
         '-c:a','libvorbis','-q:a',6,path],samples.astype('<f4').tobytes())
    audio=decode(path,rate)
    peak=np.max(np.abs(audio))
    assert abs(len(samples)-len(audio))<=rate*.003 and peak<.85
    assert np.max(np.abs(audio[-96:]))<.001
    print(f'{path.name}  {len(audio)/rate:.3f}s  peak {peak:.3f}')


def prepare():
    response=impulse()
    for effect,(pitch,resonance) in VOICES.items():
        master=AUDIO/f'hero-{effect}-death-master-v1.wav'
        original=decode(master,RATE)
        seconds=len(original)/RATE
        # Pad both sides so the time stretch keeps the initial consonant and decay.
        filters=(f'adelay=120:all=1,apad=pad_dur=0.25,asetrate={round(RATE*resonance)},aresample={RATE},'
                 f'rubberband=tempo={1/resonance}:pitch={pitch*PITCH_TRIM/resonance}:formant=preserved:'
                 f'pitchq=quality:channels=together:transients=mixed,atrim=start=0.12:duration={seconds},'
                 'highpass=f=135,equalizer=f=430:t=o:w=1:g=-1.5,afade=t=in:d=0.004,'
                 f'afade=t=out:st={seconds-.075}:d=0.075')
        voice=decode(master,RATE,filters)
        voice*=min(.58/np.max(np.abs(voice)),np.sqrt(np.mean(original**2)/np.mean(voice**2)))
        path=AUDIO/f'jenny-{effect}-death-v1.ogg'
        encode(path,voice,RATE)
        if effect in ('fire','pit'):
            cave=reverberate(decode(path,CAVE_RATE),response)
            encode(AUDIO/'cave'/path.name,cave,CAVE_RATE)


if __name__=='__main__':prepare()
