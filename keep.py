"""Dark Castle encounters and independent, breakable crossings."""
from dataclasses import dataclass, field
from random import Random
from math import hypot, sin, cos, pi
from frost import DarkLich, Lich, Shard

CASTLE = 3200 * 16
BRIDGE = 3500 * 16
SPACING = 100 * 16
SECOND_BRIDGE = BRIDGE + SPACING


def bridge_number(x):
    """Signed crossing number, counting outwards from the start on each route."""
    index = 1 + (abs(x) - BRIDGE + SPACING//2) // SPACING
    return int(max(0, index)) * (1 if x >= 0 else -1)


class Bridge:
    chance = .4
    warning = .65

    def __init__(self, deck, seed):
        self.deck = deck
        self.rng = Random(seed)
        self.state = 'ready'
        self.age = 0.

    def step(self, g, old_y, dt, events):
        deck = self.deck
        self.age += dt
        if self.state == 'cracking' and self.age >= self.warning:
            self.state, self.age = 'broken', 0.
            if abs(g.x-deck.center)<320:
                events.append('quake')
                g.audio_events.append('bridge')
        if self.state == 'broken':
            return
        if not deck.left <= g.x < deck.right:
            if self.state == 'holding' and g.floor:
                self.state = 'ready'
            return
        if g.floor or not old_y <= deck.top <= g.y:
            return
        if self.state == 'ready':
            self.age = 0.
            if self.rng.random() < self.chance:
                self.state = 'cracking'
                events.append('break')
                g.notify('BRIDGE BREAKING   JUMP')
                g.notice_time = self.warning
            else:
                self.state = 'holding'
        if g.vy>90:
            events.append('land')
        g.floor, g.y, g.vy = deck, deck.top, 0
        g.best = max(g.best, int(abs(g.x)/16))


class CastleLich(DarkLich):
    """Lesser hunters share the Dark Lich's leap, but not its boss reward."""
    max_hp = 96
    stun_immune = False
    elite = True

    def __init__(self, island):
        Lich.__init__(self, island)
        self.summoned = True
        self.origin = island.number
        self.hunting = False

    def step(self, g, dt):
        if g.wipe or g.biome != 'castle' or g.safe.site=='castle':
            return
        if not self.hunting and abs(g.x-self.x)>228:
            return
        self.hunting = True
        # Each guard defends its own island and the banks immediately beside it.
        if (self.phase == 'patrol' and self.home.number != self.origin
                and (self.home.number-self.origin)*(g.safe.number-self.home.number) > 0):
            Lich.step(self, g, dt)
        else:
            super().step(g, dt)

    def touches(self, g):
        return g.biome=='castle' and g.safe.site!='castle' and super().touches(g)


class ShieldLich(CastleLich):
    max_hp = 112

    def __init__(self, island):
        super().__init__(island)
        self.spawn_key = (island.number, type(self))
        self.shield = True
        self.blocked_at = -10


class MaceLich(CastleLich):
    max_hp = 144
    windup = .65
    swing = .24

    def step(self, g, dt):
        if self.phase in ('raise', 'smash'):
            self.timer -= dt
            if self.timer <= 0:
                if self.phase == 'raise':
                    self.phase, self.timer = 'smash', self.swing
                else:
                    self.phase, self.timer = 'rest', 1.15
            return
        super().step(g, dt)
        if self.phase == 'warn':
            self.phase, self.timer = 'raise', self.windup

    def touches(self, g):
        if super().touches(g):
            return True
        return (self.phase == 'smash' and self.timer < self.swing*.55
                and 0 < (g.x-self.x)*self.facing < 58 and abs(g.y-self.home.top)<28)


@dataclass
class Volley:
    hits: int = 0

    def connects(self):
        # Round cumulative damage to whole hearts: 1, 1, 2, 3, 3, 4.
        self.hits += 1
        return self.hits in (1, 3, 4, 6)


@dataclass
class Shell(Shard):
    """Pierce the hero once, then continue until hitting terrain."""
    struck: bool = False
    volley: Volley = field(default_factory=Volley)
    speed = 610


class CorruptBot:
    """Bridge sentry. Lock facing and aim during each telegraphed attack."""
    max_hp = 600
    max_barrier = 105
    reduction = .35
    burst_size = 6
    interval = .075
    charge_time = .60
    lock_time = .22
    elite = True
    stun_immune = True
    windup, sweep, recovery = .6, .30, .95

    def __init__(self, island):
        self.home = island
        self.facing = -1 if island.center>0 else 1
        self.x, self.y = island.center+self.facing*12, island.top-17
        self.hp, self.stun, self.hit = self.max_hp, 0, -10
        self.phase, self.timer = 'track', .4
        self.aim = self.facing, 0
        self.rounds = self.burst_size
        self.recoil = 0.
        self.trail_hp = self.hp
        self.barrier = self.max_barrier
        self.shattered_at = -10
        self.stride = self.velocity = self.jump_progress = 0.
        self.cooldown = 0.
        self.engaged = False

    def absorb(self, damage, time):
        # Keep fractional damage so even small hits get the full 35% reduction.
        absorbed = min(self.barrier, round(damage*self.reduction, 2))
        self.barrier = round(self.barrier-absorbed, 2)
        if absorbed and not self.barrier:
            self.shattered_at = time
        return round(damage-absorbed, 2)

    @property
    def thrust(self):
        if self.phase == 'spring':
            return .35*(1-self.timer/.11)
        if self.phase == 'leap':
            return .4+.6*sin(pi*self.jump_progress)
        if self.phase == 'land':
            return .4*self.timer/.12
        return 0.

    @property
    def cannon(self):
        return self.x-12*self.facing, self.y-33

    @property
    def wrist(self):
        if self.phase in ('aim','burst'):
            return 17-3*self.recoil/self.interval, 3
        if self.phase == 'run':
            return 17+4*sin(self.stride), -3+3*cos(self.stride)
        if self.phase in ('spring','leap'):
            return 19, -6-5*sin(self.jump_progress*pi)
        if self.phase == 'rev':
            return 16, -6*(1-self.timer/self.windup)
        if self.phase == 'cut':
            return 16+5*sin(self.timer/self.sweep*pi), -6*self.timer/self.sweep
        return 16, 0

    @property
    def blade_angle(self):
        if self.phase == 'run':
            return -.38+.17*cos(self.stride)
        if self.phase in ('spring','leap'):
            return -.55-.3*sin(self.jump_progress*pi)
        if self.phase == 'rev':
            return -1.32 + self.timer/self.windup
        if self.phase == 'cut':
            return -1.32 + 1.77*(1-self.timer/self.sweep)
        if self.phase == 'recover':
            return -.32 + .77*(self.timer/self.recovery)**3
        return -.32

    def blade_point(self, reach, offset=0):
        """Rotate blade coordinates around the wrist for drawing and damage."""
        c, s = cos(self.blade_angle), sin(self.blade_angle)
        x,y = self.wrist
        return (self.facing*(x+reach*c-offset*s), y+reach*s+offset*c)

    def travel(self, g, dt):
        """Commit to the neighboring ledge before launch, even if the hero turns."""
        if self.phase == 'spring':
            if self.timer <= 0:
                self.phase, self.timer = 'leap', self.flight
            return
        if self.phase == 'leap':
            u = self.jump_progress = min(1., 1-self.timer/self.flight)
            self.x = self.start + (self.goal-self.start)*u
            self.y = (self.home.top-17 + (self.landing.top-self.home.top)*u
                      - 400*self.flight**2*u*(1-u) - 16*sin(pi*u)**2)
            if u >= 1:
                self.home = self.landing
                self.y = self.home.top-17
                self.phase, self.timer = 'land', .12
            return

        d = self.facing
        crossing = self.home != g.safe
        if crossing:
            dest = next((i for i in g.world.islands if i.number == self.home.number+d), None)
            if dest is None or abs(dest.center) <= CASTLE:
                self.phase = 'track'
                return
            target = self.home.right-22 if d>0 else self.home.left+22
        else:
            target = max(self.home.left+22,min(self.home.right-22,g.x-d*43))
        self.phase = 'run'
        self.velocity = min(205, self.velocity+960*dt)
        delta = max(-self.velocity*dt,min(self.velocity*dt,target-self.x))
        self.x += delta
        self.stride += abs(delta)*.122
        if self.x == target:
            self.velocity = 0
            if crossing:
                self.start, self.landing = self.x, dest
                self.goal = dest.left+36 if d>0 else dest.right-36
                self.flight = .56 + abs(self.goal-self.start)*.0013
                self.jump_progress = 0
                self.phase, self.timer = 'spring', .11
            else:
                self.phase = 'track'


    def target(self, g, lead=0):
        self.facing = 1 if g.x >= self.x else -1
        x, y = self.cannon
        dx, dy = g.x-x, g.y-12-y
        distance = hypot(dx, dy)
        if lead:
            # Predict a short run or jump. Dashes can still evade the locked volley.
            t = lead + distance/Shell.speed
            dx += max(-72, min(72, g.vx*t))
            if not g.floor:
                dy += min(g.safe.top-g.y, g.vy*t+340*t*t)
        length = hypot(dx,dy)
        if length:
            self.aim = dx/length, dy/length
        return distance

    def fire(self, g):
        x, y = self.cannon
        ux, uy = self.aim
        if self.rounds == self.burst_size:
            self.volley = Volley()
        g.enemies.shards.append(Shell(x+ux*36, y+uy*36, ux*Shell.speed, uy*Shell.speed,
                                      1.2, volley=self.volley))
        self.recoil = self.interval
        self.rounds -= 1
        if self.rounds:
            self.phase, self.timer = 'burst', self.interval
        else:
            self.phase, self.timer = 'reload', .38
            self.cooldown = 3.2

    def step(self, g, dt):
        self.timer -= dt
        self.recoil = max(0, self.recoil-dt)
        self.cooldown = max(0, self.cooldown-dt)
        if g.time-self.hit > .22:
            self.trail_hp = max(self.hp,self.trail_hp-310*dt)
        if self.phase in ('spring','leap'):
            self.travel(g, dt)
            return
        if self.phase in ('aim','burst'):
            if self.phase=='aim' and self.timer>self.lock_time:
                self.target(g, self.timer)
            if self.timer <= 1e-9:
                self.fire(g)
            return
        if self.phase == 'rev':
            if self.timer <= 0:
                self.phase, self.timer = 'cut', self.sweep
            return
        if self.phase == 'cut':
            if self.timer <= 0:
                self.phase, self.timer = 'recover', self.recovery
            return
        if self.timer > 0 and self.phase in ('recover', 'reload', 'land'):
            return
        if self.phase != 'run':
            self.velocity = 0
        self.phase = 'track'
        dist = self.target(g)
        if self.timer > 0:
            return
        if abs(g.x-self.x) <= 64 and abs(g.y-self.home.top)<56:
            self.engaged = True
            self.phase, self.timer = 'rev', self.windup
            return
        # Keep closing the gap when the player is fleeing across platforms.
        escaping = self.engaged and g.vx*self.facing > 80 and self.home != g.safe
        if dist<335 and not self.cooldown and not escaping:
            self.engaged = True
            self.rounds = self.burst_size
            self.phase, self.timer = 'aim', self.charge_time
        elif self.engaged:
            self.travel(g, dt)

    def touches(self, g):
        dx, dy = g.x-self.x, g.y-13-self.y
        if abs(dx)<19 and -32<dy<21:
            return True
        if self.phase == 'cut':
            for reach, offset in ((10,0),(19,1),(28,1),(36,-2),(43,-8)):
                x,y = self.blade_point(reach,offset)
                if abs(dx-x)<11 and abs(dy-y)<17:
                    return True
        return False

    def contains(self, x, y):
        return abs(x-self.x)<=16 and -25<=y-self.y<=16


class BotWreck:
    """A detached visual effect. No collision, AI, health bar or attack updates."""
    blast = .52
    duration = 1.48

    def __init__(self, bot):
        self.bot = bot
        self.age = 0.
        self.x, self.y = bot.x, bot.y
        self.vx = (bot.goal-bot.start)/bot.flight*.5 if bot.phase=='leap' else 0
        self.vy = 0
        self.grounded = bot.phase != 'leap'
        bot.phase = 'shutdown'
        bot.recoil = bot.barrier = 0

    def step(self, world, dt):
        self.age += dt
        if not self.grounded and self.age <= self.blast:
            old = self.y+17
            self.vy += 680*dt
            self.x += self.vx*dt
            self.y += self.vy*dt
            for island in world.islands:
                if island.left<=self.x<island.right and old<=island.top<=self.y+17:
                    self.y = island.top-17
                    self.grounded = True
                    break
        return self.age-dt < self.blast <= self.age
