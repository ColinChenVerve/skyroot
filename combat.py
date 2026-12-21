"""Weapon timing, projectile movement and reusable practice targets."""
from collections import deque
from dataclasses import dataclass, field
from math import hypot, sin, cos

SWING = .16
TRAP_WINDOW = .34
SUPER_INTERVAL = .08
FIRE_INTERVAL = .108
CHAIN_WINDOW = 1.65
CHARGE_TIME = .55


@dataclass
class Bolt:
    x: float
    y: float
    vx: float
    vy: float
    life: float = .78
    charged: bool = False
    kind: str = 'bullet'
    damage: int = 1
    struck: set = field(default_factory=set)


@dataclass
class Target:
    x: float
    y: float
    max_hp = 30
    hp: int = 30
    hit: float = -10


class Combat:
    def __init__(self):
        self.targets = {}
        self.bolts = []
        self.impacts = []
        self.swing = self.recovery = 0.
        self.reload = -1.
        self.blade = self.aim = (1, 0)
        self.slashes = deque()
        self.shot_buffer = 0.
        self.combo = 0
        self.chain_time = 0.
        self.move = ''
        self.duration = SWING
        self.struck = set()
        self.connected = False
        self.rise_used = False
        self.dash_window = 0.
        self.power_flash = 0.
        self.guard = self.guard_delay = self.counter = 0.
        self.charge = 0.
        self.charging = self.release = self.parrying = False
        self.slam = False
        self.aftershock = 0.
        self.reverse = False
        self.trapped = None
        self.last_foe = None
        self.streak = 0

    def stop_super(self):
        if self.trapped is not None:
            self.move = ''
            self.swing = self.combo = self.chain_time = self.streak = 0
            self.trapped = self.last_foe = None

    def close_enough(self, game, foe):
        if not foe or not foe.hp:
            return False
        x,y = foe.closest(game.x, game.y-12) if foe is game.boss else (foe.x,foe.y)
        return hypot(x-game.x,y-game.y+12) <= 62+game.pack.weapon*6

    def parry(self):
        if self.guard_delay <= 0:
            self.parrying = True

    def press_blade(self, direction):
        self.slash(direction)
        self.charging = True
        self.charge = 0.

    def release_blade(self):
        if self.charging and self.charge >= CHARGE_TIME:
            self.release = True
        self.charging = False
        self.charge = 0.

    def confirm_hit(self, foe):
        # Each connected swing contributes once, regardless of how many enemies it hits.
        self.combo = min(3, self.combo + 1)
        self.chain_time = CHAIN_WINDOW
        self.last_foe = foe

    def slash(self, direction=None):
        # Keep quick taps in order, even during the previous swing.
        if len(self.slashes) < (2 if self.recovery > 0 else 3):
            self.slashes.append(direction)

    def fire(self):
        self.stop_super()
        self.shot_buffer = .22 + .21 * len(self.slashes)

    def update_targets(self, game):
        # Targets farther away than the active terrain need no simulation.
        nearby = {}
        for island in game.world.islands:
            n = island.number
            if game.room or n != 0:
                continue
            target = self.targets.get(n)
            if target is None:
                target = Target(72, island.top - 17)
            if target.hp == 0 and game.time - target.hit >= 3:
                target.hp = target.max_hp
            nearby[n] = target
        self.targets = nearby

    def start_move(self, game, aim_y):
        queued_direction = self.slashes.popleft()
        if queued_direction is not None:
            aim_y = queued_direction
        self.reverse = self.combo == 1
        self.blade = (game.facing, 0)
        self.reload = -1
        self.move = 'slash'
        self.duration, self.recovery = SWING, .205
        if self.trapped or (self.combo == 3 and not aim_y and self.dash_window <= 0):
            self.move = 'super'
            self.duration, self.recovery = .105, SUPER_INTERVAL
            self.reverse = self.streak % 2 == 1
        elif self.dash_window > 0:
            self.move = 'thrust'
            self.dash_window = 0
            self.duration = .19
        elif aim_y == -1:
            self.move = 'rise'
            self.blade = (0, -1)
            self.duration = .2
            if not self.rise_used:
                game.vy = -215 if game.floor else -165
                game.grace = game.buffer = 0
                game.floor = None
                game.bouncing = True
                self.rise_used = True
        elif aim_y == 1:
            self.blade = (0, 1)
            self.move = 'plunge'
            if not game.floor:
                game.vy = 290
                game.bouncing = False
        self.struck.clear()
        self.connected = False
        self.swing = self.duration
        return self.move

    def in_reach(self, dx, dy, bonus=0):
        ux, uy = self.blade
        reach = {'thrust': 66, 'rise': 55}.get(self.move, 48)
        return (-10 <= dx * ux + dy * uy <= reach + bonus
                and abs(dx * uy - dy * ux) < 26)

    def step(self, game, dt, firing, aim_y, moving):
        events = []
        self.update_targets(game)
        self.impacts = [hit for hit in self.impacts if game.time - hit[2] < .24]
        self.swing -= dt
        self.recovery -= dt
        self.reload -= dt
        self.chain_time -= dt
        if self.trapped and (self.chain_time <= 0 or self.parrying or firing
                             or not self.close_enough(game, self.trapped)):
            self.stop_super()
        if self.combo == 3 and self.chain_time <= 0:
            self.last_foe = None
        self.dash_window -= dt
        self.power_flash -= dt
        self.guard -= dt
        self.guard_delay -= dt
        self.counter -= dt
        self.aftershock -= dt
        if self.charging:
            if self.charge < CHARGE_TIME <= self.charge+dt:
                events.append('ready')
            self.charge = min(CHARGE_TIME, self.charge+dt)
        if self.parrying:
            self.parrying = False
            self.guard, self.guard_delay = .22, .82
            self.slashes.clear()
            self.swing = self.reload = 0
            events.append('guard')
        if self.release and not game.dashing:
            self.release = False
            self.bolts.append(Bolt(game.x,game.y-15,game.facing*316,0,
                                   kind='crescent',damage=6+game.pack.weapon*2))
            events.append('crescent')
        if self.slam and game.floor:
            self.slam = False
            self.aftershock = .26
            for side in (-1,1):
                self.bolts.append(Bolt(game.x,game.y-9,side*300,0,life=.35,
                                       kind='quake',damage=5+game.pack.weapon))
            events.append('quake')
        if self.chain_time <= 0:
            self.combo = 0
        if game.floor:
            self.rise_used = False

        first_new = len(self.bolts)
        if self.dash_window > 0 and (self.shot_buffer > 0 or firing) and not self.slashes:
            self.dash_window = self.shot_buffer = 0
            self.reload = .18
            self.aim = (game.facing,0)
            for a in (-.36,0,.36):
                self.bolts.append(Bolt(game.x,game.y-12,game.facing*390*cos(a),390*sin(a),damage=2+game.pack.blaster))
            events.append('volley')
        elif self.slashes and (self.recovery <= 0 or self.dash_window > 0):
            events.append(self.start_move(game, aim_y))
        elif (not game.dashing and not self.slashes and (firing or self.shot_buffer > 0)
              and self.reload <= 0 and self.swing <= 0):
            self.shot_buffer = 0
            self.reload = FIRE_INTERVAL
            ax = game.facing if moving or not aim_y else 0
            length = hypot(ax, aim_y)
            self.aim = (ax / length, aim_y / length)
            ux, uy = self.aim
            charged = self.combo >= 2
            if charged:
                self.combo = 0
                self.power_flash = .11
            speed = 610 if charged else 427
            lift = 10 if uy < -.45 else 0
            self.bolts.append(Bolt(game.x + ux * lift, game.y - 11 + uy * lift,
                                   ux * speed, uy * speed, charged=charged, damage=(3 if charged else 1)+game.pack.blaster))
            events.append('burst' if charged else 'shot')
        if game.boss:
            for shot in self.bolts[first_new:]:
                if shot.kind == 'bullet':
                    shot.life = 1.45
        self.shot_buffer -= dt

        def block(target):
            if not getattr(target, 'shield', False):
                return False
            target.shield = False
            target.blocked_at = game.time
            game.enemies.broken_shields.add(target.spawn_key)
            events.append('guard')
            return True

        def hit(target, damage, x, y):
            if game.difficulty == 'EASY' and not isinstance(target, Target):
                damage *= 2
            if getattr(target, 'barrier', 0):
                damage = target.absorb(damage, game.time)
                if not target.barrier:
                    events.append('guard')
            target.hit = game.time
            target.hp = max(0, round(target.hp - damage, 2))
            self.impacts.append((x, y, game.time, not target.hp))
            events.append('break' if not target.hp else 'hit')

        opponents = (*self.targets.values(), *game.enemies.active.values())
        if game.boss:
            opponents = (*opponents, game.boss)
        if self.guard > 0 and not game.dashing:
            for foe in opponents:
                if isinstance(foe, Target) or not foe.hp:
                    continue
                contact = (foe.touches(game) if hasattr(foe, "touches") else
                           abs(foe.x-game.x)<17 and abs(foe.y-game.y+12)<20)
                if contact:
                    self.guard = 0
                    self.counter = .26
                    game.flash = max(game.flash,.55)
                    game.dash_cooldown = 0
                    if foe is game.boss and not getattr(foe, 'stun_immune', False):
                        foe.stagger()
                    tough = foe is game.boss or getattr(foe, 'elite', False)
                    if not block(foe):
                        hit(foe,8+game.pack.weapon*2 if tough else foe.max_hp,game.x,game.y-13)
                    events.append('counter')
                    break
        if self.swing > 0 and self.move == 'super':
            # Capture just one nearby opponent. Never generate extra hits from a held key.
            if not self.struck:
                foe = self.trapped or self.last_foe
                if not any(t is foe for t in opponents) or not self.close_enough(game,foe):
                    foe = next((t for t in opponents if self.close_enough(game,t) and
                                (t.x-game.x)*game.facing >= -10), None)
                if foe is not None and block(foe):
                    self.struck.add(id(foe))
                elif foe is not None:
                    # Rage attacks still take slash damage, but only a parry interrupts them.
                    armored = (foe is game.boss and game.room == 'arena' and foe.enraged
                               and foe.phase in ('rage','windup','strike','followup'))
                    if not armored and not getattr(foe, 'stun_immune', False):
                        if not self.trapped and foe is game.boss:
                            game.boss.stagger()
                        self.trapped = foe
                    self.struck.add(id(foe))
                    self.chain_time = TRAP_WINDOW
                    self.streak += 1
                    self.blade = (1 if foe.x>=game.x else -1, 0)
                    x,y = foe.closest(game.x,game.y-12) if foe is game.boss else (foe.x,foe.y)
                    hit(foe, game.pack.damage + 1, x, y)
                    if foe.hp == 0:
                        self.stop_super()
                else:
                    # An empty super swing cannot restart the chain.
                    self.struck.add(None)
        elif self.swing > 0:
            ux, uy = self.blade
            for target in opponents:
                x,y = target.closest(game.x, game.y-12) if target is game.boss else (target.x, target.y)
                if (target.hp and id(target) not in self.struck
                        and self.in_reach(x-game.x, y-game.y+12, game.pack.weapon * 6)):
                    if block(target):
                        self.struck.add(id(target))
                        continue
                    if not self.connected:
                        self.confirm_hit(target)
                        self.connected = True
                    self.struck.add(id(target))
                    damage = game.pack.damage
                    if target is not game.boss:
                        # Keep a close target in reach for the follow-up.
                        if not getattr(target, 'stun_immune', False):
                            target.stun = .33 if self.combo < 3 else .46
                        if self.move in ('plunge', 'thrust'):
                            damage = damage * 2 if getattr(target, 'elite', False) else target.max_hp
                    hit(target, damage, x, y)
                    if uy == 1 and not game.floor:
                        game.vy = -224
                        game.bouncing = True
                        game.air_used = game.double_used = self.rise_used = False
        for bolt in self.bolts:
            bolt.x += bolt.vx * dt
            bolt.y += bolt.vy * dt
            bolt.life -= dt
            for target in opponents:
                inside = (target.contains(bolt.x, bolt.y) if hasattr(target, "contains") else
                          hypot(target.x - bolt.x, target.y - bolt.y) <= (23 if bolt.kind=='crescent' else 12))
                if target.hp and inside and id(target) not in bolt.struck:
                    bolt.struck.add(id(target))
                    # Scale ranged hits with the larger health pools of small foes.
                    damage = bolt.damage if target is game.boss else bolt.damage * 10
                    if not block(target):
                        hit(target, damage, bolt.x, bolt.y)
                    if target is game.boss or (not bolt.charged and bolt.kind=='bullet'):
                        bolt.life = 0
                        break
            if any(i.left <= bolt.x <= i.right and i.top <= bolt.y <= i.top + i.depth(bolt.x)
                   for i in game.world.islands):
                bolt.life = 0
        self.bolts = [b for b in self.bolts if b.life > 0]
        return events
