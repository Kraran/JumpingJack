"""Optimise les voix d'un boss pour le jeu.

Usage : python tools/prepare_boss_voices.py sobek DOSSIER_SOURCE
Le dossier source contient les enregistrements bruts dont le nom commence
comme dans SOURCES (« Sobek intro.ogg », « Ares 60_grave_echo.ogg »…).
Pour chaque réplique :
silence retiré au début et à la fin, volume ramené à -16 LUFS avec un pic
réel sous -1,5 dBTP (même niveau perçu pour toutes les répliques, sans
écrêtage au décodage), fondus de 10 ms et 40 ms, Vorbis qualité 3. La
fréquence et le nombre de canaux de la source sont gardés : une voix mono
reste mono (moitié moins lourde, rien à perdre). Les fichiers vont dans assets/audio
sous le nom <boss>-voice-<réplique>-v1.ogg.
"""
import json,os,re,subprocess,sys
from pathlib import Path
import imageio_ffmpeg

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'assets'/'audio'
sys.path.insert(0,str(ROOT));os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
from jumpingjack.boss_voices import SHARED_LINES  # noqa: E402
SOURCES={'intro':'{name} intro','fury60':'{name} 60','fury30':'{name} 30',
         'defeat':'{name} Defaite','victory':'{name} Victoire'}
TARGET=dict(I=-16.,TP=-1.5,LRA=11.)
# Lines outside the fight, used only when their recording is in the folder.
# Hades calls from afar as the hero lands in his first stage: quieter (-22).
EXTRA={'hades':{'distant':('Hades Special intro lointaine',-22.)}}
TRIM=('silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,'
      'areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.15,areverse')


def ffmpeg(*args):
    return subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-nostdin',*args],
                          capture_output=True,text=True,check=True)


def measure(path,lufs):
    norm='loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json'.format(**dict(TARGET,I=lufs))
    log=ffmpeg('-i',str(path),'-af',f'{TRIM},{norm}','-f','null','-').stderr
    return json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}',log).group())


def source_format(path):
    log=ffmpeg('-i',str(path),'-f','null','-').stderr
    stream=re.search(r'Audio: \w+, (\d+) Hz, (mono|stereo)',log)
    return int(stream[1]),1 if stream[2]=='mono' else 2


def find_source(folder,prefix):
    # « Ares 60 » must not match « Ares 600 » : the prefix ends the name or is followed by a separator.
    found=[path for path in sorted(Path(folder).glob('*.ogg'))
           if re.fullmatch(re.escape(prefix.lower())+r'([ _\-.].*)?',path.stem.lower())]
    if len(found)!=1:raise SystemExit(f'{prefix} : {len(found)} fichier(s) trouvé(s) dans {folder}')
    return found[0]


def encode(source,target,lufs=TARGET['I']):
    rate,channels=source_format(source)
    stats=measure(source,lufs)
    norm=('loudnorm=I={I}:TP={TP}:LRA={LRA}:linear=true'.format(**dict(TARGET,I=lufs))+
          f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
          f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
          f":offset={stats['target_offset']}")
    # loudnorm works at 192 kHz: fades go last, after the resampling.
    chain=f'{TRIM},{norm},aresample={rate},afade=t=in:d=0.01,areverse,afade=t=in:d=0.04,areverse'
    ffmpeg('-y','-i',str(source),'-vn','-af',chain,'-ac',str(channels),'-ar',str(rate),'-c:a','libvorbis','-q:a','3',
           '-map_metadata','-1',str(target))
    probe=ffmpeg('-i',str(target),'-af','ebur128=peak=true','-f','null','-').stderr
    loudness=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',probe)[-1])
    duration=re.search(r'Duration: (\d+):(\d+):([\d.]+)',ffmpeg('-i',str(target),'-f','null','-').stderr)
    seconds=int(duration[1])*3600+int(duration[2])*60+float(duration[3])
    return dict(file=target.name,source=source.name,rate=rate,channels=channels,seconds=round(seconds,2),
                bytes_before=source.stat().st_size,bytes_after=target.stat().st_size,lufs=loudness)


def prepare(boss,source_dir):
    report={}
    for line,pattern in SOURCES.items():
        # One recording for two moments (« Pyroclaste intro et Victoire ») : one file.
        if line in SHARED_LINES.get(boss,{}):continue
        source=find_source(source_dir,pattern.format(name=boss.capitalize()))
        report[line]=encode(source,OUT/f'{boss}-voice-{line}-v1.ogg')
    for line,(pattern,lufs) in EXTRA.get(boss,{}).items():
        try:source=find_source(source_dir,pattern)
        except SystemExit:continue
        report[line]=encode(source,OUT/f'{boss}-voice-{line}-v1.ogg',lufs)
    print(json.dumps(report,indent=2,ensure_ascii=False))
    return report


if __name__=='__main__':
    if len(sys.argv)!=3:sys.exit(__doc__)
    prepare(sys.argv[1].lower(),sys.argv[2])
