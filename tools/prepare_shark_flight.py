"""Bake articulated swimming and half of a yaw arc. Run from the repository root."""
from math import cos, sin, pi, tau
import numpy as np
from PIL import Image, ImageDraw
from prepare_shark import SOURCE, ROOT, LIGHTS, cell

SIZE = (360, 192)
SWIM = 40
TURN = 30


def swim(body, phase):
    # Two linked joints, with the caudal fin trailing the rear fuselage.
    y, x = np.indices((192,360), dtype=float)
    x += 20
    y -= 11
    for px, py, angle in ((145,92,.18*sin(phase)), (82,103,.23*sin(phase-1.1))):
        weight = np.clip((px+14-x)/28,0,1)
        a = angle*weight*weight*(3-2*weight)
        dx, dy = x-px, y-py
        x = px + dx*np.cos(a) + dy*np.sin(a)
        y = py - dx*np.sin(a) + dy*np.cos(a)
    return sample(body, x, y)


def sample(body, x, y):
    x = x.clip(0,398)
    y = y.clip(0,168)
    i, j = x.astype(int), y.astype(int)
    u, v = (x-i)[...,None], (y-j)[...,None]
    return ((body[j,i]*(1-u)+body[j,i+1]*u)*(1-v)
            + (body[j+1,i]*(1-u)+body[j+1,i+1]*u)*v).astype('uint8')


def turn(body, angle):
    # Horizontal sections of the hull. The nose wraps around to the far cheek.
    c, s = cos(angle), sin(angle)
    x = (np.arange(360*3)-1)/3-180
    tex = np.arange(400)
    coords = np.zeros((170,len(x)))
    for j, row in enumerate(body):
        occupied = np.flatnonzero(row[:,3]>100)
        if not len(occupied):
            continue
        tip = occupied[-1]
        radius = 49*max(0, 1-((j-76)/32)**2)**.5
        if tip < 250:
            radius = 0
        if radius == 0 and c < .22 and j>105:
            continue
        center = min(235,tip-1)
        # Sample a half ellipse densely around the snout.
        theta = np.linspace(0,pi,480)
        front = center+(tip-center)*np.sin(theta)
        near = tex[:center]
        depth = radius*np.clip((near-25)/(center-25),0,1) if radius else 0
        screen = np.r_[(near-200)*c-depth*s, (front-200)*c-radius*np.cos(theta)*s]
        source = np.r_[near,front]
        start = center if c*(center-25) < radius*s else 0
        end = screen.argmax()+1
        coords[j] = np.interp(x,screen[start:end],source[start:end],left=0,right=399)
    result = sample(body,coords,np.indices(coords.shape)[0])
    result = np.asarray(Image.fromarray(result).resize((360,170),Image.Resampling.LANCZOS)).copy()
    if c < .4:
        result[108:,:,3] = (result[108:,:,3]*max(0,(c-.22)/.18)).astype('uint8')
    frame = Image.new('RGBA',SIZE)
    # Project the paired pectoral fins outwards, behind the jaw.
    for sign in (-1,1):
        reach = 103*s
        fin = Image.new('RGBA',SIZE)
        draw = ImageDraw.Draw(fin)
        root = 180+int(14*c)
        for k, color in enumerate(('#1b252e','#939ea5','#414e58','#bfc4c3','#776f69','#e2dfd8')):
            draw.polygon([(root,94+k*3),(root+sign*(reach-6*k),105+26*s-k),
                          (root+sign*25*s,126-k*2)],color)
        fin.putalpha(fin.getchannel('A').point(lambda a:a*s*s))
        frame.alpha_composite(fin)
    frame.alpha_composite(Image.fromarray(result),(0,11))
    # The far teeth appear behind the near row as the jaw comes into view.
    opening = Image.new('RGBA',SIZE)
    draw = ImageDraw.Draw(opening)
    mx = 180+round(64*c)
    half = round(30*s)
    draw.ellipse((mx-half,95,mx+half,114),fill='#100e16',outline='#393e40')
    for i in range(-4,5):
        tx = mx+round(i*half/5)
        y = 96+round(4*(i/4)**2)
        width = 3*s
        draw.polygon([(tx-width,y),(tx+width,y),(tx+1,y+6)],'#d6d3c8')
        draw.polygon([(tx-width,210-y),(tx+width,210-y),(tx,206-y)],'#9a9b95')
    opening.putalpha(opening.getchannel('A').point(lambda a:a*s**4))
    opening.putalpha(Image.fromarray(np.minimum(np.asarray(opening)[:,:,3],np.asarray(frame)[:,:,3])))
    frame.alpha_composite(opening)
    if s>.85:
        # The edge-on dorsal fin retains the thickness of its steel spine.
        draw = ImageDraw.Draw(frame)
        x0 = 180-round(30*c)
        width = round(6*(s-.85)/.15)
        draw.polygon([(x0-width,56),(x0,26),(x0+width,56)],'#505c60')
        draw.line((x0,27,x0+width,56),'#ccc4ad')
    return frame


if __name__ == '__main__':
    source = Image.open(SOURCE).convert('RGBA')
    atlas = Image.new('RGBA',(3600,192*14))
    for row, light in enumerate(LIGHTS):
        body = np.array(cell(source,light,(0,0)),dtype=float)
        # The patrol reaches both ends of the arc at phase zero.
        neutral = np.zeros_like(body)
        neutral[:,20:380] = swim(body,0)[11:181]
        for i in range(SWIM+TURN):
            if i<SWIM:
                frame = Image.fromarray(swim(body,tau*i/SWIM))
            else:
                frame = turn(neutral,pi/2*(i-SWIM+1)/TURN)
            atlas.paste(frame,(i%10*360,(row*7+i//10)*192))
    atlas.save(ROOT/'assets/shark-flight-v2.png')
    # Separate exhaust sprites, nozzle at right centre. Waves move downstream.
    jets = Image.new('RGBA',(128*8,48*8))
    y,x = np.indices((48,128))
    d = (127-x)/127
    for row,(outer,core) in enumerate([((0,148,255),(197,255,255)),((241,57,3),(255,245,159))]):
        for i in range(32):
            phase = i*tau/32
            stream = phase-12*d
            reach = .84+.09*sin(phase)+.05*sin(3*phase)
            r = (y-24-4*d*np.sin(stream))/(6+6*d+1.5*np.cos(stream))
            heat = np.maximum(0,1-d/reach)**.75*np.exp(-r*r)
            heat *= 1+.17*np.cos(2*stream)
            hot = np.clip(heat*1.7-.35,0,1)[...,None]
            pixels = np.empty((48,128,4),dtype='uint8')
            pixels[:,:,:3] = np.array(outer)*(1-hot)+np.array(core)*hot
            pixels[:,:,3] = np.clip(heat*380,0,255)
            jets.paste(Image.fromarray(pixels),(i%8*128,(row*4+i//8)*48))
    jets.save(ROOT/'assets/shark-jets-v2.png')
