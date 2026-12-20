"""Small bitmap lettering and heads-up display."""
from functools import lru_cache
import pygame as pg
from pygame.draw import rect, polygon, line
from art import star
from combat import CHAIN_WINDOW, TRAP_WINDOW
from world import WIDTH as W, HEIGHT as H, DASH_COOLDOWN

# Each number encodes one five-pixel row.
GLYPHS = {
    "'":[4,4,8,0,0,0,0],
    'A':[14,17,17,31,17,17,17], 'B':[30,17,17,30,17,17,30],
    'C':[15,16,16,16,16,16,15], 'D':[30,17,17,17,17,17,30],
    'E':[31,16,16,30,16,16,31], 'F':[31,16,16,30,16,16,16],
    'G':[15,16,16,23,17,17,15], 'H':[17,17,17,31,17,17,17],
    'I':[31,4,4,4,4,4,31], 'J':[7,2,2,2,2,18,12],
    'K':[17,18,20,24,20,18,17], 'L':[16,16,16,16,16,16,31],
    'M':[17,27,21,21,17,17,17], 'N':[17,25,25,21,19,19,17],
    'O':[14,17,17,17,17,17,14], 'P':[30,17,17,30,16,16,16],
    'Q':[14,17,17,17,21,18,13], 'R':[30,17,17,30,20,18,17],
    'S':[15,16,16,14,1,1,30], 'T':[31,4,4,4,4,4,4],
    'U':[17,17,17,17,17,17,14], 'V':[17,17,17,17,17,10,4],
    'W':[17,17,17,21,21,21,10], 'X':[17,17,10,4,10,17,17],
    'Y':[17,17,10,4,4,4,4], 'Z':[31,1,2,4,8,16,31],
    '0':[14,17,19,21,25,17,14], '1':[4,12,4,4,4,4,14],
    '2':[14,17,1,2,4,8,31], '3':[30,1,1,14,1,1,30],
    '4':[2,6,10,18,31,2,2], '5':[31,16,16,30,1,1,30],
    '6':[14,16,16,30,17,17,14], '7':[31,1,2,4,8,8,8],
    '8':[14,17,17,14,17,17,14], '9':[14,17,17,15,1,1,14],
    ' ':[], '.':[0,0,0,0,0,0,4], '?':[14,17,1,2,4,0,4], '+':[0,4,4,31,4,4,0], '/':[1,1,2,4,8,16,16], 'm':[0,0,26,21,21,21,21]
}
WHITE, GOLD, DARK = '#fff9dc', '#ffdd66', '#182439'



@lru_cache(maxsize=128)
def lettering(text, color, size):
    img = pg.Surface((len(text) * 6 - 1, 7), pg.SRCALPHA)
    for i, char in enumerate(text):
        for y, row in enumerate(GLYPHS[char]):
            for x in range(5):
                if row & (16 >> x):
                    img.set_at((i * 6 + x, y), color)
    return pg.transform.scale_by(img, size)


def label(img, text, x, y, color=WHITE, size=1, center=False):
    letters = lettering(text, color, size)
    if center:
        x -= letters.get_width() // 2
    img.blit(letters, (x, y))


def panel(img, box):
    box = pg.Rect(box)
    rect(img, DARK, box.move(0, 1), border_radius=5)
    rect(img, '#47637b', box, border_radius=5)
    rect(img, '#22344b', box.inflate(-2, -2), border_radius=4)


def key(img, text, x, y):
    w = 9 + 6 * len(text)
    rect(img, '#a3c4c6', (x, y, w, 14), border_radius=2)
    rect(img, WHITE, (x, y, w, 12), border_radius=2)
    label(img, text, x + 5, y + 3, DARK)


def hud(img, game, paused, sound):
    if paused:
        tint = pg.Surface(img.get_size(), pg.SRCALPHA)
        tint.fill((13, 27, 44, 148))
        img.blit(tint, (0, 0))
        img = img.subsurface(((img.get_width()-W)//2,(img.get_height()-H)//2,W,H))
        panel(img, (60, 36, 392, 243))
        label(img, 'SKYROOT', 256, 47, GOLD, 2, True)
        label(img, 'PAUSED', 256, 69, center=True)
        for column, items in enumerate([
                [('A/D', 'MOVE'), ('SPACE', 'JUMP / AIR JUMP'), ('AA/DD', 'DASH'), ('E', 'INTERACT'),
                 ('K', 'SHOOT'), ('W/S', 'AIM UP/DOWN'), ('S+SPACE', 'AIR SLAM'), ('DASH+K','SPREAD SHOT')],
                [('J', 'SLASH'), ('HOLD J', 'RELEASE WAVE'), ('L', 'PARRY'),
                 ('W+J', 'RISING SLASH'), ('S+J', 'DIVE AND BOUNCE'), ('DASH+J', 'THRUST'),
                 ('3 HITS','TAP J SUPER SLASH'), ('2 HITS','K FOR PIERCING')]]):
            for i, (keys, action) in enumerate(items):
                row, x = 86 + i * 18, 80 + column * 186
                key(img, keys, x, row)
                label(img, action, x+59, row + 3)
        p = game.pack
        label(img, f'POTIONS {p.potions}    SHIELD {p.shield}    {game.difficulty}', 256, 231, GOLD, center=True)
        label(img, 'TAB INVENTORY   N TITLE MENU', 256, 244, '#86f7ff', center=True)
        label(img, 'T TELEPORT   H POTION   M SOUND   R NEW WORLD   ESC RESUME', 256, 258, WHITE, center=True)
    elif game.hint > 0:
        hint = pg.Surface((470, 30), pg.SRCALPHA)
        panel(hint, (0, 0, 470, 28))
        for x, keys, action in [(10, 'A/D', 'MOVE'), (79, 'SPACE', 'JUMP'),
                                (160, 'AA/DD', 'DASH'), (242, 'J', 'SLASH'), (311, 'K', 'SHOOT'), (378, 'T', 'TELEPORT')]:
            key(hint, keys, x, 7)
            label(hint, action, x + 15 + len(keys) * 6, 10)
            if x > 10:
                line(hint, '#47637b', (x - 6, 7), (x - 6, 20))
        hint.set_alpha(min(255, int(game.hint * 520)))
        img.blit(hint, (21, 246))
    distance = str(game.best if game.room else int(abs(game.x)/16)) + 'm'
    count = str(len(game.collected))
    divider = 38 + 6 * len(count)
    panel(img, (10, 10, divider + 22 + 6 * len(distance), 22))
    star(img, 22, 21)
    label(img, count, 33, 18)
    line(img, '#47637b', (divider, 15), (divider, 26))
    line(img, WHITE, (divider + 9, 15), (divider + 9, 26))
    polygon(img, '#ff7150', [(divider + 10, 15), (divider + 18, 18), (divider + 10, 21)])
    label(img, distance, divider + 23, 18)
    meter = divider + 37 + 6 * len(distance)
    if game.gold_time > 0 and not paused and not game.menu:
        amount = f'+{game.gain}   {game.pack.gold} GOLD'
        width = 32 + 6*len(amount)
        gold = pg.Surface((width,22),pg.SRCALPHA)
        panel(gold,(0,0,width,21))
        star(gold,11,10)
        label(gold,amount,23,7,GOLD)
        gold.set_alpha(min(255,round(game.gold_time*650)))
        img.blit(gold,(meter+58,10+round(5*min(1,game.gold_time))))
    panel(img, (meter, 10, 52, 22))
    ready = not game.air_used and game.dash_cooldown <= 0
    color = '#63f5ed' if ready else '#718b9c'
    for i in (0, 5):
        pg.draw.lines(img, color, False, [(meter+6+i, 17), (meter+10+i, 21), (meter+6+i, 25)], 2)
    rect(img, DARK, (meter+20, 18, 26, 6))
    rect(img, color, (meter+21, 19, round(24 * (1 - game.dash_cooldown / DASH_COOLDOWN)), 4))
    panel(img, (10, 36, 10+16*game.pack.max_hp, 19))
    for i in range(game.pack.max_hp):
        x, y = 16 + i * 16, 40
        color = '#ff5350' if i < game.hp else '#455773'
        polygon(img, color, [(x, y+1), (x+3, y), (x+6, y+2), (x+9, y),
                             (x+12, y+1), (x+12, y+5), (x+6, y+11), (x, y+5)])
        if i < game.hp:
            rect(img, '#ffceb2', (x+2, y+2, 3, 2))
    meter = max(meter, 24 + 16 * game.pack.max_hp)
    if game.combat.combo and not paused:
        panel(img, (meter, 36, 52, 19))
        for i, c in enumerate(('#62fcf3', '#dd93ff', GOLD)):
            x = meter+11+i*15
            polygon(img, c if i < game.combat.combo else '#455773',
                    [(x,40), (x+5,44), (x,48), (x-5,44)])
        limit = TRAP_WINDOW if game.combat.trapped else CHAIN_WINDOW
        line(img, GOLD, (meter+6,51), (meter+6+round(40*game.combat.chain_time/limit),51))
        if game.combat.combo == 3:
            text = 'TAP J  SUPER SLASH'
            if game.combat.trapped:
                text = f'TAP J   {3+game.combat.streak} HITS'
            panel(img,(meter+56,36,len(text)*6+14,19))
            label(img,text,meter+63,42,GOLD)
