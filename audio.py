"""Layered playback, with streamed music and reserved ambience/UI channels."""
from pathlib import Path
import pygame as pg

ROOT = Path(__file__).resolve().parent / 'assets' / 'audio'
UI = {'navigate', 'confirm', 'close', 'purchase', 'heal', 'equip', 'teleport'}
IMPORTANT = {'checkpoint', 'victory', 'hurt', 'laser_charge', 'laser', 'ready'}


def soundscape(game, title=False):
    if title:
        return 'valley', None
    if game.room == 'tavern':
        return 'inn', 'inn'
    if game.boss and game.boss.hp > 0:
        return 'boss', None
    if game.room:
        return 'castle', 'castle'
    return {'volcano': 'castle'}.get(game.biome, game.biome), game.biome


class Audio:
    def __init__(self, synthesized):
        self.enabled = bool(synthesized) and bool(pg.mixer.get_init())
        self.muted = False
        self.sounds = dict(synthesized)
        self.music = self.ambience = None
        self.pending = None
        self.switch_at = 0
        self.ambient_channel = 0
        self.last_played = {}
        if not self.enabled:
            return
        pg.mixer.set_num_channels(20)
        pg.mixer.set_reserved(4)
        for path in ROOT.glob('*.ogg'):
            if path.stem.startswith('music_'):
                continue
            try:
                self.sounds[path.stem] = pg.mixer.Sound(str(path))
            except (pg.error, OSError):
                continue
        if 'heal' in self.sounds:
            self.sounds['equip'] = self.sounds['heal']

    def mute(self, muted):
        self.muted = muted
        if self.enabled and muted:
            pg.mixer.stop()
            pg.mixer.music.stop()
            self.music = self.ambience = self.pending = None

    def play(self, name, game=None):
        if not self.enabled or self.muted:
            return
        if name == 'slash' and game and game.pack.hammer:
            name = 'hammer' if 'hammer' in self.sounds else name
        sound = self.sounds.get(name)
        if sound is None:
            return
        now = pg.time.get_ticks()
        cooldown = 250 if name == 'ice' else 80 if name in UI else 60
        if now - self.last_played.get(name, -10000) < cooldown:
            return
        self.last_played[name] = now
        channel = pg.mixer.Channel(2 if name in UI else 3) if name in UI | IMPORTANT else pg.mixer.find_channel()
        if channel is not None:
            channel.play(sound)
            channel.set_volume(.65 if name in UI else .8)

    def update(self, game, title=False, paused=False):
        if not self.enabled or self.muted:
            return
        music, ambience = soundscape(game, title)
        now = pg.time.get_ticks()
        if music != self.pending:
            self.pending = music
            self.switch_at = now + (300 if self.music else 0)
            if self.music:
                pg.mixer.music.fadeout(300)
                self.music = None
        if music != self.music and now >= self.switch_at:
            try:
                pg.mixer.music.load(str(ROOT / f'music_{music}.ogg'))
                pg.mixer.music.play(-1, fade_ms=500)
            except (pg.error, OSError):
                pass
            self.music = music
        pg.mixer.music.set_volume(.10 if paused else .26)
        if ambience != self.ambience:
            pg.mixer.Channel(self.ambient_channel).fadeout(500)
            self.ambient_channel = 1 - self.ambient_channel
            sound = self.sounds.get(f'ambient_{ambience}')
            if sound:
                pg.mixer.Channel(self.ambient_channel).play(sound, loops=-1, fade_ms=500)
            self.ambience = ambience
        pg.mixer.Channel(self.ambient_channel).set_volume(.12 if paused else .28)
