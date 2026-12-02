"""Fluvial Strike's menu palette, adapted from Prototype/menu_sound.gd (MIT).

Copyright (c) 2026 Franck Fornasari. See assets/audio/sources/FluvialStrike-LICENSE.txt.
"""
from array import array
import math
import pygame as pg

PROFILES={'move':(.045,-21.),'confirm':(.12,-17.),'back':(.12,-18.),'denied':(.14,-17.)}


def samples(kind,rate,channels):
    duration,decibels=PROFILES[kind]
    frames=round(duration*rate);phase=0.;data=array('h');gain=10**(decibels/20)
    for frame in range(frames):
        t=frame/rate;progress=frame/frames;attack=min(t*900.,1.)
        if kind=='move':
            phase+=math.tau*1250/rate;wave=math.sin(phase)*math.exp(-t*90.)
        elif kind in ('confirm','back'):
            low,high=(760.,1140.) if kind=='confirm' else (1000.,660.)
            phase+=math.tau*(low if progress<.45 else high)/rate
            wave=(math.sin(phase)+.25*math.sin(phase*2))*(1-progress)
        else:
            phase+=math.tau*170/rate
            wave=max(-1.,min(1.,math.sin(phase)*2.5))*.6*(1-progress)
        release=min(1.,(frames-1-frame)/(rate*.002))
        value=round(max(-1.,min(1.,wave*attack*.8))*32767*gain*release)
        data.extend([value]*channels)
    return data


def load_sounds(rate,channels):
    return {f'menu_{kind}':pg.mixer.Sound(buffer=samples(kind,rate,channels)) for kind in PROFILES}
