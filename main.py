"""Skyroot — run with ./play.command or .venv/bin/python main.py."""
import asyncio
import sys
import os
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1')

from array import array
from math import sin, tau
from random import randint, uniform
import pygame as pg

from art import draw_world, hero
from interface import hud
from menus import Menus, draw_title, draw_bag
from places import draw_location, draw_adventure_ui
from scenery import Sky
import winter
import volcano
from adventure import ARENA_WIDTH, ARENA_HEIGHT
from world import Game, WIDTH, HEIGHT, DT

JUMP_KEYS = (pg.K_SPACE,)
MOVE_KEYS = {pg.K_a: -1, pg.K_LEFT: -1, pg.K_d: 1, pg.K_RIGHT: 1}


def sounds():
    """Short synthesized cues. Allow play without an audio device."""
    try:
        pg.mixer.init(frequency=22050, size=-16, channels=1, buffer=512, allowedchanges=0)
    except pg.error:
        return {}

    def tone(start, end, length):
        samples = array('h')
        for i in range(round(22050 * length)):
            t = i / 22050
            phase = tau * t * (start + (end - start) * t / (2 * length))
            envelope = min(1, t * 240) * (1 - t / length) ** 2
            samples.append(round(4900 * sin(phase) * envelope))
        return pg.mixer.Sound(buffer=samples)

    return {'laser_charge': tone(360, 1850, .74), 'laser': tone(1220, 62, .39),
            'wings': tone(510,1450,.19), 'quake': tone(98,33,.31),
            'ready': tone(960,1290,.14), 'guard': tone(705,341,.12),
            'counter': tone(1730,425,.32), 'crescent': tone(1390,170,.28),
            'volley': tone(760,35,.18), 'jump': tone(360, 960, .16), 'land': tone(135, 44, .09),
            'star': tone(990, 1640, .28), 'return': tone(395, 180, .23),
            'shot': tone(630, 67, .091), 'slash': tone(1210, 115, .127),
            'dash': tone(256, 83, .20), 'break': tone(815, 1450, .18),
            'super': tone(1530, 270, .084), 'burst': tone(780, 48, .23),
            'rise': tone(260, 1210, .22), 'plunge': tone(760, 80, .17),
            'thrust': tone(920, 175, .19), 'hit': tone(197, 50, .095), 'hurt': tone(320, 36, .34)}


def vertical_aim(keys):
    return int(keys[pg.K_s] or keys[pg.K_DOWN]) - int(keys[pg.K_i] or keys[pg.K_w] or keys[pg.K_UP])


def new_game():
    return Game(randint(0, 2**31 - 1))


WEB = sys.platform == "emscripten"


def fit_frame(screen, window):
    frame = screen.get_rect().fit(window.get_rect())
    frame.size = max(1, frame.width), max(1, frame.height)
    return frame


def cancel_attacks(combat):
    """Discard pending inputs when a menu takes keyboard focus."""
    combat.charging = combat.release = False
    combat.charge = combat.shot_buffer = 0
    combat.slashes.clear()


async def main():
    pg.display.init()
    pg.display.set_caption('Skyroot — Cinder Peaks')
    pg.display.set_icon(pg.transform.scale_by(hero(0, 1, False), 3))
    width, height = pg.display.get_desktop_sizes()[0]
    scale = max(1, min(3, (width - 72) // WIDTH, (height - 110) // HEIGHT))
    if WEB:
        scale = 1
    window = pg.display.set_mode((WIDTH * scale, HEIGHT * scale), 0 if WEB else pg.RESIZABLE)
    field = screen = pg.Surface((WIDTH, HEIGHT))
    arena = pg.Surface((ARENA_WIDTH, ARENA_HEIGHT))
    sky = Sky()
    audio = sounds()
    audible = bool(audio)
    clock = pg.time.Clock()
    game = new_game()
    menus = Menus()
    particles = []
    paused = False
    elapsed = 0.
    mouse_down = False
    while True:
        elapsed += min(clock.tick(0 if WEB else 60) / 1000, .08)
        frame = fit_frame(screen, window)
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_q and event.mod & pg.KMOD_GUI:
                return
            if event.type == pg.WINDOWFOCUSLOST:
                if menus.started and not menus.title:
                    paused = True
            if menus.handle(event, game, frame):
                continue
            if ((event.type == pg.KEYUP and event.key == pg.K_j) or
                    (event.type == pg.MOUSEBUTTONUP and event.button == 3)):
                game.combat.release_blade()
            if event.type == pg.MOUSEBUTTONUP and event.button == 1:
                mouse_down = False
            if event.type == pg.MOUSEBUTTONDOWN:
                if not frame.collidepoint(event.pos):
                    continue
                if not paused and not game.menu and event.button == 1:
                    mouse_down = True
                    game.combat.fire()
                elif not paused and not game.menu and event.button == 3:
                    game.combat.press_blade(vertical_aim(pg.key.get_pressed()))
            if event.type == pg.KEYDOWN and not getattr(event, 'repeat', False):
                if not paused and game.menu in ('','TELEPORT') and pg.K_1 <= event.key <= pg.K_9:
                    index = event.key-pg.K_1
                    if index < len(game.destinations()):
                        if not game.menu:
                            game.open_travel()
                        game.selection = index
                        game.interact()
                        mouse_down = False
                        particles.clear()
                    continue
                if game.menu and not paused:
                    if game.menu == 'TELEPORT':
                        if event.key in MOVE_KEYS:
                            game.travel_side = MOVE_KEYS[event.key]
                            continue
                        if event.key == pg.K_t:
                            game.menu = ''
                            continue
                    if event.key == pg.K_ESCAPE:
                        game.menu = ''
                        game.notice_time = 0
                    elif event.key == pg.K_t:
                        game.dialogue += 1
                    elif event.key in (pg.K_w, pg.K_UP):
                        game.select(-1)
                    elif event.key in (pg.K_s, pg.K_DOWN):
                        game.select(1)
                    elif event.key in (pg.K_RETURN, pg.K_e):
                        game.interact()
                        particles.clear()
                    continue
                if event.key in (pg.K_ESCAPE, pg.K_p):
                    paused = not paused
                elif event.key == pg.K_m and audio:
                    audible = not audible
                elif paused and event.key == pg.K_n:
                    menus.title = True
                    menus.row = 0
                    paused = False
                elif paused and event.key == pg.K_r:
                    menus = Menus()
                    game = new_game()
                    particles.clear()
                    paused = False
                elif not paused and event.key in (pg.K_e, pg.K_RETURN):
                    game.interact()
                    mouse_down = False
                    particles.clear()
                elif not paused and event.key == pg.K_t:
                    game.open_travel()
                    mouse_down = False
                elif not paused and event.key == pg.K_h:
                    game.heal()
                elif not paused and event.key in JUMP_KEYS:
                    game.jump(vertical_aim(pg.key.get_pressed())>0)
                elif not paused and event.key == pg.K_l:
                    game.combat.parry()
                elif not paused and event.key in MOVE_KEYS:
                    game.tap(MOVE_KEYS[event.key])
                elif not paused and event.key == pg.K_j:
                    game.combat.press_blade(vertical_aim(pg.key.get_pressed()))
                elif not paused and event.key == pg.K_k:
                    game.combat.fire()
        keys = pg.key.get_pressed()
        direction = int(keys[pg.K_d] or keys[pg.K_RIGHT]) - int(keys[pg.K_a] or keys[pg.K_LEFT])
        jumping = any(keys[k] for k in JUMP_KEYS)
        aim_y = vertical_aim(keys)
        if paused or menus.title or menus.bag or game.menu:
            mouse_down = False
            cancel_attacks(game.combat)
            if paused or menus.title or menus.bag:
                elapsed = 0.
            game.last_tap = (0, -1.)
        firing = keys[pg.K_k] or mouse_down
        while elapsed >= DT:
            elapsed -= DT
            for effect in game.step(direction, jumping, firing, aim_y):
                if audible:
                    audio[effect].play()
                if effect in ('jump', 'land', 'star', 'dash'):
                    sparkle = effect == 'star'
                    for _ in range(10 if sparkle else 5):
                        particles.append([game.x, game.y - (18 if sparkle else 1),
                                          uniform(-46, 46), uniform(-69, -12),
                                          .36 if sparkle else .2,
                                          '#ffec68' if sparkle else '#edffb4'])
            for item in particles:
                item[0] += item[2] * DT
                item[1] += item[3] * DT
                item[3] += 211 * DT
                item[4] -= DT
            if particles:
                particles = [p for p in particles if p[4] > 0]
        screen = arena if game.room and game.boss else field
        t = pg.time.get_ticks() / 1000
        if menus.title:
            screen = field
            draw_title(screen, game, sky, menus.row, menus.started, t)
        else:
            if not game.room:
                backdrop = {'valley': sky.draw, 'snow': winter.sky, 'volcano': volcano.sky}[game.biome]
                backdrop(screen, game.camera_x, game.camera_y, game.time)
            draw_location(screen, game)
            draw_world(screen, game)
            for x, y, _, _, life, color in particles:
                pg.draw.rect(screen, color, (round(x - game.camera_x) + 224, round(y - game.camera_y) + 183,
                                             2 if life > .1 else 1, 2))
            winter.weather(screen,game)
            hud(screen, game, paused, audible)
            if not paused:
                draw_adventure_ui(screen, game)
        if menus.bag:
            if screen is arena:
                pg.transform.scale(arena, field.get_size(), field)
                screen = field
            draw_bag(screen, game, menus.item, t)
        if frame.size == window.get_size():
            if screen.get_size() == frame.size:
                window.blit(screen, (0, 0))
            else:
                pg.transform.scale(screen, frame.size, window)
        else:
            window.fill('#152135')
            pg.transform.scale(screen, frame.size, window.subsurface(frame))
        pg.display.flip()
        if WEB:
            await asyncio.sleep(0)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    finally:
        if not WEB:
            pg.quit()
