"""Animated surf inside the waterline of the Malibu panorama."""
import math
import random

import pygame as pg

from jumpingjack.rendering import pixel


# Coordinates in littoral-v2.jpg. The upper shore of the mask passes below
# the headland, the pier's piles and the rocks at the foot of the corniche.
SOURCE_SIZE = (2172, 724)
WATER_EDGE = (
    (0, 437), (85, 427), (170, 418), (260, 417), (360, 405),
    (435, 389), (545, 385), (665, 357), (1048, 357), (1060, 385),
    (1170, 397), (1280, 412), (1410, 428), (1460, 452),
    (1550, 470), (1650, 486), (1735, 503), (1770, 516),
)
WET_SAND = (
    (0, 514), (97, 544), (240, 570), (420, 584), (670, 590),
    (940, 591), (1200, 582), (1450, 564), (1640, 542), (1770, 516),
)
FRAMES = 72
PERIOD = 4.8
COLUMNS = 4
SAMPLE_SCALE = .32


class MalibuSea:
    def __init__(self, panorama, uncropped_size, crop_top):
        scale_x = uncropped_size[0] / SOURCE_SIZE[0]
        scale_y = uncropped_size[1] / SOURCE_SIZE[1]
        top = 342
        self.top = pixel(top * scale_y) - crop_top
        self.size = (pixel(WATER_EDGE[-1][0] * scale_x),
                     pixel((602 - top) * scale_y))
        width, height = (pixel(length * SAMPLE_SCALE) for length in self.size)
        self.cell = width, height
        source = pg.transform.smoothscale(
            panorama.subsurface((0, self.top, *self.size)), self.cell)

        def point(x, y):
            return pixel(x * scale_x * SAMPLE_SCALE), pixel((y - top) * scale_y * SAMPLE_SCALE)

        mask = pg.Surface(self.cell, pg.SRCALPHA)
        outline = WATER_EDGE + WET_SAND[-2::-1]
        pg.draw.polygon(mask, 'white', [point(x, y) for x, y in outline])
        feather = pg.transform.smoothscale(mask, (width // 12, height // 12))
        feather = pg.transform.smoothscale(feather, self.cell)
        mask.blit(feather, (0, 0), special_flags=pg.BLEND_RGBA_MULT)
        mask.fill('white', special_flags=pg.BLEND_RGB_MAX)

        self.atlas = pg.Surface((width * COLUMNS, height * math.ceil(FRAMES / COLUMNS)),
                                pg.SRCALPHA).convert_alpha()
        foam = pg.Surface(self.cell, pg.SRCALPHA)
        rng = random.Random(5741)
        glints = []
        shore = [point(x, y) for x, y in WET_SAND]
        for (x1, y1), (x2, y2) in zip(shore, shore[1:]):
            for x in range(x1 + 3, x2, 7):
                y = y1 + (y2 - y1) * (x - x1) / (x2 - x1)
                glints.append((x, y, rng.uniform(-3., 3.), rng.randint(2, 10)))

        image = pg.Surface(self.cell, pg.SRCALPHA).convert_alpha()
        for frame in range(FRAMES):
            phase = math.tau * frame / FRAMES
            for y in range(height):
                depth = y / height
                # The swell travels toward the beach, with very little lift
                # at the horizon and more movement in the breakers.
                swell = math.sin(2 * phase - y * .118) + .28 * math.sin(3 * phase - y * .073)
                row = max(0, min(height - 1, y + pixel((.7 + 7.6 * depth**2) * swell)))
                image.blit(source, (0, y), (0, row, width, 1))

            foam.fill((0, 0, 0, 0))
            for x, y, jitter, length in glints:
                # Broken highlights ride the run-up and fade on the retreat.
                wash = 2 * phase - x * .014
                spread = .5 + .5 * math.sin(wash)
                flash = max(0., math.cos(wash + .5))
                line_y = y - 13 + 7 * spread + jitter
                opacity = pixel(66 * flash * min(1., (width - x) / 140))
                pg.draw.aaline(foam, (249, 249, 225, opacity),
                               (x, line_y), (x + length, line_y + jitter * .45))
            image.blit(foam, (0, 0))
            image.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MULT)
            self.atlas.blit(image, self.area(frame).topleft)

    def area(self, frame):
        width, height = self.cell
        return pg.Rect(frame % COLUMNS * width, frame // COLUMNS * height, width, height)

    def draw(self, native, offset, time):
        frame = int((time % PERIOD) * FRAMES / PERIOD) % FRAMES
        native.blit(self.atlas, (-offset, self.top, *self.size), self.area(frame))
