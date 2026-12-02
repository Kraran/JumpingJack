"""Edit the three user-supplied Imagine clips into a standalone opening film."""
from pathlib import Path
import json
import subprocess

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / 'output/intro-film-v1'
FF = imageio_ffmpeg.get_ffmpeg_exe()
INPUT = Path.home() / 'Downloads'


def run(args):
    result = subprocess.run([FF, '-hide_banner', '-nostdin', '-y', *map(str, args)], capture_output=True)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors='replace')[-6000:])
    return result


def title():
    # Native typesetting, at delivery resolution; no raster artwork is retouched.
    mask = Image.new('L', (1920, 1080))
    pen = ImageDraw.Draw(mask)
    font = ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf', 136)
    pen.text((960, 218), 'JUMPING JACK', font=font, anchor='mm', fill=255, stroke_width=1)
    gold = Image.new('RGBA', mask.size)
    draw = ImageDraw.Draw(gold)
    for y in range(1080):
        phase = max(0, min(1, (y-145)/150))
        color = tuple(int(a+(b-a)*phase) for a,b in zip((255,244,201),(192,126,42)))
        draw.line((0,y,1920,y), fill=(*color,255))
    gold.putalpha(mask)
    shadow_mask = mask.filter(ImageFilter.GaussianBlur(9))
    shadow = Image.new('RGBA', mask.size, (21,27,33,0))
    shadow.putalpha(shadow_mask)
    canvas = Image.new('RGBA', mask.size)
    canvas.alpha_composite(shadow, (0,5))
    canvas.alpha_composite(gold)
    draw = ImageDraw.Draw(canvas)
    draw.line((642,312,1278,312), fill=(243,210,143,240), width=2)
    draw.polygon([(960,304),(968,312),(960,320),(952,312)],fill=(255,235,181,255))
    font = ImageFont.truetype('C:/Windows/Fonts/georgia.ttf', 34)
    draw.text((960,362), 'LES SABLES D’HORUS', font=font, anchor='mm',
              fill=(255,245,214,255), stroke_width=1, stroke_fill=(35,43,47,150))
    canvas.save(WORK / 'title.png')


def build():
    WORK.mkdir(parents=True,exist_ok=True)
    title()
    shots = [('B-atlas-cinq-mondes',6.4,1.075),
             ('A-appel-horus',7.0,1.175),
             ('C-grand-saut',8.8,1.10)]
    for index,(name,duration,speed) in enumerate(shots):
        vf=(f'trim=start=0:end=5.958333,setpts={speed}*(PTS-STARTPTS),'
            'scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,'
            'crop=1920:1080,setsar=1,fps=24,'
            'eq=contrast=1.015:saturation=0.98,'
            f'tpad=stop_mode=clone:stop_duration=3,trim=duration={duration},setpts=PTS-STARTPTS')
        run(['-v','error','-i',INPUT/(name+'.mp4'),'-map','0:v:0','-vf',vf,
             '-an','-c:v','libx264','-crf','16','-preset','fast','-pix_fmt','yuv420p',
             '-threads','4',WORK/f'shot-{index}.mp4'])
        print(f'Prepared shot {index+1}/3',flush=True)
    graph=(
        '[0:v][1:v]xfade=transition=fade:duration=0.8:offset=5.6[v01];'
        '[v01][2:v]xfade=transition=fade:duration=0.4:offset=12.2,'
        'fade=t=in:st=0:d=0.75[film];'
        '[3:v]format=rgba,fade=t=in:st=16.1:d=1.1:alpha=1[title];'
        '[film][title]overlay=0:0:format=auto,'
        'fade=t=out:st=20.1:d=0.9,format=yuv420p[v];'
        '[4:a]atrim=start=0:end=21,asetpts=PTS-STARTPTS,'
        'loudnorm=I=-16:TP=-1.5:LRA=11,'
        'afade=t=in:st=0:d=0.7,afade=t=out:st=18.8:d=2.2[a]')
    target=ROOT/'output/JumpingJack-Intro-v1.mp4'
    run(['-v','error','-filter_complex_threads','1',
         '-i',WORK/'shot-0.mp4','-i',WORK/'shot-1.mp4','-i',WORK/'shot-2.mp4',
         '-loop','1','-framerate','24','-i',WORK/'title.png',
         '-i',ROOT/'JumpingJack - The Lone Flyer.m4a',
         '-filter_complex',graph,'-map','[v]','-map','[a]','-t','21',
         '-c:v','libx264','-preset','slow','-crf','18','-threads','4',
         '-c:a','aac','-b:a','256k','-ar','48000','-ac','2',
         '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
         '-map_metadata','-1','-metadata','title=JumpingJack — Les sables d’Horus',
         '-movflags','+faststart',target])
    print('Encoded film',flush=True)
    run(['-v','error','-i',target,'-f','null','-'])
    run(['-v','error','-ss','18.6','-i',target,'-frames:v','1',
         ROOT/'output/JumpingJack-Intro-v1-cover.jpg'])
    run(['-v','error','-i',target,'-vf','fps=1/2,scale=384:216,tile=4x3',
         '-frames:v','1',WORK/'montage-contact.jpg'])
    report={'file':str(target),'duration':21,'resolution':[1920,1080],'fps':24,
            'source_resolution':[1248,704],'video':'H.264','audio':'AAC stereo 48 kHz',
            'music':'JumpingJack - The Lone Flyer.m4a, original, seconds 0–21',
            'source_clip_audio':'discarded','full_decode':'passed',
            'timeline':[{'clip':'B','start':0,'end':6.4},
                        {'clip':'A','start':5.6,'end':12.6},
                        {'clip':'C','start':12.2,'end':21},
                        {'title':'JUMPING JACK / LES SABLES D’HORUS','start':16.1,'end':21}],
            'source_files':'read only; no changes to game, settings or saves'}
    (WORK/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)


if __name__=='__main__':
    build()
