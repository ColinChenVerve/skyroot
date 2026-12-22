"""The high pass, its wildlife, and the second boss."""
from math import hypot, sin, cos, pi
from dataclasses import dataclass
from adventure import GROUND, ARENA_WIDTH, FURY

PASS = 1050 * 16
SUMMIT = 2000 * 16
WIPE = 1.05


@dataclass
class Shard:
    x: float
    y: float
    vx: float
    vy: float
    life: float = 2.4

    def step(self,dt):
        self.x += self.vx*dt
        self.y += self.vy*dt
        self.life -= dt

    def touches(self,g):
        return abs(self.x-g.x)<10 and abs(self.y-g.y+12)<15


class Spitter:
    max_hp = 30

    def __init__(self,island):
        self.home=island
        self.x = island.center+(island.right-island.left)//4
        self.y = island.top-12
        self.hp, self.stun, self.hit = self.max_hp, 0, -10
        self.timer, self.facing = .85,-1
        self.aim = (-1,0)

    def step(self,g,dt):
        dx,dy = g.x-self.x, g.y-11-self.y
        if abs(dx)>192 or g.safe.site:
            self.timer=.85
            return
        if self.timer>.28 and (dx or dy):
            length=hypot(dx,dy)
            self.aim=(dx/length,dy/length)
            self.facing=1 if dx>0 else -1
        self.timer-=dt
        if self.timer<=0:
            ux,uy=self.aim
            g.enemies.shards.append(Shard(self.x+ux*12,self.y+uy*12,ux*132,uy*132))
            g.audio_events.append('ice')
            self.timer=1.86


class Yeti:
    max_hp = 50

    def __init__(self,island):
        self.home=island
        self.x,self.y=island.center,island.top-19
        self.hp,self.stun,self.hit=self.max_hp,0,-10
        self.phase,self.timer,self.facing='walk',.45,-1

    def step(self,g,dt):
        self.timer-=dt
        if self.phase=='walk':
            self.facing=1 if g.x>self.x else -1
            if abs(g.x-self.x)>14:
                self.x=max(self.home.left+15,min(self.home.right-15,self.x+self.facing*dt*28))
            if self.timer<=0 and abs(g.x-self.x)<89 and not g.safe.site:
                self.phase,self.timer='warn',.48
        elif self.phase=='warn' and self.timer<=0:
            self.phase,self.timer='leap',.62
            self.start=self.x
            self.goal=max(self.home.left+15,min(self.home.right-15,g.x))
        elif self.phase=='leap':
            f=min(1.,1-self.timer/.62)
            self.x=self.start+(self.goal-self.start)*f
            self.y=self.home.top-19-40*sin(pi*f)
            if f>=1:
                self.phase,self.timer='walk',1.45
                for d in (-1,1):
                    g.enemies.shards.append(Shard(self.x,self.y+10,d*129,0,.49))


class Lich:
    """An armored guard winds up, rushes across its ledge, then recovers."""
    max_hp = 40

    def __init__(self, island):
        self.home = island
        self.x, self.y = island.center, island.top-17
        self.hp, self.stun, self.hit = self.max_hp, 0, -10
        self.facing = 1 if self.x < 0 else -1
        self.phase, self.timer = 'patrol', 0
        self.summoned = False

    def touches(self, g):
        dx = (g.x - self.x)*self.facing
        reach = 39 if self.phase == 'rush' else 14
        return -14 < dx < reach and abs(g.y-12-self.y) < 17

    def step(self, g, dt):
        self.timer -= dt
        dx = g.x-self.x
        if self.phase == 'patrol':
            if self.summoned or abs(dx)<125:
                self.facing = 1 if dx>0 else -1
                if abs(dx)<72 and abs(g.y-self.home.top)<40:
                    self.phase, self.timer = 'warn', .45
                else:
                    self.x += self.facing*dt*(61 if self.summoned else 24)
        elif self.phase == 'warn' and self.timer <= 0:
            self.phase, self.timer = 'rush', .28
        elif self.phase == 'rush':
            self.x += self.facing*dt*225
            if self.timer <= 0:
                self.phase, self.timer = 'rest', .85
        elif self.phase == 'rest' and self.timer <= 0:
            self.phase = 'patrol'
        self.x = max(self.home.left+16, min(self.home.right-16,self.x))


class DarkLich(Lich):
    """Pursue over gaps, committing to a landing spot before takeoff."""
    max_hp = 480
    stun_immune = True
    elite = True

    def __init__(self, island):
        super().__init__(island)
        self.x -= self.facing * 96
        self.summoned = True

    def touches(self, g):
        return not g.wipe and super().touches(g)

    def step(self, g, dt):
        if self.phase == 'leap':
            self.timer -= dt
            u = min(1., 1 - self.timer / .66)
            self.x = self.start + (self.goal - self.start) * u
            self.y = self.home.top - 17 + (self.landing.top - self.home.top)*u - 228*u*(1-u)
            if u == 1:
                self.home = self.landing
                self.phase, self.timer = 'rest', .27
        elif self.phase == 'patrol' and self.home != g.safe:
            self.facing = 1 if g.safe.number > self.home.number else -1
            dest = next((i for i in g.world.islands if i.number == self.home.number + self.facing), None)
            if dest is None or dest.is_checkpoint:
                return
            edge = self.home.right - 16 if self.facing > 0 else self.home.left + 16
            if abs(edge - self.x) > 2:
                self.x += self.facing * dt * 114
                return
            self.start, self.landing = self.x, dest
            self.goal = max(dest.left + 18, min(dest.right - 18, g.x))
            self.phase, self.timer = 'leap', .66
        else:
            super().step(g, dt)


class IceDragon:
    """Rimewing flies between perches, then descends within blade range."""
    name, loot, reward = 'RIMEWING', FURY, 100
    max_hp = 1800
    stun_immune = True
    beam_radius = 14

    def __init__(self):
        self.hp=self.max_hp
        self.x,self.y=ARENA_WIDTH-162.,GROUND-48.
        self.facing=-1
        self.hit=-10
        self.impact=self.dead_time=self.cycle=0
        self.shards=[]
        self.mark=0
        self.beams = ()
        self.volleys = 0
        self.summon_timer = 4.5
        self.runes = []
        self.summon_count = 0
        self.begin('perch',1.4)

    def summon(self, game, dt):
        """Summon guards independently of the current attack."""
        guards = game.enemies.active
        self.summon_timer -= dt
        fast = self.hp <= self.max_hp//2
        if self.summon_timer <= .95 < self.summon_timer + dt:
            space = 2 - len(guards)
            for side in (-1, 1):
                x = game.x + side*138
                if 42 <= x <= ARENA_WIDTH-42 and len(self.runes) < min(space, 2 if fast else 1):
                    self.runes.append(round(x))
        if self.summon_timer <= 0:
            for x in self.runes:
                guard = Lich(game.world.islands[0])
                guard.summoned = True
                guard.x = x
                guard.facing = 1 if game.x > x else -1
                guard.phase, guard.timer = 'rest', .38
                self.summon_count += 1
                guards[self.summon_count, Lich] = guard
            self.runes.clear()
            self.summon_timer = 7.5 if fast else 10.

    def begin(self,phase,duration):
        self.phase,self.timer,self.duration=phase,duration,duration
        self.ox,self.oy=self.x,self.y

    def closest(self,x,y):
        a,b=self.x-36*self.facing,self.x+79*self.facing
        return min(max(a,b),max(min(a,b),x)), min(self.y+35,max(self.y-22,y))

    def contains(self,x,y):
        u=(x-self.x)*self.facing
        return (-40<=u<=38 and self.y-27<=y<=self.y+43 or
                34<=u<=85 and self.y-25<=y<=self.y+7)

    def aim_lasers(self, g):
        # Lock each volley to the player's current lane, leaving room on either side.
        fast = self.hp <= self.max_hp//2
        spacing = 84 if fast else 108
        self.beams = tuple(range(round(g.x) % spacing, ARENA_WIDTH, spacing))
        self.begin('laser_charge', .76 if fast else 1.)

    def touches(self,g):
        return (self.hp>0 and ((self.phase=='swoop' and self.contains(g.x,g.y-12)) or
                (self.phase == 'laser' and any(abs(x-g.x) < self.beam_radius for x in self.beams)) or
                any(s.touches(g) for s in self.shards)))

    def step(self,g,dt):
        if not self.hp:
            self.dead_time+=dt
            return
        for s in self.shards:
            s.step(dt)
        self.shards=[s for s in self.shards if s.life>0 and -10<s.x<ARENA_WIDTH+10 and -20<s.y<GROUND+3]
        self.timer-=dt
        f=min(1.,1-self.timer/self.duration)
        ease=f*f*(3-2*f)
        fast=self.hp<=self.max_hp//2
        if self.phase == 'perch':
            self.y=self.oy+(GROUND-44-self.oy)*ease
            if self.timer<=0:
                self.begin('inhale',.65 if fast else 1.)
        elif self.phase=='inhale':
            self.y=self.oy-17*ease
            if f==1:
                self.breath_timer=0
                self.begin('breath',1.4)
        elif self.phase=='breath':
            self.breath_timer-=dt
            if self.breath_timer<=0:
                self.breath_timer=.145 if fast else .21
                vx=self.facing*(208 if fast else 168)
                vy=32+48*cos(pi*f)
                self.shards.append(Shard(self.x+80*self.facing,self.y-4,vx,vy))
                g.audio_events.append('ice')
            if f==1:
                self.begin('climb',.75)
        elif self.phase=='climb':
            self.y=self.oy+(GROUND-148-self.oy)*ease
            if f==1:
                self.mark=g.x
                self.begin('hail',.72 if fast else 1.)
        elif self.phase=='hail':
            if f==1:
                g.audio_events.append('ice')
                for i in range(-2 if fast else -1,3 if fast else 2):
                    self.shards.append(Shard(self.mark+55*i,0,0,302))
                self.begin('windup',.76)
        elif self.phase=='windup':
            if f==1:
                self.begin('swoop',1.05 if fast else 1.34)
        elif self.phase=='swoop':
            self.x=self.ox+(ARENA_WIDTH-2*self.ox)*ease
            self.y=self.oy+(GROUND-44-self.oy)*min(1,f*3)+8*sin(f*pi)
            if f==1:
                self.facing*=-1
                self.cycle+=1
                self.volleys = 3 if fast else 2
                self.aim_lasers(g)
        elif self.phase == 'laser_charge':
            self.y = self.oy + (GROUND-144-self.oy)*ease
            if f == 1:
                self.begin('laser', .32)
        elif self.phase == 'laser' and f == 1:
            self.volleys -= 1
            if self.volleys:
                self.aim_lasers(g)
            else:
                self.beams = ()
                self.begin('perch',1.65 if fast else 2.35)
