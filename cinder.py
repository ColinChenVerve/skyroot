"""Creatures of the volcanic islands. Locations are in world pixels."""
from math import hypot, sin
from frost import Shard
from adventure import GAUNTLETS

VOLCANO = 2500 * 16


class Fireball(Shard):
    """Fast, straight ember cast by a fire sprite."""


class FireSkeleton:
    max_hp = 50

    def __init__(self, island):
        self.home = island
        self.x, self.y = island.center, island.top-17
        self.hp, self.stun, self.hit = self.max_hp, 0, -10
        self.phase, self.timer, self.facing = 'walk', 0, -1

    def step(self, g, dt):
        self.timer -= dt
        dx = g.x-self.x
        if self.phase == 'walk':
            if abs(dx)>5:
                self.facing = 1 if dx>0 else -1
            if abs(dx)<58 and abs(self.home.top-g.y)<44 and not g.safe.site:
                self.phase, self.timer = 'windup', .5
            elif abs(dx)<148:
                self.x += self.facing*dt*38
        elif self.phase == 'windup' and self.timer<=0:
            self.phase, self.timer = 'cut', .22
        elif self.phase == 'cut':
            self.x += self.facing*dt*66
            if self.timer<=0:
                self.phase, self.timer = 'recover', .95
        elif self.phase == 'recover' and self.timer<=0:
            self.phase = 'walk'
        self.x = max(self.home.left+14,min(self.home.right-14,self.x))

    def touches(self, g):
        dx = self.facing*(g.x-self.x)
        return -13 < dx < (49 if self.phase=='cut' else 13) and abs(g.y-12-self.y)<18


class FireSprite:
    max_hp = 30

    def __init__(self, island):
        self.home = island
        self.x, self.y = island.center, island.top-50
        self.hp, self.stun, self.hit = self.max_hp, 0, -10
        self.phase, self.timer, self.facing = 'float', .7, -1
        self.angle = island.seed % 6

    def step(self, g, dt):
        self.angle += dt*2.7
        self.timer -= dt
        if self.phase == 'float':
            self.x = self.home.center + sin(self.angle*.7)*26
            self.y = self.home.top - 52 + sin(self.angle)*15
            self.facing = 1 if g.x>self.x else -1
            if self.timer<=0 and abs(g.x-self.x)<178 and not g.safe.site:
                self.phase, self.timer = 'flare', .56
                self.aim = (g.x-self.x, g.y-12-self.y)
        elif self.timer<=0:
            if not g.safe.site:
                dx,dy = self.aim
                length = hypot(dx,dy)
                if length:
                    for side in (-.15,.15):
                        vx = 155*(dx-side*dy)/length
                        vy = 155*(dy+side*dx)/length
                        g.enemies.shards.append(Fireball(self.x,self.y,vx,vy,1.8))
            self.phase, self.timer = 'float', 1.65


FORGE = 2900 * 16


class LavaGolem:
    """An outdoor miniboss. The origin is at the midpoint between its feet."""
    max_hp = 1000
    name, loot, reward = 'LAVA GOLEM', GAUNTLETS, 50
    stun_immune = True

    def __init__(self, island, player_x):
        self.home = island
        self.x, self.y = island.center, island.top
        if abs(self.x-player_x) < 70:  # Teleporting onto the center of the island.
            self.x += 118 if player_x >= 0 else -118
        self.facing = 1 if player_x > self.x else -1
        self.hp, self.hit = self.max_hp, -10
        self.dead_time = self.stride = 0.
        self.waves, self.vents = [], []
        self.hot = False
        self.next_slam = True
        self.begin('wake', .84)

    def begin(self, phase, duration):
        self.phase, self.timer, self.duration = phase, duration, duration

    @property
    def progress(self):
        return min(1., 1-self.timer/self.duration)

    def closest(self, x, y):
        return max(self.x-29,min(x,self.x+29)), max(self.y-79,min(y,self.y-4))

    def contains(self, x, y):
        return abs(x-self.x) <= 32 and self.y-82 <= y <= self.y

    def touches(self, g):
        if not self.hp:
            return False
        altitude = self.y-g.y
        if self.phase == 'erupt' and altitude < 79:
            return any(abs(g.x-x)<15 for x in self.vents)
        if altitude >= 23:
            return False
        return ((self.phase=='impact' and abs(g.x-self.x)<68)
                or any(abs(g.x-x)<13 for x,v in self.waves))

    def mark_vents(self, g):
        count = 2 if self.hot else 1
        self.vents = [g.x+i*66 for i in range(-count,count+1)
                      if self.home.left+6 < g.x+i*66 < self.home.right-6]
        self.begin('mark', .86 if self.hot else 1.08)

    def step(self, g, dt, events):
        if not self.hp:
            self.dead_time += dt
            return
        if not self.hot and self.hp <= self.max_hp//2:
            self.hot = True
            g.combat.stop_super()
            self.waves.clear()
            self.mark_vents(g)
            self.next_slam = True
        self.waves = [(x+v*dt,v) for x,v in self.waves if self.home.left<x<self.home.right]
        self.timer -= dt
        if self.phase == 'walk':
            dx = g.x-self.x
            if abs(dx)>5:
                self.facing = 1 if dx>0 else -1
            if abs(dx)>55:
                speed = 85 if self.hot else 58
                self.stride += speed*dt*.12
                self.x = max(self.home.left+66, min(self.home.right-66,
                             self.x+self.facing*speed*dt))
        if self.timer>0:
            return
        if self.phase == 'walk':
            if self.next_slam:
                self.begin('lift', .58 if self.hot else .81)
            else:
                self.mark_vents(g)
            self.next_slam = not self.next_slam
        elif self.phase == 'lift':
            self.begin('swing', .18)
        elif self.phase == 'swing':
            g.audio_events.append('lava')
            self.begin('impact', .19)
            speed = 228 if self.hot else 178
            self.waves = [(self.x+d*47, d*speed) for d in (-1,1)]
            events.append('quake')
        elif self.phase == 'mark':
            g.audio_events.append('lava')
            self.begin('erupt', .40)
            events.append('quake')
        elif self.phase in ('erupt','impact'):
            self.vents.clear()
            self.begin('rest', .56 if self.hot else .88)
        else:
            self.begin('walk', .62 if self.hot else 1.)
