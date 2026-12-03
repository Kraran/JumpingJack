"""Bake rigid kaiju parts, matching collision silhouettes and fire offline."""
import os,sys,json,math,random
from pathlib import Path
os.environ.setdefault('SDL_VIDEODRIVER','dummy');os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import pygame as pg
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from prepare_ares import rows
from jumpingjack.beetle import load_sheet
ROOT=Path(__file__).resolve().parents[1];ASSETS=ROOT/'assets/pyroclaste';CELL=(520,500)
HEAD_ANGLES=tuple(range(-36,37,3));GUARDS=25

def trimmed(image):
    alpha=image.getchannel('A');bounds=alpha.point(lambda x:255 if x>=32 else 0).getbbox()
    return image.crop(bounds),bounds

def rotate_part(image,pivot,angle,anchor):
    # Rotate about a fixed anatomical joint on an oversized offline canvas.
    temp=Image.new('RGBA',(1000,1000));temp.alpha_composite(image,(500-round(pivot[0]),500-round(pivot[1])))
    temp=temp.rotate(angle,Image.Resampling.BICUBIC,center=(500,500))
    return temp.crop((500-anchor[0],500-anchor[1],500-anchor[0]+520,500-anchor[1]+500))

def bake():
    pg.init();pg.display.set_mode((1,1))
    source=Image.open(ASSETS/'rig-source-v1.png').convert('RGBA')
    body,bb=trimmed(source.crop((0,0,900,1024)));body=body.resize((round(body.width*400/body.height),400),Image.Resampling.LANCZOS)
    base=Image.new('RGBA',CELL);base.alpha_composite(body,(100,80))
    head,hb=trimmed(source.crop((900,0,1536,425)))
    scale=210/head.width;head=head.resize((210,round(head.height*scale)),Image.Resampling.LANCZOS)
    # Measured joints and mouth in the original sheet, not bounding-box guesses per pose.
    head_pivot=((1260-900-hb[0])*scale,(350-hb[1])*scale)
    mouth_local=((1000-900-hb[0])*scale,(250-hb[1])*scale)
    neck=(222,137)
    arm,ab=trimmed(source.crop((900,425,1536,1024)));arm_scale=.40
    arm=arm.resize((round(arm.width*arm_scale),round(arm.height*arm_scale)),Image.Resampling.LANCZOS)
    arm_pivot=((1450-900-ab[0])*arm_scale,(500-425-ab[1])*arm_scale)
    base.save(ASSETS/'body.png')
    heads=[];mouths=[];arms=[]
    for angle in HEAD_ANGLES:
        heads.append(rotate_part(head,head_pivot,angle,neck))
        dx,dy=mouth_local[0]-head_pivot[0],mouth_local[1]-head_pivot[1];a=math.radians(angle)
        mouths.append([neck[0]+dx*math.cos(a)+dy*math.sin(a),neck[1]-dx*math.sin(a)+dy*math.cos(a)])
    for i in range(GUARDS):
        q=i/(GUARDS-1);q=q*q*(3-2*q)
        near=rotate_part(arm,arm_pivot,15-55*q,(282,170))
        far=rotate_part(arm,arm_pivot,15-55*q,(308,178))
        far_arr=np.array(far);far_arr[...,:3]=(far_arr[...,:3]*.66).astype('uint8');far=Image.fromarray(far_arr)
        # Both anatomical arms move together, so the far one never parries the open lane.
        near=Image.alpha_composite(far,near)
        cap=base.crop((200,195,264,259));mask=Image.new('L',(64,64));ImageDraw.Draw(mask).ellipse((1,1,63,63),fill=255)
        cap.putalpha(ImageChops.multiply(cap.getchannel('A'),mask));near.alpha_composite(cap,(250,138))
        arms.append(near)
    def bank(images,name):
        atlas=Image.new('RGBA',(520*8,500*math.ceil(len(images)/8)))
        for i,img in enumerate(images):atlas.alpha_composite(img,(i%8*520,i//8*500))
        atlas.save(ASSETS/name)
    bank(heads,'heads.png');bank(arms,'arms.png')
    frames={}
    for gi,arm_layer in enumerate(arms):
        guard_surface=pg.image.frombytes(arm_layer.tobytes(),CELL,'RGBA');sr,sb=rows(pg.mask.from_surface(guard_surface,128))
        for hi,head_layer in enumerate(heads):
            image=Image.alpha_composite(Image.alpha_composite(base,head_layer),arm_layer)
            surface=pg.image.frombytes(image.tobytes(),CELL,'RGBA');br,bounds=rows(pg.mask.from_surface(surface,128),True)
            frames[f'{gi}:{hi}']=dict(anchor=260,rows=sr,bounds=sb,body_rows=br,body_bounds=bounds)
            if hi==12 and gi in (0,24):image.save(ASSETS/('guard-low.png' if gi==0 else 'guard-high.png'))
    meta=dict(cell=CELL,foot=480,angles=HEAD_ANGLES,guards=GUARDS,mouths=mouths,frames=frames)
    (ASSETS/'geometry.json').write_text(json.dumps(meta,separators=(',',':')),encoding='utf-8')
    # Baked chest pulse follows painted luminous seams, with no rectangular halo.
    arr=np.array(base);mask=(arr[:,:,0]>arr[:,:,1]*1.65)&(arr[:,:,0]>135)
    yy,xx=np.indices((500,520));mask&=(yy>125)&(yy<290)&(xx<300)&(xx>140)
    glow=Image.new('RGBA',(520*8,500*2))
    for i in range(16):
        a=np.zeros_like(arr);a[:,:,:3]=(255,170,28);a[:,:,3]=(mask*(60+195*i/15)).astype('uint8')
        img=Image.fromarray(a);img=Image.alpha_composite(img.filter(ImageFilter.GaussianBlur(8)),img)
        glow.alpha_composite(img,(i%8*520,i//8*500))
    glow.save(ASSETS/'chest-glow.png')
    # Align generated ground seam exactly to the arena floor (975 native).
    plate=Image.open(ASSETS/'arena-source-v1.png').convert('RGB');w,h=plate.size;seam=round(h*.90)
    arena=Image.new('RGB',(1920,1080));arena.paste(plate.crop((0,0,w,seam)).resize((1920,975)),(0,0))
    arena.paste(plate.crop((0,seam,w,h)).resize((1920,105)),(0,975));arena.save(ASSETS/'arena.png')
    dais,_=trimmed(Image.open(ASSETS/'dais-source-v1.png').convert('RGBA'))
    dais.resize((780,150),Image.Resampling.LANCZOS).save(ASSETS/'dais.png')
    flame,_=trimmed(Image.open(ASSETS/'flame-source-v1.png').convert('RGBA'))
    # Fixed world-space width: the renderer crops the advancing front, never compresses fire to a wall.
    flame=flame.resize((1536,100),Image.Resampling.LANCZOS)
    flame_bank=Image.new('RGBA',(1536,128*16));fa=np.array(flame)
    for i in range(16):
        a=np.zeros((128,1536,4),dtype='uint8')
        for x in range(1536):
            offset=round(14+4*math.sin(x/70-i*math.tau/16)*x/1536)
            a[offset:offset+100,x]=fa[:,x]
        flame_bank.alpha_composite(Image.fromarray(a),(0,i*128))
    flame_bank.save(ASSETS/'flames.png')
    # A sustained rising inferno, distinct from M16's mechanical explosion.
    original=load_sheet(ROOT/'assets/robot-beetle-explosion-v1.png',4,4,1,True)
    fires=[Image.frombytes('RGBA',p.get_size(),pg.image.tobytes(p,'RGBA')).convert('RGBa').resize((640,650),Image.Resampling.LANCZOS).convert('RGBA') for p in original]
    rng=random.Random(2020);embers=[(rng.uniform(120,600),rng.uniform(100,300),rng.uniform(25,95)) for _ in range(75)]
    pages=[Image.new('RGBA',(720*4,720*4)) for _ in range(4)]
    for i in range(64):
        t=i/63*4.8;image=Image.new('RGBA',(720,720));fade=min(1.,t/.5,max(0.,(4.8-t)/1.3))
        for j in range(3):
            phase=min(14.99,max(0.,t-j*.18)/3.7*15);k=int(phase)
            f=Image.blend(fires[k].convert('RGBa'),fires[k+1].convert('RGBa'),phase-k).convert('RGBA')
            f.putalpha(f.getchannel('A').point(lambda a,fade=fade:round(a*fade*.75)))
            image.alpha_composite(f,(40+(j-1)*35,round(10+j*10)))
        d=ImageDraw.Draw(image)
        for x,speed,offset in embers:
            y=650-((t*speed+offset*4)%610);a=round(230*fade)
            d.line((x,y,x+2,y+7),fill=(255,190,60,a),width=2)
        if i==63:image=Image.new('RGBA',(720,720))
        pages[i//16].alpha_composite(image,(i%4*720,i%16//4*720))
    for i,page in enumerate(pages):page.save(ASSETS/f'inferno-{i}.png')
    print(json.dumps(dict(body_bounds=bb,head_bounds=hb,arm_bounds=ab,poses=len(frames),mouths=[mouths[0],mouths[12],mouths[-1]])))
    pg.quit()

if __name__=='__main__':bake()
