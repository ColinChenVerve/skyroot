"""Skyroot — run with ./play.command or .venv/bin/python main.py."""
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
import castle
from adventure import ARENA_WIDTH, ARENA_HEIGHT
from world import Game, WIDTH, HEIGHT, DT
from audio import Audio

JUMP_KEYS = (pg.K_SPACE,)
MOVE_KEYS = {pg.K_a: -1, pg.K_LEFT: -1, pg.K_d: 1, pg.K_RIGHT: 1}


def sounds():
    """Short synthesized cues. Allow play without an audio device."""
    try:
        pg.mixer.init(frequency=44100, size=-16, channels=2, buffer=512, allowedchanges=0)
    except pg.error:
        return {}

    def tone(start, end, length):
        samples = array('h')
        for i in range(round(44100 * length)):
            t = i / 44100
            phase = tau * t * (start + (end - start) * t / (2 * length))
            envelope = min(1, t * 240) * (1 - t / length) ** 2
            sample = round(4900 * sin(phase) * envelope)
            samples.extend((sample, sample))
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


def main():
    pg.display.init()
    pg.display.set_caption('Skyroot — Dark Castle')
    pg.display.set_icon(pg.transform.scale_by(hero(0, 1, False), 3))
    width, height = pg.display.get_desktop_sizes()[0]
    scale = max(1, min(3, (width - 72) // WIDTH, (height - 110) // HEIGHT))
    window = pg.display.set_mode((WIDTH * scale, HEIGHT * scale), pg.RESIZABLE)
    field = screen = pg.Surface((WIDTH, HEIGHT))
    arena = pg.Surface((ARENA_WIDTH, ARENA_HEIGHT))
    sky = Sky()
    audio = Audio(sounds())
    audible = audio.enabled
    clock = pg.time.Clock()
    game = new_game()
    menus = Menus()
    particles = []
    paused = False
    elapsed = 0.
    mouse_down = False
    while True:
        elapsed += min(clock.tick(60) / 1000, .08)
        frame = screen.get_rect().fit(window.get_rect())
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_q and event.mod & pg.KMOD_GUI:
                return
            if event.type == pg.WINDOWFOCUSLOST:
                paused = True
            if event.type == pg.KEYDOWN and event.key == pg.K_m and not getattr(event, 'repeat', False):
                audible = audio.enabled and not audible
                audio.mute(not audible)
                continue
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
                if not paused and game.menu in ('','TELEPORT') and pg.K_0 <= event.key <= pg.K_9:
                    index = (event.key-pg.K_1) % 10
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
                            game.audio_events.append('close')
                            continue
                    if event.key == pg.K_ESCAPE:
                        game.menu = ''
                        game.audio_events.append('close')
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
        if paused or menus.title or menus.bag:
            mouse_down = False
            game.combat.charging = False
            game.combat.charge = 0
            game.combat.slashes.clear()
            game.combat.shot_buffer = 0
            elapsed = 0.
            game.last_tap = (0, -1.)
        firing = keys[pg.K_k] or mouse_down
        while elapsed >= DT:
            elapsed -= DT
            for effect in game.step(direction, jumping, firing, aim_y):
                audio.play(effect, game)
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
            particles = [p for p in particles if p[4] > 0]
        while game.audio_events:
            audio.play(game.audio_events.popleft(), game)
        audio.update(game, menus.title, paused or menus.bag or bool(game.menu))
        screen = arena if game.room and game.boss else field
        t = pg.time.get_ticks() / 1000
        if menus.title:
            screen = field
            draw_title(screen, game, sky, menus.row, menus.started, t)
        else:
            if not game.room:
                backdrop = {'valley': sky.draw, 'snow': winter.sky, 'volcano': volcano.sky,
                            'castle': castle.sky}[game.biome]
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
        window.fill('#152135')
        if frame.width > 0 and frame.height > 0:
            pg.transform.scale(screen, frame.size, window.subsurface(frame))
        pg.display.flip()


if __name__ == '__main__':
    try:
        main()
    finally:
        pg.quit()
