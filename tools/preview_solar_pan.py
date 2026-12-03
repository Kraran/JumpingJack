"""Audition the game's solar stereo sweep: center-to-right, then center-to-left."""
import numpy as np
from prepare_pylon_sound import ROOT,RATE,run
from jumpingjack.solar import SolarRay,WINDUP
from jumpingjack.spatial_audio import stereo_gains


raw=run(['-i',ROOT/'assets/audio/solar-ray-user-v1.ogg','-ar',RATE,'-ac','2','-f','f32le','-'])
audio=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
demo=np.zeros((round(2.6*RATE),2),dtype='<f4')
for face,at in ((1,.25),(-1,1.5)):
    ray=SolarRay();ray.powered=True;ray.facing=face
    gains=[]
    for sample in range(len(audio)):
        ray.visual_elapsed=WINDUP+sample/RATE
        gains.append(stereo_gains(ray.sound_pan().value,0.,1.))
    index=round(at*RATE);demo[index:index+len(audio)]=audio*np.asarray(gains,dtype='<f4')
run(['-y','-f','f32le','-ar',RATE,'-ac','2','-i','-','-c:a','libmp3lame','-b:a','256k',
     ROOT/'output/solar-directional-pan-demo.mp3'],demo.tobytes())
