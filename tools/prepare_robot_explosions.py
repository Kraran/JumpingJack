"""Bake the approved C-v2 master into four runtime Ogg files and a level comparison.

Only development requires imageio-ffmpeg. Runtime uses pygame's preloaded sounds.
"""
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import imageio_ffmpeg
from jumpingjack.robot_explosions import PROFILES

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets/audio'
FF=imageio_ffmpeg.get_ffmpeg_exe()


def run(args):
    result=subprocess.run([FF,'-hide_banner','-nostdin',*map(str,args)],capture_output=True)
    if result.returncode:raise RuntimeError(result.stderr.decode(errors='replace')[-2500:])
    return result


def prepare():
    source=ASSETS/'robot-explosion-metal-master-v1.wav'
    observations=[];inputs=[];filters=[]
    for index,(kind,profile) in enumerate(PROFILES.items()):
        path=ASSETS/f'robot-explosion-{kind}-v1.ogg'
        fade=min(.10,profile.duration*.20)
        effects=(f'asetrate={round(48000*profile.pitch)},aresample=48000,atrim=duration={profile.duration},'
                 f'afade=t=out:st={profile.duration-fade}:d={fade}')
        run(['-y','-i',source,'-af',effects,'-ar','48000','-ac','2','-c:a','libvorbis','-q:a','5','-map_metadata','-1',path])
        inputs+=['-i',path]
        filters.append(f'[{index}:a]volume={profile.gain},apad,atrim=duration=2[a{index}]')
        observations.append({'enemy':kind,'duration':profile.duration,'gain':profile.gain,
                             'pitch':profile.pitch,'asset':path.name})
    filters.append(''.join(f'[a{i}]' for i in range(len(PROFILES)))+f'concat=n={len(PROFILES)}:v=0:a=1[out]')
    comparison=ROOT/'output/robot-explosions-integrated-comparison.mp3'
    run(['-y',*inputs,'-filter_complex',';'.join(filters),'-map','[out]','-c:a','libmp3lame','-b:a','256k',comparison])
    report={'master':source.name,'source_design':'Approved C-v2 metallic casing rupture',
            'global_sfx_volume':'Multiplied by per-enemy gain at runtime','profiles':observations}
    (ROOT/'output/robot-explosions-preparation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':prepare()
