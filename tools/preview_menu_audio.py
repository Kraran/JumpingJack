"""Preview the adapted Fluvial Strike palette: movement, accept, back, denied."""
from array import array
from prepare_pylon_sound import ROOT,run
from jumpingjack.menu_audio import samples

RATE=44100
demo=array('h',[0])*(RATE*2*2)
for kind,start in (('move',.15),('move',.3),('move',.45),('confirm',.75),('back',1.15),('denied',1.55)):
    audio=samples(kind,RATE,2);offset=round(start*RATE)*2
    demo[offset:offset+len(audio)]=audio
run(['-y','-f','s16le','-ar',RATE,'-ac','2','-i','-','-c:a','libmp3lame','-b:a','256k',
     ROOT/'output/menu-audio-fluvial-demo.mp3'],demo.tobytes())
