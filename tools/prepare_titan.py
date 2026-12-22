"""Offline Titan atlas. Run with pygame, numpy and moderngl installed."""
from pathlib import Path
import math
import moderngl as gl
import numpy as np
import pygame as pg

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT/'assets'


def bake():
    ctx = gl.create_standalone_context()
    program = ctx.program(vertex_shader="""#version 330
        void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}
    """, fragment_shader=Path(__file__).with_name('titan.frag').read_text())
    mesh = ctx.vertex_array(program, [])
    bg = pg.transform.smoothscale(pg.image.load(ASSETS/'ares-arena-v1.png'), (1920,1080))
    texture = ctx.texture(bg.get_size(), 3, pg.image.tobytes(bg,'RGB'))
    texture.build_mipmaps()
    texture.use(0)
    fb = ctx.simple_framebuffer((224,224), components=4)
    fb.use()
    program['radius'].value = 110.
    program['bank'].value = 0.
    atlas = pg.Surface((32*112, 36*68), pg.SRCALPHA)
    y,x = np.indices((112,112))+.5
    y = (56-y)/55
    x = (x-56)/55
    z = np.sqrt(np.maximum(0,1-x*x-y*y))
    for pitch in range(9):
        tilt = -.10+.05*pitch
        program['tilt'].value = tilt
        # Match p.yz = rot(-tilt) * p.yz in the shader.
        latitude = y*math.cos(tilt)+z*math.sin(tilt)
        # Disjoint masks at final resolution keep metal and luminous seams opaque.
        for slot in range(127):
            if slot < 61:
                yaw,roll,spin = (slot-30)*1.12/30,0.,0.
                mask,top = latitude>.19,0
            elif slot < 103:
                yaw,roll,spin = 0.,(slot-61)*math.tau/126,0.
                mask,top = latitude<-.19,44
            else:
                yaw,roll,spin = 0.,0.,(slot-103)*math.tau/432
                mask,top = abs(latitude)<=.19,24
            program['yaw'].value = yaw
            program['angle'].value = roll
            program['spin'].value = spin
            mesh.render(vertices=3)
            frame = pg.image.frombytes(fb.read(components=4), fb.size, 'RGBA')
            sprite = pg.transform.smoothscale(frame,(112,112))
            pg.surfarray.pixels_alpha(sprite)[~mask.T] = 0
            atlas.blit(sprite, (slot%32*112,(pitch*4+slot//32)*68), (0,top,112,68))
    pg.image.save(atlas, ASSETS/'titan-v1.png')


if __name__ == '__main__':
    bake()
