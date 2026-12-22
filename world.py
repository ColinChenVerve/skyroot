"""Skyroot's simulation. Coordinates are in pixels, with positive y down."""
from collections import deque
from dataclasses import dataclass
from math import sin
from random import Random
from combat import Combat
from adventure import STATIONS, SHOPS, Pack, IronKnight, ARENA_WIDTH, GROUND
from enemies import Enemies
from keep import CASTLE, BRIDGE, Bridge, SPACING, bridge_number
from cinder import VOLCANO, FORGE, LavaGolem
from frost import PASS, SUMMIT, WIPE, IceDragon

WIDTH, HEIGHT = 512, 288
DT = 1 / 120
SPEED, GRAVITY, JUMP = 137, 680, 268
FOOT = 5
CHECKPOINT = 200 * 16
DASH_STEPS = 17
DASH_COOLDOWN = .44
DIFFICULTIES = ('EASY', 'NORMAL', 'HARD')


@dataclass(frozen=True)
class Island:
    number: int
    left: int
    right: int
    top: int
    seed: int
    site: str = ""

    @property
    def center(self):
        return (self.left + self.right) // 2

    @property
    def is_checkpoint(self):
        return self.site in ('checkpoint', 'portal', 'summit')

    def depth(self, x):
        if self.site in ('ridge', 'summit'):
            return 320
        # A two-block shelf at each edge gives the slimes a level overhang.
        column = int((x - self.left) // 16)
        inset = min(column, (self.right - self.left) // 16 - 1 - column)
        if inset <= 1:
            return 32
        return 16 * min(7, inset + 1 + ((self.seed + column) % 3 == 0))

    @property
    def star(self):
        return self.center, self.top - 24


class World:
    """Keep only nearby terrain. Each island can be reproduced from either side."""
    def __init__(self, seed):
        self.seed = seed
        self.sites = {}
        self.extensions = {}
        self.planned = {1: (96, 1), -1: (112, -1)}
        # A gate on a checkpoint mark replaces the camp on that island.
        sites = dict.fromkeys(range(CHECKPOINT, CASTLE, CHECKPOINT), 'checkpoint')
        sites.update({750*16: 'tavern', 1000*16: 'portal', PASS: 'pass', SUMMIT: 'summit', VOLCANO: 'caldera', FORGE: 'forge'})
        sites.update({CASTLE: 'castle', BRIDGE: 'bridge'})
        self.bridges = {}
        self.castle_start = {}
        self.next_bridge = BRIDGE + SPACING
        for distance, site in sorted(sites.items()):
            self.plan(distance, site)
        self.islands = deque([self.make_island(0, -112)])
        self.update(0)

    def plan(self, distance, site):
        # Extend the approach in whole blocks so the landmark sits exactly on its mark.
        radius = {'summit': 432, 'forge': 224, 'caldera': 192, 'castle': 192, 'bridge': 304}.get(site, 160)
        for side, (edge, n) in self.planned.items():
            while True:
                width, gap, top = self.shape(n)
                start = edge + (gap if side > 0 else self.shape(n+1)[1])
                next_gap = self.shape(n+1)[1] if side > 0 else gap
                if start + width + next_gap > distance - radius:
                    break
                edge, n = start + width, n + side
            extra = (distance - start - radius) // 16 * 16
            self.extensions[n-side] = extra
            half = distance - start - extra
            if site == 'bridge':
                # The gap belongs to the right bank. The deck is a separate
                # temporary floor and never doubles as the player's safe island.
                # Split the height change evenly so either approach is jumpable.
                top = (self.shape(n-side)[2] + self.shape(n+2*side)[2]) // 2
                span = 144
                for k in (0,1):
                    right_bank = k == (1 if side > 0 else 0)
                    self.sites[n] = (half-span//2, span if right_bank else gap, top, 'bank')
                    n += side
                center = side*distance
                deck = Island(0, center-span//2, center+span//2, top, self.seed, 'bridge')
                self.bridges[bridge_number(center)] = Bridge(deck, self.seed + center)
            elif site == 'summit':
                # Three walkable terraces on each side share one rock face.
                for k in range(7):
                    level = min(k, 6-k)
                    width = (half-320, 112, 112, 192)[level]
                    outer = k == (0 if side > 0 else 6)
                    self.sites[n] = (width, gap if outer else 0, -32*level,
                                     'summit' if k == 3 else 'ridge')
                    n += side
            else:
                self.sites[n] = (half*2, gap, top, site)
                n += side
            if site == 'castle':
                self.castle_start[side] = n
            self.planned[side] = distance + half, n

    def shape(self, n):
        # The gap belongs to the island on its right.
        if n in self.sites:
            return self.sites[n][:3]
        if n == 0:
            return 208, 48, 0
        if n == 1:
            return 80, 48, -16
        rng = Random(self.seed + n * 7297)
        width = rng.choice((80, 80, 96, 96, 112, 128, 160))
        side = 1 if n > 0 else -1
        if side in self.castle_start and side*n >= side*self.castle_start[side]:
            width += 80
        gap = rng.choice((40, 40, 48, 56, 64, 72))
        top = round(3 * sin(n * .76) + 1.7 * sin(n * .31)) * -8
        return width + self.extensions.get(n, 0), gap, top

    def make_island(self, n, x):
        width, _, y = self.shape(n)
        return Island(n, x, x + width, y, self.seed + n * 571, self.sites[n][3] if n in self.sites else '')

    def update(self, x):
        # Fix both approaches before any of the extended terrain scrolls in.
        while abs(x) + WIDTH + 1200 >= self.next_bridge:
            self.plan(self.next_bridge, 'bridge')
            self.next_bridge += SPACING
        while self.islands[-1].right < x + WIDTH:
            last = self.islands[-1]
            n = last.number + 1
            self.islands.append(self.make_island(n, last.right + self.shape(n)[1]))
        while self.islands[0].left > x - WIDTH:
            first = self.islands[0]
            n = first.number - 1
            left = first.left - self.shape(first.number)[1] - self.shape(n)[0]
            self.islands.appendleft(self.make_island(n, left))
        while self.islands[0].right < x - WIDTH:
            self.islands.popleft()
        while self.islands[-1].left > x + WIDTH:
            self.islands.pop()


class Room:
    def __init__(self, arena):
        self.islands = (Island(0, 0, ARENA_WIDTH if arena else WIDTH, GROUND if arena else 231, 0),)

    def update(self, x):
        pass


class Game:
    def __init__(self, seed, difficulty='NORMAL'):
        self.difficulty = difficulty
        self.world = World(seed)
        self.x = self.y = self.vx = self.vy = 0.
        self.camera_x = self.camera_y = 0.
        self.facing = 1
        self.floor = self.safe = next(i for i in self.world.islands if i.number == 0)
        self.spawn_x = 0
        self.hit_volley = None
        self.buffer = self.grace = self.flash = 0.
        self.time = self.stride = 0.
        self.biome = 'valley'
        self.wipe_target = 'valley'
        self.wipe_boundary = PASS
        self.wipe = 0.
        self.wipe_direction = 1
        self.hint = 1.
        self.collected = set()
        self.best = 0
        self.checkpoint = 0
        self.checkpoints = set()
        self.travel_side = 1
        self.hp = 3
        self.pack = Pack()
        self.room = self.menu = self.notice = ''
        self.notice_time = self.selection = 0
        self.dialogue = 0
        self.boss = None
        self.gain = self.gold_time = 0
        self.enemies = Enemies()
        self.wings = 0
        self.combat = Combat()
        self.combat.update_targets(self)
        self.enemies.update(self, 0)
        self.last_tap = (0, -1.)
        self.dash_ticks = 0
        self.dash_cooldown = 0.
        self.double_used = self.air_used = self.bouncing = False
        self.trail = deque()
        self.audio_events = deque(maxlen=32)

    def notify(self, text):
        self.notice, self.notice_time = text, 1.65

    def earn(self, amount):
        self.pack.gold += amount
        self.gain = amount
        self.gold_time = 1.28

    def hurt(self, volley=None):
        self.hit_volley = volley
        if self.pack.shield:
            self.pack.shield -= 1
            self.notify('SHIELD BLOCK')
        else:
            self.hp -= 1
        self.flash = {'EASY': 2., 'NORMAL': 1.25, 'HARD': .8}[self.difficulty]

    def heal(self):
        if self.hp >= self.pack.max_hp:
            self.notify('HEALTH FULL')
        elif not self.pack.potions:
            self.notify('NO POTIONS')
        else:
            self.pack.potions -= 1
            self.hp = min(self.pack.max_hp, self.hp + 2)
            self.notify('HEALED')
            self.audio_events.append('heal')

    def destinations(self):
        stops = {0: 'START', 750: 'LANTERN INN', 1000: 'VARGOS', 1050: 'MOUNTAIN PASS',
                 1600: 'FROSTFALL RIDGE', SUMMIT // 16 - 25: 'LICH ASCENT', SUMMIT // 16: 'RIMEWING',
                 VOLCANO // 16: 'DARK LICH' if self.pack.dragon and not self.pack.dark_lich else 'CINDER PEAKS',
                 FORGE // 16: 'LAVA GOLEM', CASTLE // 16: 'DARK CASTLE'}
        # Always keep the ten landmark keys in the same order.
        for metres in sorted({abs(x)//16 for x in self.checkpoints}):
            stops.setdefault(metres, 'CHECKPOINT')
        return list(stops.items())

    def open_travel(self):
        self.menu = 'TELEPORT'
        self.audio_events.append('confirm')
        origin = self.outside[1].center if self.room else self.x
        self.travel_side = -1 if origin < 0 else 1
        self.selection = 0
        self.notice_time = self.hint = 0

    def save_checkpoint(self, island):
        if island.is_checkpoint and island.center != self.checkpoint:
            self.checkpoint = island.center
            self.checkpoints.add(island.center)
            self.hp = self.pack.max_hp
            self.notify(f'CHECKPOINT   {abs(island.center)//16}m')
            self.audio_events.append('checkpoint')

    def teleport(self, metres, side):
        if self.room:
            self.change_room('')
        mark = metres * 16 * side
        if abs(mark) >= BRIDGE and (abs(mark)-BRIDGE) % SPACING == 0:
            # Always arrive on solid stone, even after the collapse.
            mark -= 112 * side
        self.world.update(mark)
        target = next(i for i in self.world.islands if i.left <= mark < i.right)
        # Approach the two cinematic entrances from the previous biome.
        self.x = mark - 80*side if abs(mark) in (PASS, CASTLE) else mark
        self.floor = self.safe = target
        self.camera_x, self.camera_y = self.x, target.top
        self.biome = self.biome_at(abs(self.x))
        self.wipe = self.hint = self.notice_time = 0
        self.menu = ''
        self.reset_position()
        self.boss = None
        self.update_forge()
        self.facing = side
        self.flash = 1
        self.enemies.active.clear()
        self.enemies.wrecks.clear()
        self.enemies.shards.clear()
        self.enemies.update(self, 0)
        self.combat.update_targets(self)
        self.save_checkpoint(target)
        self.audio_events.append('teleport')
        if target.is_checkpoint:
            self.hp = self.pack.max_hp
        elif target.site == 'caldera':
            self.notify('DARK LICH' if self.pack.dragon and not self.pack.dark_lich else 'CINDER PEAKS')

    def update_forge(self):
        # Like the terrain, the encounter belongs to the island in world space.
        if self.safe.site != 'forge':
            if self.boss and self.combat.trapped is self.boss:
                self.combat.stop_super()
            self.boss = None
        elif self.boss is None and not self.pack.golem:
            self.boss = LavaGolem(self.safe, self.x)
        elif self.boss and self.boss.dead_time > 2.4:
            self.boss = None

    @property
    def snow(self):
        return self.biome == 'snow'

    @staticmethod
    def biome_at(distance):
        if distance >= CASTLE:
            return 'castle'
        if distance >= VOLCANO:
            return 'volcano'
        return 'snow' if distance > PASS else 'valley'

    def cross_pass(self):
        # The foreground keeps moving even when the player stops mid-crossing.
        distance = abs(self.x)
        if self.wipe > 0:
            previous = self.wipe
            self.wipe = max(0, self.wipe-DT)
            if previous > WIPE/2 >= self.wipe:
                self.biome = self.wipe_target
            if not self.wipe:
                self.notify({'valley':'SKYROOT VALLEY', 'snow':'FROSTFALL RIDGE',
                             'volcano':'CINDER PEAKS', 'castle':'DARK CASTLE'}[self.biome])
            return
        target = self.biome_at(distance)
        if target == self.biome:
            return
        pair = (target, self.biome)
        boundary = CASTLE if 'castle' in pair else VOLCANO if 'volcano' in pair else PASS
        if abs(distance-boundary)>250:
            self.biome = target
        elif abs(distance-boundary)>1:
            self.wipe_boundary = boundary
            self.wipe_target = target
            self.wipe = WIPE
            self.wipe_direction = (1 if self.x>0 else -1)*(1 if distance>boundary else -1)

    def nearby(self):
        if self.room == 'tavern':
            return next((name for x,name in STATIONS.items() if abs(self.x-x) < 34), '')
        if self.floor and self.floor.site in ('portal', 'summit', 'tavern') and abs(self.x-self.floor.center) < 40:
            return self.floor.site.upper()
        return ''

    def interact(self):
        place = self.nearby()
        if self.menu == 'TELEPORT':
            self.teleport(self.destinations()[self.selection][0], self.travel_side)
        elif self.menu:
            gold = self.pack.gold
            self.notify(self.pack.trade(self, self.menu, self.selection))
            if self.pack.gold != gold:
                self.audio_events.append('purchase')
        elif place == 'EXIT':
            self.change_room('')
        elif place=='SUMMIT':
            if self.pack.dragon:
                self.notify('THE PEAK IS CLEAR')
            else:
                self.change_room('summit')
        elif place in ('TAVERN', 'PORTAL'):
            if place == 'PORTAL' and self.pack.victory:
                self.notify('THE TEMPLE IS CLEAR')
            else:
                self.change_room('tavern' if place == 'TAVERN' else 'arena')
        elif self.room == 'tavern' and place:
            self.menu, self.selection, self.notice_time = place, 0, 0
            self.audio_events.append('confirm')
            self.dialogue = 0

    def select(self, direction):
        self.audio_events.append('navigate')
        if self.menu == 'TELEPORT':
            self.selection = (self.selection + direction) % len(self.destinations())
            return
        size = len(SHOPS[self.menu]) if self.menu in SHOPS else len(self.pack.quests(self))
        self.selection = (self.selection + direction) % size
        self.notice_time = 0

    def change_room(self, destination):
        self.room = destination
        self.menu = ''
        self.hint = self.notice_time = 0
        self.boss = None
        if destination:
            self.best = max(self.best, abs(self.floor.center) // 16)
            self.outside = self.world, self.floor, self.enemies
            self.world = Room(destination != 'tavern')
            self.enemies = Enemies()
            self.floor = self.world.islands[0]
            self.x = 78
            self.camera_x, self.camera_y = 224, 183
            if destination == 'summit':
                self.boss = IceDragon()
            elif destination == 'arena':
                self.boss = IronKnight()
        else:
            self.world, self.floor, self.enemies = self.outside
            self.x = self.floor.center
            self.camera_x, self.camera_y = self.x, self.floor.top
        self.reset_position()

    def reset_position(self):
        self.safe = self.floor
        self.y, self.spawn_x = self.floor.top, self.x
        self.vx = self.vy = self.grace = self.buffer = self.dash_ticks = self.dash_cooldown = 0
        self.flash = 0 if self.room else .6
        self.facing = 1
        self.double_used = self.air_used = self.bouncing = False
        self.last_tap = (0, -1.)
        self.wings = 0
        self.combat = Combat()
        self.trail.clear()

    @property
    def dashing(self):
        return self.dash_ticks > 0

    def tap(self, direction):
        """Called only on new horizontal presses, never from held keys."""
        last, when = self.last_tap
        self.last_tap = (direction, self.time)
        if last == direction and self.time - when <= .25:
            self.last_tap = (0, -1.)
            if self.dash_cooldown <= 0 and not self.air_used:
                self.dash_ticks = DASH_STEPS
                self.dash_cooldown = DASH_COOLDOWN
                self.facing = direction
                self.combat.stop_super()
                self.combat.slam = False
                self.combat.dash_window = .245
                self.combat.swing = 0
                self.combat.reload = -1.
                self.bouncing = False
                self.buffer = 0

    def jump(self, down=False):
        self.combat.stop_super()
        if down and not self.floor and not self.room == 'tavern' and not self.dashing:
            self.combat.slam = True
            self.vy = 425
            self.buffer = self.grace = 0
            return
        # A press slightly before landing still counts.
        self.buffer = .12

    def screen_position(self):
        return 224 + round(self.x) - round(self.camera_x), 183 + round(self.y) - round(self.camera_y)

    def step(self, direction, holding_jump, firing=False, aim_y=0):
        self.notice_time -= DT
        self.gold_time = max(0,self.gold_time-DT)
        if self.menu:
            return []
        events = []
        phased = self.dashing
        self.time += DT
        self.dash_cooldown = max(0, self.dash_cooldown - DT)
        while self.trail and self.time - self.trail[0][2] > .13:
            self.trail.popleft()
        self.wings = max(0,self.wings-DT)
        self.flash = max(0, self.flash - DT)
        if direction or self.buffer or firing or self.combat.slashes or self.hint < 1:
            self.hint = max(0, self.hint - DT * .65)
        if self.dashing:
            if self.dash_ticks == DASH_STEPS:
                events.append('dash')
            if self.dash_ticks % 3 == 2:
                self.trail.append((self.x, self.y, self.time, self.facing))
            self.vx, self.vy = self.facing * 480, 0
        elif direction:
            self.facing = direction
        if not self.dashing:
            accel = (1250 if self.floor else 860) * DT
            self.vx += max(-accel, min(accel, direction * SPEED - self.vx))
        if self.floor:
            self.grace = .09
            self.stride += abs(self.vx) * DT
        if self.buffer > 0 and self.grace > 0 and not self.dashing:
            self.vy = -JUMP
            self.buffer = self.grace = 0
            self.floor = None
            events.append('jump')
        elif (self.buffer > 0 and not self.double_used and not self.floor
              and not self.dashing and not self.combat.slam):
            self.buffer = 0
            self.wings = .22
            self.double_used = True
            self.vy = -224
            self.bouncing = True
            events.append('wings')
        self.buffer -= DT
        self.grace -= DT
        if not holding_jump and not self.bouncing and self.vy < -128:
            self.vy = -128
        if self.combat.trapped and not self.floor:
            # Stay level with an airborne opponent while chaining cuts.
            self.vy = 0
        elif not self.dashing:
            self.vy += GRAVITY * DT
        self.x += self.vx * DT
        if self.room:
            self.x = min(self.world.islands[0].right-26, max(26, self.x))
        old_y = self.y
        self.y += self.vy * DT
        self.world.update(self.x)
        if not self.room:
            self.cross_pass()
        previous = self.floor
        self.floor = None
        for island in self.world.islands:
            if island.site in ('ridge', 'summit') and old_y > island.top and island.left <= self.x < island.right:
                # A higher terrace is a wall until the player jumps above its lip.
                self.x = island.left - 1 if self.x < island.center else island.right
                self.vx = 0
            if (island.left - FOOT < self.x < island.right + FOOT
                    and old_y <= island.top <= self.y):
                if not previous and self.vy > 90:
                    events.append('land')
                self.vy = 0
                self.y = island.top
                self.floor = island
                if not self.room:
                    self.best = max(self.best, int(abs(self.x) / 16))
                # Save a position safely in from the edge, with room for a run-up.
                if island != self.safe:
                    self.safe = island
                    self.save_checkpoint(island)
                    self.spawn_x = max(island.left + 18, min(island.right - 18, self.x))
            if island.number and not island.site and island.number not in self.collected:
                sx, sy = island.star
                if abs(sx - self.x) < 12 and self.y - 33 <= sy <= self.y + 6:
                    self.collected.add(island.number)
                    self.earn(1)
                    events.append('star')
        if not self.room:
            bridge = self.world.bridges.get(bridge_number(self.x))
            if bridge:
                bridge.step(self, old_y, DT, events)
        if self.floor:
            self.double_used = self.air_used = self.bouncing = False
        if self.dashing:
            self.air_used = not self.floor
            self.dash_ticks -= 1
            if not self.dashing:
                self.vx = direction * SPEED
        if self.room == 'tavern':
            self.combat.slashes.clear()
            self.combat.shot_buffer = 0
            return events
        if self.room and self.boss:
            if self.room == 'arena' and 0 < self.boss.hp <= self.boss.max_hp//2 and not self.boss.enraged:
                self.boss.enter_rage(self)
                events.append('quake')
            if self.room == 'summit' and self.boss.hp:
                self.boss.summon(self, DT)
                for guard in self.enemies.active.values():
                    guard.stun = max(0, guard.stun-DT)
                    if guard is not self.combat.trapped and not guard.stun:
                        guard.step(self, DT)
            if self.combat.trapped is not self.boss:
                phase = self.boss.phase
                self.boss.step(self, DT)
                if self.boss.phase != phase and self.boss.phase in ('laser_charge', 'laser'):
                    events.append(self.boss.phase)
        else:
            self.update_forge()
            events.extend(self.enemies.update(self, DT))
            if self.boss:
                self.boss.step(self, DT, events)
        events.extend(self.combat.step(self, DT, firing, aim_y, direction))
        if self.boss and not self.room:
            if not self.boss.hp and not self.pack.golem:
                self.pack.golem = True
                self.audio_events.append('victory')
                self.earn(self.boss.reward)
                self.notice_time = 0
                events.extend(('quake','star'))
            elif not phased and not self.flash and self.boss.touches(self):
                self.hurt()
                events.append('hurt')
        elif self.boss:
            if self.boss.impact == .28:
                events.append('quake')
            if not self.boss.hp:
                self.enemies.active.clear()
                self.combat.stop_super()
                dragon = self.room == 'summit'
                if not (self.pack.dragon if dragon else self.pack.victory):
                    self.audio_events.append('victory')
                    self.earn(self.boss.reward)
                    if dragon:
                        self.pack.dragon = True
                    else:
                        self.pack.victory = True
                    events.append('star')
                if self.boss.dead_time > 2.4:
                    self.change_room('')
                    self.notify('PEAK CLEARED' if dragon else 'TEMPLE CLEARED')
                return events
            if self.enemies.resolve(self, phased):
                events.append('hurt')
            if not phased and not self.flash and self.combat.trapped is not self.boss and self.boss.touches(self):
                self.hurt()
                events.append('hurt')
            if not self.hp:
                self.hp = self.pack.max_hp
                self.change_room('')
                self.notify('TRY AGAIN AT THE PORTAL')
                events.append('return')
            return events
        if self.enemies.resolve(self, phased):
            events.append('hurt')
        if not self.hp and (self.checkpoint or self.biome == 'castle'):
            self.hp = self.pack.max_hp
            self.teleport(abs(self.checkpoint)//16, 1 if self.checkpoint > 0 else -1)
            self.flash = 2
            self.notify(f'CHECKPOINT   {abs(self.checkpoint)//16}m' if self.checkpoint else 'BACK AT START')
            return events + ['return']
        if self.y > self.camera_y + 138 or not self.hp:
            self.x, self.y = self.spawn_x, self.safe.top
            self.floor = self.safe
            self.vx = self.vy = self.buffer = 0
            self.hit_volley = None
            self.flash = 2 if not self.hp else 1
            if not self.hp:
                self.hp = self.pack.max_hp
                self.boss = None
            self.dash_ticks = 0
            self.double_used = self.air_used = self.bouncing = False
            self.trail.clear()
            self.last_tap = (0, -1.)
            self.combat = Combat()
            self.wings = 0
            self.combat.slashes.clear()
            self.combat.shot_buffer = 0
            events.append('return')
        # Keep the camera level during jumps.
        self.camera_y += (self.safe.top - self.camera_y) * DT * 4
        self.camera_x += (self.x + self.facing * 32 - 32 - self.camera_x) * DT * 7
        return events
