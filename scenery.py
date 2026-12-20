"""Parallax scenery drawn at the game's native resolution."""
from math import sin, floor
from random import Random
import pygame as pg
from pygame.draw import circle, rect, polygon, line, ellipse
from world import WIDTH as W, HEIGHT as H


def gradient(size, colors):
    surface = pg.Surface(size)
    for (a, c1), (b, c2) in zip(colors, colors[1:]):
        for y in range(a, b):
            color = pg.Color(c1).lerp(pg.Color(c2), (y - a) / (b - a))
            line(surface, color, (0, y), (size[0], y))
    return surface


def cloud(rng, width):
    img = pg.Surface((width, 66), pg.SRCALPHA)
    balls = []
    for i in range(24):
        x = rng.randrange(8, width - 8)
        r = int(min(x, width - x, 28, width * .19) * rng.uniform(.32, 1))
        balls.append((x, 56 - r, r))
    for color, offset in [('#fffbd4', -4), ('#fff4cf', 0), ('#ffe7be', 8), ('#f4dbbd', 15)]:
        for x, y, r in balls:
            circle(img, color, (x, y + offset), r)
    img.fill((0, 0, 0, 0), (0, 54, width, 12))
    for _ in range(12):
        rect(img, '#fff1cb', (rng.randrange(width), rng.randrange(51, 61), rng.randrange(8, 41), 1))
    return img


def ridge(seed, far):
    rng = Random(seed)
    width = 1100
    img = pg.Surface((width, H), pg.SRCALPHA)
    face, shade, light, treetop, water = (
        ('#88c7ce', '#74bac9', '#a8d7ce', '#96d1c7', '#c5e8d6') if far else
        ('#5096ad', '#4686a3', '#65adba', '#60b2ae', '#9cdbd6'))
    x = 0
    while x < width:
        w = rng.randint(55, 142)
        y = rng.randint(97, 175) if far else rng.randint(145, 221)
        if x < 280 and not far:
            y += 33
        for i in range(0, w, 8):
            h = y + int(22 * (i / w * 2 - 1) ** 2) + rng.randrange(0, 15, 4)
            rect(img, face, (x + i, h, 9, H))
            rect(img, rng.choice([light, shade, face]), (x + i, h + rng.randint(6, 32), rng.randint(3, 8), H))
            if rng.random() < .1:
                rect(img, water, (x + i, h, 6, H))
                rect(img, light, (x + i + 4, h, 1, H))
            if rng.random() < .4:
                # Layers of tall firs
                px = x + i
                size = rng.randint(9, 36)
                for k in range(3):
                    a = h - size + k * size // 4
                    s = (k + 3) * size // 22
                    polygon(img, face, [(px, a), (px - s, a + size // 2), (px + s, a + size // 2)])
            circle(img, face, (x + i, h), rng.randint(6, 11))
            circle(img, treetop, (x + i, h - 4), rng.randint(5, 8))
        x += w + rng.randint(0, 45)
    return img


def distant_island():
    img = pg.Surface((100, 172), pg.SRCALPHA)
    rng = Random(87)
    for x in range(12, 86, 5):
        d = int(36 - abs(49 - x) * .8) + rng.randint(-5, 10)
        rect(img, rng.choice(['#73adb4', '#79b4b8', '#86c1bb']), (x, 49, 5, d))
    for x, w in [(31, 5), (37, 2)]:
        rect(img, '#c6f3e5', (x, 50, w, 115))
    # Crumbling viaduct
    for x, y in [(35, 29), (46, 16), (66, 16), (74, 35)]:
        rect(img, '#79b6b5', (x, y, 6, 50 - y))
        rect(img, '#abdbbd', (x, y, 2, 50 - y))
        rect(img, '#8fc8ad', (x - 1, y - 2, 8, 3))
    rect(img, '#79b6b5', (47, 16, 23, 4))
    rect(img, '#a0d4ac', (44, 13, 30, 3))
    for x in range(12, 89, 4):
        r = rng.randint(4, 8)
        circle(img, '#64aca4', (x, 48), r)
        circle(img, '#91cda4', (x, 45), r - 1)
    for x, y in [(20, 33), (28, 29), (16, 36), (77, 41)]:
        rect(img, '#63a69e', (x, y, 2, 14))
        circle(img, '#66b6a1', (x, y), 8)
        circle(img, '#94d39b', (x + 1, y - 3), 6)
    return img


class Sky:
    def __init__(self):
        rng = Random(48)
        self.sky = gradient((W, H), [(0, '#419ddb'), (72, '#83d7ea'), (146, '#ffefc0'), (H, '#fffacc')])
        glow = pg.Surface((W, H), pg.SRCALPHA)
        for r in range(88, 17, -1):
            circle(glow, (255, 252, 183, int(110 * (1 - r / 88) ** 2)), (355, 40), r)
        self.sky.blit(glow, (0, 0))
        circle(self.sky, '#fffbc9', (355, 40), 20)
        circle(self.sky, '#ffffed', (355, 40), 18)
        for i in range(22):
            x, y = rng.randrange(W), rng.randrange(15, 115)
            rect(self.sky, '#d4f1e5', (x, y, rng.randrange(4, 32), 1))
        self.clouds = [(x, y, cloud(rng, w)) for x, y, w in
                       [(-50, 25, 167), (94, 55, 118), (207, 48, 96), (321, 43, 182),
                        (440, 2, 129), (564, 48, 156)]]
        self.far, self.near = ridge(254, True), ridge(87, False)
        self.ruin = distant_island()
        self.mist = pg.Surface((W, H), pg.SRCALPHA)
        for y in range(108, H):
            line(self.mist, (194, 240, 223, int(237 * ((y - 108) / 180) ** 1.6)), (0, y), (W, y))

    def draw(self, screen, cx, cy, time):
        screen.blit(self.sky, (0, 0))
        for x, y, img in self.clouds:
            screen.blit(img, ((x - round(cx * .06 + time * 2) + 205) % 780 - 205, y))
        for layer, speed in [(self.far, .14), (self.near, .29)]:
            dx = -round(cx * speed) % layer.get_width()
            dy = -round(cy * speed) + 12
            for x in [dx - layer.get_width(), dx]:
                screen.blit(layer, (x, dy))
            if layer == self.far:
                screen.blit(self.ruin, (int(269 - cx * .21 + 100) % 680 - 100, int(54 - cy * .16 + 2 * sin(time))))
                screen.blit(self.mist, (0, -40))
        screen.blit(self.mist, (0, 0))
        for i in range(5):
            x = floor((time * 9 + 173 - i * 10) % 590)
            y = int(43 + sin(time * 1.2 + i) * 2 + abs(2 - i) * 4)
            flap = round(2 * sin(time * 5 + i))
            pg.draw.lines(screen, '#397a96', False, [(x - 3, y - flap), (x, y), (x + 3, y - flap)])
