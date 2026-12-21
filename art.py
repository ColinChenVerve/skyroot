"""Original pixel sprites and cached terrain tiles."""
from functools import lru_cache
from random import Random
from combat import CHARGE_TIME, FIRE_INTERVAL
from enemies import Slime
from frost import Spitter, Yeti, Lich, DarkLich
import winter
import volcano
import castle
from keep import ShieldLich, MaceLich, CorruptBot, Shell, bridge_number
from cinder import FireSkeleton, FireSprite, Fireball
from math import sin, cos
import pygame as pg
from pygame.draw import circle, rect, polygon, line, ellipse
from world import WIDTH as W, HEIGHT as H


def vine(img, x, y, length, rng):
    line(img, '#205352', (x, y), (x, y + length))
    for k in range(1, length, 4):
        dx = rng.choice((-1, 1))
        color = rng.choice(('#248059', '#399951', '#78bf45'))
        polygon(img, color, [(x, y + k), (x + dx * 3, y + k - 1), (x + dx, y + k + 3)])


def foliage(img, x, y, size, rng, bright=True):
    colors = (['#165451', '#1b7651', '#30964c', '#67b936', '#9cda3d', '#def361']
              if bright else ['#154454', '#185957', '#1d7758', '#299157', '#4eb34c', '#86cf48'])
    blobs = [(x, y, size)]
    for i in range(10):
        a = i * .628
        blobs.append((x + int(cos(a) * size * .82), y + int(sin(a) * size * .43), rng.randint(size // 3, size * 2 // 3)))
    for i, color in enumerate(colors[:5]):
        for bx, by, r in blobs:
            rw = max(3, r - i * size // 15)
            ty = by - i * size // 8
            ellipse(img, color, (bx - rw, ty - rw // 2, rw * 2, rw + 3))
            for _ in range(4):
                dx = rng.randint(-rw, rw)
                rect(img, color, (bx + dx, ty + rng.randint(-rw // 2, rw // 2), rng.randint(2, 5), 3))
    for bx, by, r in blobs:
        for i in range(4):
            px, py = bx + rng.randint(-r // 2, r // 2), by - size // 2 + rng.randint(-r // 2, 0)
            rect(img, colors[5], (px, py, rng.randint(2, 4), 2))
            rect(img, colors[5], (px + 3, py - 1, 2, 1))


def tree(img, x, y, rng):
    for bx, by, size in [(-23, -55, 24), (28, -63, 23), (3, -75, 29)]:
        foliage(img, x + bx, y + by, size, rng, False)
    for dx in [-42, -36, 34, 39, 43]:
        vine(img, x + dx, y - 59, rng.randint(14, 39), rng)
    for branch in [[(0, 0, 16), (-5, -24, 13), (2, -48, 11), (0, -76, 8)],
                   [(-2, -25, 9), (-26, -42, 6), (-30, -58, 4)],
                   [(0, -35, 10), (22, -44, 7), (35, -64, 4)],
                   [(12, -42, 5), (18, -67, 3)],
                   [(-4, -10, 8), (-18, 0, 4)], [(0, -12, 9), (15, 0, 3)]]:
        for (u, v, w), (a, b, _) in zip(branch, branch[1:]):
            for color, thick, offset in [('#432d3e', w, 0), ('#744043', w * .69, 1),
                                         ('#9b5642', w * .34, w * .26), ('#cc7a47', 1, w * .4)]:
                line(img, color, (x + u + offset, y + v), (x + a + offset, y + b), int(thick))
    for dx, dy, size in [(-31, -56, 20), (3, -61, 20), (35, -66, 20), (-18, -78, 20), (16, -86, 24)]:
        foliage(img, x + dx, y + dy, size, rng)


@lru_cache(maxsize=24)
def terrain(island):
    rng = Random(island.seed)
    w = island.right - island.left
    img = pg.Surface((w + 144, 312), pg.SRCALPHA)
    x, y = 72, 132
    if island.site:
        pass
    elif island.number == 0:
        tree(img, x + 40, y, rng)
    elif w >= 96 and rng.random() < .72 or island.number == 2:
        tree(img, x + rng.choice((22, w - 22)), y, rng)
    for i in range(0, w, 16):
        depth = island.depth(island.left + i) // 16
        for j in range(depth):
            u, v = x + i, y + 16 * j
            shade = min(3, j // 2 + rng.choice((0, 0, 1)))
            shadow, base, stone = [
                ('#633344', '#a65340', '#d97546'), ('#512d44', '#884142', '#b95a45'),
                ('#402b45', '#66354a', '#8e4145'), ('#32283f', '#4e3049', '#673650')][shade]
            rect(img, shadow, (u, v, 16, 16))
            rect(img, base, (u + 1, v, 15, 15))
            for _ in range(8):
                rect(img, rng.choice((shadow, stone, stone)), (u + rng.randrange(13), v + rng.randrange(14), rng.randrange(2, 5), rng.randrange(1, 4)))
        if rng.random() < .65:
            vine(img, u + rng.randrange(15), y + 16 * depth - 2, rng.randrange(8, 46), rng)
    # Continuous grassy lip with moss running down the sides.
    for i in range(0, w, 3):
        h = rng.randint(6, 12)
        for color, lift in [('#3c3036', 3), ('#216144', 1), ('#459539', -2), ('#86c632', -5)]:
            rect(img, color, (x + i - 1, y, 4, h + lift))
    rect(img, '#ade13a', (x - 1, y, w + 2, 4))
    rect(img, '#e8f665', (x - 1, y, w + 2, 2))
    for _ in range(w // 18):
        vine(img, x + rng.randrange(w), y + 5, rng.randrange(8, 44), rng)
    for i in range(w // 43):
        bx = x + rng.randint(8, w - 8)
        if not island.site and (island.number or abs(bx - x - 112) > 25 and bx < x + w - 42):
            foliage(img, bx, y - 4, rng.randrange(8, 14), rng, False)
    for i in range(w // 2):
        px = x + rng.randrange(w)
        py = y - rng.randint(1, 5)
        line(img, rng.choice(['#80bd37', '#ade13a', '#5f9d32']), (px, y), (px + rng.randint(-2, 2), py))
        if rng.random() < .11:
            line(img, '#418e39', (px, y - 1), (px, py - 4))
            circle(img, rng.choice(['#ff7361', '#ffbc38', '#fffce1']), (px, py - 4), 2)
            img.set_at((px, py - 4), '#fff263')
    return img


FOX = [
    '  kk          kk  ',
    '  krk        krk  ',
    '  kfrkkkkkkkkfrk  ',
    '  krroooooooorrk  ',
    ' krrrooohhooorrrk ',
    ' kroooohhhooorrak ',
    'kroooorrrrrrrrraak',
    'kroorrkkkkkkkkrrak',
    'krrrkkddddddddkkrk',
    'krrkdddwdddddwddkk',
    'karkdddydddddyddkk',
    ' karkddddddddddkk ',
    '  kaakkkkkkkkkkk  ',
    '  kkrrrrfooorrk   ',
    '  kbkarrffffak    ',
    ' kwbktggggggtk    ',
    ' kbbkggggggggk    ',
    ' kbbktggtttttk    ',
    ' kbbkaatbbybbk    ',
    '  kkkwwkttttk     ',
    '    kkkkkkkkk     ',
]
INK = {'k':'#302036', 'r':'#f34325', 'f':'#ffb239', 'o':'#ff7728', 'h':'#ffae43',
       'a':'#ae2430', 'b':'#95543e', 'w':'#ffffe6', 'y':'#ffcd55', 'd':'#292339',
       't':'#195066', 'g':'#288388'}


@lru_cache(maxsize=1)
def frost_helm():
    img = pg.Surface((26, 19), pg.SRCALPHA)
    dark = '#151937'
    polygon(img, dark, [(2,8),(13,2),(24,8),(22,18),(4,18)])
    polygon(img, '#53558f', [(4,9),(13,4),(22,8),(21,17),(5,17)])
    polygon(img, '#a7c7fc', [(4,8),(13,4),(21,8),(12,11)])
    for x, d in ((6,-1),(19,1)):
        polygon(img,dark,[(x,14),(x+6*d,5),(x+6*d,0),(x-3*d,8)])
        polygon(img,'#af73ff',[(x,12),(x+5*d,3),(x-d,8)])
        line(img,'#d7faff',(x+5*d,3),(x-d,8))
    rect(img,dark,(6,11,17,6))
    for x in (10,18):
        rect(img,'#28dcff',(x,12,4,3))
        line(img,'#f3ffff',(x,13),(x+2,13))
    polygon(img,dark,[(11,7),(14,3),(17,7),(14,13)])
    polygon(img,'#67ffff',[(12,7),(14,5),(16,7),(14,10)])
    return img


@lru_cache(maxsize=1)
def hammer_head():
    img = pg.Surface((17, 26), pg.SRCALPHA)
    for box, color in [((0,0,17,26),'#17132b'), ((2,1,13,24),'#565271'),
                       ((3,2,9,20),'#94a8cd'), ((4,3,7,2),'#f4fcff')]:
        rect(img,color,box,border_radius=3)
    for y in (5,17):
        rect(img,'#964327',(1,y,15,4))
        rect(img,'#ffb535',(1,y,15,2))
        line(img,'#fff7b1',(2,y),(7,y))
    for r,c in ((6,'#39243f'),(4,'#ff9220'),(2,'#ffff89')):
        polygon(img,c,[(8,13-r),(8+r,13),(8,13+r),(8-r,13)])
    return img


def draw_hammer(img, base, tip):
    from math import atan2, degrees
    for color, w in (('#211734',5),('#b6582d',3),('#ffcb5a',1)):
        line(img,color,base,tip,w)
    head = pg.transform.rotate(hammer_head(), degrees(atan2(base[1]-tip[1], tip[0]-base[0])))
    img.blit(head, head.get_rect(center=tip))
    circle(img,'#ffdb61',base,2)


@lru_cache(maxsize=1)
def lava_fist():
    img = pg.Surface((10,10),pg.SRCALPHA)
    rect(img,'#27132d',(0,1,10,9),border_radius=3)
    rect(img,'#873343',(1,2,8,6),border_radius=2)
    for x in (1,4,7):
        rect(img,'#ff5721',(x,1,2,4))
        rect(img,'#ffdb54',(x,1,2,2))
    polygon(img,'#ff7728',[(1,6),(5,5),(8,6),(5,9)])
    rect(img,'#fff78a',(4,6,3,2))
    return img


@lru_cache(maxsize=128)
def hero(frame, facing, blink, helmet=False, gauntlets=False):
    img = pg.Surface((44, 32), pg.SRCALPHA)
    bob = int(frame in (2, 4))
    for i in range(18):
        y = 18 + int(1.7 * sin(i * .39 - frame * 1.5)) + i // 8
        rect(img, '#ae2430', (20 - i, y, 1, 5))
        rect(img, '#fa4024', (20 - i, y, 1, 3))
        img.set_at((20 - i, y), '#ff9b2b')
    feet = [[(-5, 0), (2, 0)], [(-8, -3), (4, 0)], [(-4, 0), (1, -3)],
            [(-7, 0), (4, -1)], [(1, 0), (-4, -3)], [(-7, -3), (3, 0)], [(-6, 0), (3, -2)]]
    for dx, dy in feet[frame]:
        rect(img, INK['k'], (22 + dx, 24 + dy, 6, 6))
        rect(img, INK['b'], (23 + dx, 27 + dy, 4, 2))
    for y, row in enumerate(FOX):
        for x, key in enumerate(row):
            if key != ' ':
                if blink and y == 9 and key == 'w':
                    key = 'd'
                img.set_at((13 + x, y + 5 - bob), INK[key])
    if gauntlets:
        img.blit(lava_fist(), (10,18-bob))
        img.blit(lava_fist(), (25,17-bob))
    if helmet:
        img.blit(frost_helm(), (9, 1-bob))
    return img if facing == 1 else pg.transform.flip(img, True, False)


def star(img, x, y):
    for color, a, b in [('#b25c28', 7, 3), ('#ffb51c', 6, 2), ('#ffec43', 5, 2), ('#ffffdc', 3, 1)]:
        polygon(img, color, [(x, y - a - 1), (x + b, y - b), (x + a, y), (x + b, y + b),
                             (x, y + a + 1), (x - b, y + b), (x - a, y), (x - b, y - b)])


def draw_world(screen, game):
    dx = 224 - round(game.camera_x)
    dy = 183 - round(game.camera_y)
    time = game.time
    surface = {'valley': terrain, 'snow': winter.snow_island, 'volcano': volcano.island,
               'castle': castle.island}[game.biome]
    if game.biome == 'castle' and not game.room:
        bridge = game.world.bridges.get(bridge_number(game.x))
        if bridge:
            castle.draw_bridge(screen,bridge,dx,dy)
    for island in (() if game.room else game.world.islands):
        left, top = island.left + dx, island.top + dy
        if left > W + 72 or island.right + dx < -72:
            continue
        screen.blit(surface(island), (left - 72, top - 132))
        if island.number and not island.site and island.number not in game.collected:
            sx, sy = island.star
            sx += dx
            sy += dy + int(2 * sin(time * 3 + island.number))
            star(screen, sx, sy)
            for i in range(3):
                a = time * 2 + i * 7
                circle(screen, '#fffda1', (sx + int(cos(a) * 10), sy + int(sin(a) * 10)), int(sin(a * 3) > .3))
    if game.boss and not game.room:
        volcano.golem(screen,game.boss,dx,dy,time)
    draw_enemies(screen, game, dx, dy)
    draw_targets(screen, game, dx, dy)
    x, y = game.screen_position()
    if game.floor:
        ellipse(screen, '#507637', (x - 10, y - 1, 20, 3))
    frame = 0
    if not game.floor:
        frame = 5 if game.vy < 0 else 6
    elif abs(game.vx) > 8:
        frame = 1 + int(game.stride / 6) % 4
    for gx, gy, born, facing in game.trail:
        ghost = slide(facing, game.pack.helmet, game.pack.gauntlets).copy()
        ghost.fill((62, 241, 255, 0), special_flags=pg.BLEND_RGB_MAX)
        ghost.set_alpha(max(0, int(166 * (1 - (time - born) / .13))))
        screen.blit(ghost, (round(gx) + dx - 22, round(gy) + dy - 26))
    if game.wings > 0:
        f=game.wings/.22
        for d in (-1,1):
            for i in range(3):
                tip=x+d*(25-i*4)
                up=y-3-int(16*f)+5*i
                polygon(screen,'#74e3f7',[(x,y-4),(tip,up),(tip-d*5,up+6)])
                line(screen,'#fffde6',(x,y-5),(tip,up))
    if game.dashing:
        screen.blit(slide(game.facing, game.pack.helmet, game.pack.gauntlets), (x - 22, y - 26))
        if game.combat.swing > 0:
            draw_weapon(screen, game, x, y)
        for i in range(5):
            cy = y - 3 - i * 4
            stretch = 27 + (i * 13 + game.dash_ticks * 3) % 36
            line(screen, '#b8fffd', (x - game.facing * stretch, cy),
                 (x - game.facing * (stretch - 18), cy), 1 + i % 2)
    else:
        facing = game.combat.blade[0] if game.combat.swing > 0 else 0
        player = hero(frame, facing or game.facing, time % 4 > 3.86, game.pack.helmet, game.pack.gauntlets)
        if int(game.flash * 16) % 2:
            player = player.copy()
            player.fill((145, 85, 85, 0), special_flags=pg.BLEND_RGB_ADD)
        screen.blit(player, (x - 22, y - 30))
        if game.pack.shield:
            sx=x-game.facing*6
            polygon(screen,'#134476',[(sx-5,y-12),(sx+5,y-12),(sx+4,y-5),(sx,y-1),(sx-4,y-5)])
            polygon(screen,'#6bf5ff',[(sx-4,y-11),(sx+4,y-11),(sx+3,y-6),(sx,y-3),(sx-3,y-6)])
            rect(screen,'#3a8bdf',(sx-1,y-10,2,5))
        draw_weapon(screen, game, x, y)
    effects(screen,game,x,y)
    for i in range(0 if game.room or game.biome != "valley" else 21):
        u = int((i * 163 - time * 8 + dx * .8) % W)
        v = int((i * 73 + sin(time + i) * 6 + dy * .4) % H)
        rect(screen, '#fffcac', (u, v, 2, 1))


@lru_cache(maxsize=8)
def slide(facing, helmet=False, gauntlets=False):
    # Tuck in the legs and lead with the head.
    source = hero(1, 1, False)
    sprite = pg.Surface((44, 26), pg.SRCALPHA)
    sprite.blit(source, (-5, 16), (0, 20, 44, 10))
    sprite.blit(source, (0, 12), (0, 17, 44, 7))
    if helmet:
        sprite.blit(frost_helm(), (14, 0))
    else:
        sprite.blit(source, (18, 4), (13, 5, 18, 13))
    if gauntlets:
        sprite.blit(lava_fist(), (16,15))
        sprite.blit(lava_fist(), (34,14))
    return sprite if facing == 1 else pg.transform.flip(sprite, True, False)


def draw_targets(screen, game, dx, dy):
    for target in game.combat.targets.values():
        x, y = round(target.x) + dx, round(target.y) + dy
        if not -16 < x < W + 16:
            continue
        rect(screen, '#503043', (x - 3, y + 5, 6, 12))
        rect(screen, '#bb653a', (x - 2, y + 5, 2, 12))
        if not target.hp:
            continue
        flash = game.time - target.hit < .028
        y -= 2 if flash else 0
        for radius, color in [(11, '#48273a'), (10, '#b75c39'), (9, '#ffe4a3'),
                              (7, '#cd3e28'), (5, '#fff0bd'), (3, '#ed492b')]:
            circle(screen, '#ffffed' if flash and radius < 10 else color, (x, y), radius)
        for i in range(3):
            rect(screen, '#45293e', (x - 7 + i * 5, y - 16, 5, 4))
            if i * 10 < target.hp:
                rect(screen, '#ffb444', (x - 6 + i * 5, y - 15, 3, 2))
    for bolt in game.combat.bolts:
        x, y = round(bolt.x) + dx, round(bolt.y) + dy
        tail = (x - int(bolt.vx / 39), y - int(bolt.vy / 39))
        if bolt.kind=='crescent':
            d = 1 if bolt.vx>0 else -1
            for r,c in [(15,'#753fca'),(12,'#dc9fff'),(8,'#fffde7')]:
                polygon(screen,c,[(x-d*16,y-22),(x+d*r,y-4),(x+d*r,y+4),
                                  (x-d*16,y+22),(x,y+3),(x,y-3)])
            continue
        if bolt.kind=='quake':
            d = 1 if bolt.vx>0 else -1
            for i in range(4):
                u=x-i*d*6
                polygon(screen,'#ffb22b',[(u-5,y+9),(u+3*d,y-18+i*5),(u+6,y+9)])
                line(screen,'#fffda5',(u,y+8),(u+3*d,y-12+i*5),2)
            continue
        if bolt.charged:
            tail = (x - int(bolt.vx / 20), y - int(bolt.vy / 20))
            line(screen, '#803388', tail, (x, y), 10)
            line(screen, '#ff9429', tail, (x, y), 8)
            circle(screen, '#ffca28', (x, y), 6)
            circle(screen, '#fffdd7', (x, y), 4)
        line(screen, '#d74426', tail, (x, y), 5)
        line(screen, '#ffbc26', tail, (x, y), 3)
        line(screen, '#ffffcf', tail, (x, y))
        circle(screen, '#ffffeb', (x, y), 2)
    for tx, ty, birth, broken in game.combat.impacts:
        age = (game.time - birth) / .24
        radius = (32 if broken else 16) * age ** .6
        for i in range(14 if broken else 7):
            a = i * 2.4
            dist = radius * (.62 + .18 * (i % 3))
            x, y = tx + dx, ty + dy + 12 * age ** 2
            color = ['#fc7835', '#ffed7d', '#fffdeb'][i % 3]
            line(screen, color, (x + cos(a) * dist, y + sin(a) * dist),
                 (x + cos(a) * dist * .7, y + sin(a) * dist * .7), 2 if age < .74 else 1)


def draw_weapon(screen, game, x, y):
    combat = game.combat
    if combat.swing > 0:
        ux, uy = combat.blade
        progress = 1 - combat.swing / combat.duration
        if combat.move == 'super':
            foe = combat.trapped
            if foe:
                tx, ty = foe.closest(game.x, game.y-12) if foe is game.boss else (foe.x,foe.y)
                cx,cy = x+round(tx-game.x), y+round(ty-game.y)
            else:
                cx,cy = x+ux*34, y-12
            slope = -1 if combat.reverse else 1
            # Alternating cuts fan out around the trapped opponent.
            for k, color in [(1,'#ec4f93'), (-1,'#f87237'), (0,'#ffb72f')]:
                oy = cy + 7*k
                span = 15 + round(14*progress)
                skew = slope*(17 if k==0 else 10)
                polygon(screen,color,[(cx-span,oy+skew),(cx,oy-4),(cx+span,oy-skew),(cx,oy+4)])
                line(screen,'#ffffd3',(cx-span+4,oy+skew-2*slope),
                     (cx+span-4,oy-skew+2*slope),2 if k==0 else 1)
            line(screen,'#fff5b0',(x+5*ux,y-10),(cx,cy),2)
            circle(screen,'#ffffff',(cx,cy),max(1,round(5*(1-progress))))
            if game.pack.hammer:
                draw_hammer(screen, (x+5*ux, y-10), (cx,cy))
            return
        if combat.move == 'thrust':
            reach = 58 - int(20 * progress**4)
            for color, half in [('#126eaa', 9), ('#50edff', 7), ('#faffff', 4)]:
                polygon(screen, color, [(x + ux*6,y-10), (x + ux*21,y-10-half),
                                        (x + ux*reach,y-10), (x + ux*21,y-10+half)])
            line(screen, '#ffb338', (x+ux*12,y-17), (x+ux*12,y-3), 3)
            if game.pack.hammer:
                draw_hammer(screen, (x+5*ux, y-10), (x+ux*(reach+14),y-10))
            return

        def point(angle, r):
            r *= 1 + .14 * game.pack.weapon
            a = angle * (-1 if combat.reverse else 1)
            if uy:
                r *= 1.15
            return (round(x + (ux * cos(a) - uy * sin(a)) * r),
                    round(y - 12 + (uy * cos(a) + ux * sin(a) * .63) * r))

        # A tapered arc follows the tip through each alternating swing.
        tip = -1.18 + 2.42 * min(1., progress * 1.53)
        start = max(-1.3, tip - 2.3, -1.3 + 6 * (progress - .58))
        angles = [start + (tip - start) * i / 20 for i in range(21)]
        palette = ('#178fa8', '#62fcf3', '#fffff2')
        if game.pack.weapon:
            palette = ('#c54332', '#ffa668', '#fffcdc') if game.pack.weapon == 1 else ('#ce741e', '#ffea48', '#fffcdc')
        if combat.reverse:
            palette = ('#6835b8', '#dd93ff', '#fff6ff')
        if game.pack.gauntlets:
            palette = ('#d2212d','#ff781b','#fff36a')
        for color, r, thickness in zip(palette, (41, 40, 39), (10, 8, 5)):
            outer = [point(a, r) for a in angles]
            inner = [point(a, r - thickness * sin(i * .15)) for i, a in enumerate(angles)]
            polygon(screen, color, outer + inner[::-1])
        if game.pack.hammer:
            draw_hammer(screen, point(tip, 4), point(tip, 38))
            return
        line(screen, '#283044', point(tip, 4), point(tip, 38), 5)
        line(screen, '#ccffff', point(tip, 10), point(tip, 38), 3)
        circle(screen, '#ffb33f', point(tip, 10), 3)
        circle(screen, '#fff1cb', point(tip, 6), 2)
    elif combat.reload > 0:
        ux, uy = combat.aim
        firing = combat.reload > FIRE_INTERVAL - .049
        x -= round(ux * 2) if firing else 0
        y -= 11

        def barrel(distance, offset=0):
            return round(x + ux * distance - uy * offset), round(y + uy * distance + ux * offset)

        line(screen, '#281e35', barrel(2), barrel(21), 7)
        line(screen, '#495678', barrel(3), barrel(19), 4)
        line(screen, '#ffc24a', barrel(6), barrel(12), 3)
        line(screen, '#9de6ef', barrel(14, -1), barrel(18, -1))
        circle(screen, '#fff4bd', barrel(5, 3), 2)
        if combat.power_flash > 0:
            circle(screen, '#ff9d42', barrel(24), 8)
            circle(screen, '#fff3a6', barrel(24), 5)
        if firing:
            polygon(screen, '#ff9c24', [barrel(21), barrel(24, -6), barrel(26, -2),
                                       barrel(34), barrel(26, 2), barrel(24, 6)])
            line(screen, '#fffbdc', barrel(21), barrel(30), 3)
    elif game.pack.hammer:
        draw_hammer(screen, (x+5*game.facing,y-7), (x+23*game.facing,y-21))


@lru_cache(maxsize=24)
def slime_sprite(squish, facing):
    img = pg.Surface((26, 18), pg.SRCALPHA)
    w = 20 + squish
    h = 14 - squish
    x, y = 13 - w // 2, 16 - h
    for i, color in enumerate(('#18304a', '#098784', '#1de0ac')):
        rect(img, color, (x + i, y + i, w - i * 2, h - 2 * i), border_radius=8-i)
        rect(img, color, (x + i, 12, w - 2 * i, 4-i), border_radius=1)
    ellipse(img, '#7affbb', (x+4, y+1, 11, 5))
    rect(img, '#e2ffcf', (x+5, y+2, 4, 2))
    for ox in (0, 7):
        rect(img, '#172043', (10+ox, y+5, 3, 5))
        rect(img, '#fff17f', (11+ox, y+6, 1, 2))
    line(img, '#172043', (9, y+4), (13, y+6), 2)
    line(img, '#172043', (17, y+6), (20, y+4), 2)
    rect(img, '#075964', (14, y+10, 2, 1))
    return img if facing == 1 else pg.transform.flip(img, True, False)


@lru_cache(maxsize=24)
def bird_sprite(flap, facing, diving):
    img = pg.Surface((38, 34), pg.SRCALPHA)
    ink = '#332045'
    polygon(img, ink, [(15, 17), (1, 11), (4, 19), (1, 23), (17, 22)])
    polygon(img, '#b44990', [(12, 18), (4, 14), (7, 20)])
    for px in (15, 20):
        rect(img, '#f5863d', (px, 23, 2, 4))
        rect(img, ink, (px+1, 26, 3, 1))
    ellipse(img, ink, (8, 11, 21, 15))
    ellipse(img, '#74439b', (10, 12, 17, 12))
    ellipse(img, '#f6ac80', (16, 18, 11, 6))
    circle(img, ink, (24, 15), 8)
    circle(img, '#8445a3', (24, 15), 6)
    polygon(img, ink, [(28, 14), (36, 18), (28, 20)])
    polygon(img, '#ffb737', [(29, 16), (34, 18), (29, 18)])
    circle(img, '#fffbc2', (26, 15), 3)
    rect(img, ink, (26, 14, 2, 4))
    line(img, ink, (22, 12), (29, 14), 2)
    polygon(img, '#fb5465', [(19, 6), (26, 9), (24, 11), (18, 10)])
    tip = 4 if diving else 15 + flap * 13
    end = 2 if diving else 6
    points = [(18, 20), (10, 20), (end, tip), (end+7, (tip+17)//2), (end+5, tip+1),
              (end+11, (tip+17)//2), (end+10, tip+2), (21, 16)]
    polygon(img, '#542b78', points)
    pg.draw.lines(img, ink, True, points, 1)
    line(img, '#c06abc', (12, 17), (end+3, (tip*2+17)//3), 2)
    return img if facing == 1 else pg.transform.flip(img, True, False)


def draw_enemies(screen, game, dx, dy):
    for wreck in game.enemies.wrecks:
        castle.draw_wreck(screen,wreck,dx,dy)
    for shot in game.enemies.shards:
        if isinstance(shot, Shell):
            castle.draw_shell(screen,shot,dx,dy)
        elif isinstance(shot, Fireball):
            volcano.fireball(screen,shot,dx,dy)
        else:
            winter.shard(screen,shot.x+dx,shot.y+dy,shot.vx,shot.vy)
    for enemy in game.enemies.active.values():
        x, y = round(enemy.x) + dx, round(enemy.y) + dy
        if not -72 < x < screen.get_width()+72:
            continue
        if isinstance(enemy, CorruptBot):
            castle.targeting_line(screen,enemy,dx,dy)
            sprite = castle.corrupt_bot(enemy, game.time)
        elif isinstance(enemy, FireSkeleton):
            sprite = volcano.skeleton(enemy.facing, enemy.phase, int(game.time*9)%4)
        elif isinstance(enemy, FireSprite):
            sprite = volcano.sprite(enemy.facing, enemy.phase=='flare', int(game.time*10)%4)
        elif isinstance(enemy, Lich):
            pose = enemy.phase if enemy.phase in ('warn','rush') else 'patrol'
            sprite = winter.lich(enemy.facing, pose, isinstance(enemy, DarkLich), isinstance(enemy, MaceLich))
        elif isinstance(enemy, (Spitter,Yeti)):
            spitter=isinstance(enemy,Spitter)
            pose=int(enemy.timer<.35) if spitter else (1 if enemy.phase!='walk' else 2*int(sin(game.time*6)>0))
            sprite=winter.snow_enemy(spitter,enemy.facing,pose)
        elif isinstance(enemy, Slime):
            pulse = round(sin(game.time * (4 if enemy.hang > 0 else 10)))
            sprite = pg.transform.rotate(slime_sprite(pulse, enemy.facing), enemy.angle)
            if enemy.hang > 0:
                circle(screen, '#2cdfaf', (x+2, y+7+int(game.time*19)%12), 2)
        else:
            diving = enemy.phase == 'dive'
            flap = round(sin(game.time * 18 + enemy.home.number))
            sprite = bird_sprite(flap, enemy.facing, diving)
            if enemy.phase == 'warn':
                rect(screen, '#532342', (x-3, y-32, 7, 14), border_radius=2)
                rect(screen, '#ffde42', (x-1, y-30, 3, 6))
                rect(screen, '#ffde42', (x-1, y-22, 3, 2))
        if game.time - enemy.hit < .045:
            sprite = sprite.copy()
            sprite.fill((175, 175, 175, 0), special_flags=pg.BLEND_RGB_ADD)
        screen.blit(sprite, sprite.get_rect(center=(x,y)))
        if isinstance(enemy, MaceLich):
            castle.draw_mace(screen,enemy,x,y)
        if isinstance(enemy, ShieldLich):
            castle.draw_shield(screen,enemy,x,y,game.time)
        if isinstance(enemy, CorruptBot):
            castle.bot_meter(screen,enemy,x,y,game.time)
        elif type(enemy) is DarkLich:
            rect(screen, '#150f2c', (x-23, y-34, 46, 7), border_radius=2)
            width = max(1, round(42*enemy.hp/enemy.max_hp))
            rect(screen, '#cc41e8', (x-21, y-32, width, 3))
            rect(screen, '#ffbaf9', (x-21, y-32, width, 1))
            for u in (-22,22):
                circle(screen, '#ffdb71', (x+u,y-31), 2)
        elif enemy.hp < enemy.max_hp:
            rect(screen, '#382442', (x-8, y+12, 16, 4))
            rect(screen, '#ff6154', (x-7, y+13, round(14*enemy.hp/enemy.max_hp), 2))


def effects(screen,g,x,y):
    combat=g.combat
    if g.pack.gauntlets:
        for i in range(8):
            age = (g.time*2.5+i*.38)%1
            u = x + (1 if i%2 else -1)*round(9+age*(i%4+3))
            v = y - 10 - round(age*13)
            rect(screen,'#ff6917' if age>.45 else '#fff064',(u,v,1,2))
    if combat.guard>0 or combat.counter>0:
        f=max(0,combat.counter/.26)
        radius=18+int((1-f)*19) if f else 18
        circle(screen,'#1c798d',(x,y-12),radius,3)
        circle(screen,'#affff6',(x,y-12),radius-1,2)
        for i in range(8):
            a=g.time*6+i*.7854
            px,py=x+round(cos(a)*radius),y-12+round(sin(a)*radius)
            circle(screen,'#ffffce',(px,py),2)
            if f:
                line(screen,'#fff085',(px,py),(px+10*cos(a),py+10*sin(a)),2)
    if combat.charge>.12:
        ready=combat.charge>=CHARGE_TIME
        c='#fffbb0' if ready else '#de87ff'
        rect(screen,'#231b32',(x-12,y-34,24,4))
        rect(screen,c,(x-11,y-33,int(22*combat.charge/CHARGE_TIME),2))
        for i in range(6):
            a=g.time*7+i*1.047
            r=10+round(6*(1-combat.charge/CHARGE_TIME))
            px,py=x+round(cos(a)*r),y-12+round(sin(a)*r)
            circle(screen,c,(px,py),2 if ready else 1)
    if combat.slam:
        for i in (-8,-4,4,8):
            line(screen,'#ffe05c',(x+i,y-32),(x+i,y-13),2)
    if combat.aftershock>0:
        r=int(54*(1-combat.aftershock/.26))
        ellipse(screen,'#fff39b',(x-r,y-4,2*r+1,8),2)
