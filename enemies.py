"""Island patrols. All positions are sprite centers in world coordinates."""
from math import cos, sin, pi
from keep import CASTLE, SECOND_BRIDGE, SPACING, CastleLich, ShieldLich, MaceLich, CorruptBot, Shell, BotWreck
from cinder import FireSkeleton, FireSprite, VOLCANO
from frost import Spitter, Yeti, Lich, DarkLich, PASS, SUMMIT



class Slime:
    max_hp = 30

    def __init__(self, island):
        self.home = island
        self.hp = self.max_hp
        self.hit = -10
        self.stun = 0
        self.facing = -1 if island.number > 0 else 1
        self.speed = 22 + island.seed % 11
        self.distance = (island.right - island.left) * (.30 + .04 * (island.seed % 11))
        self.hang = 0
        self.place()

    def place(self):
        # Trace the grass, the cliff face, then the flat underside of its lip.
        left, right, top = self.home.left, self.home.right, self.home.top
        width = right - left
        self.side = 1 if self.distance > width else -1
        offset = self.distance - width if self.side == 1 else -self.distance
        edge = right if self.side == 1 else left
        self.angle = 0
        if offset <= 0:
            self.x, self.y = left + self.distance, top - 7
        elif offset < 11:
            theta = offset * pi / 22
            self.angle = -self.side * theta * 180 / pi
            self.x, self.y = edge + self.side * 7 * sin(theta), top - 7 * cos(theta)
        elif offset < 43:
            self.angle = -self.side * 90
            self.x, self.y = edge + self.side * 7, top + offset - 11
        elif offset < 54:
            theta = (offset - 43) * pi / 22
            self.angle = -self.side * (90 + theta * 180 / pi)
            self.x, self.y = edge + self.side * 7 * cos(theta), top + 32 + 7 * sin(theta)
        else:
            self.angle = 180
            self.x, self.y = edge - self.side * (offset - 54), top + 39

    def step(self, game, dt):
        if self.hang > 0:
            self.hang -= dt
            return
        width = self.home.right - self.home.left
        speed = self.speed if 0 <= self.distance <= width else 46
        self.distance += self.facing * dt * speed
        if self.distance >= width + 69 or self.distance <= -69:
            self.facing *= -1
            self.hang = 1.2
        self.place()


class Bird:
    max_hp = 20

    def __init__(self, island):
        self.home = island
        self.hp = self.max_hp
        self.hit = -10
        self.stun = 0
        self.phase = 'patrol'
        self.timer = 0.
        self.x, self.y = island.center, island.top - 65
        self.facing = -1
        self.cooldown = .55

    def step(self, game, dt):
        self.timer += dt
        self.cooldown -= dt
        t = game.time + self.home.number * 2
        perch_x = self.home.center + 32 * sin(t * 1.4)
        perch_y = self.home.top - 69 + 7 * sin(t * 2.8)
        if self.phase == 'patrol':
            self.x, self.y = perch_x, perch_y
            self.facing = 1 if cos(t * 1.4) > 0 else -1
            if (self.cooldown <= 0 and abs(self.home.center - game.x) < 105
                    and game.y < self.home.top + 16 and game.safe.number != 0):
                self.phase, self.timer = 'warn', 0
                self.facing = 1 if game.x > self.x else -1
                self.ox, self.oy = self.x, self.y
        elif self.phase == 'warn':
            self.y = self.oy - 9 * min(1., self.timer / .35)
            if self.timer >= .52:
                self.phase, self.timer = 'dive', 0
                self.ox, self.oy = self.x, self.y
                # Commit to a point so the player can dodge after the warning.
                self.tx = game.x + max(-15, min(15, game.vx * .10))
                self.ty = min(game.y - 11, self.home.top - 10)
                self.facing = 1 if self.tx > self.x else -1
        elif self.phase == 'dive':
            f = min(1., self.timer / .43)
            self.x = self.ox + (self.tx - self.ox) * f
            self.y = self.oy + (self.ty - self.oy) * sin(f * pi / 2)
            if f == 1:
                self.phase, self.timer = 'rise', 0
                self.ox, self.oy = self.x, self.y
        else:
            f = min(1., self.timer / .94)
            self.x = self.ox + (perch_x - self.ox) * f + 32 * self.facing * sin(f * pi)
            self.y = self.oy + (perch_y - self.oy) * f
            if f == 1:
                self.phase, self.timer, self.cooldown = 'patrol', 0, 1.25


class Enemies:
    def __init__(self):
        self.active = {}
        self.defeated = set()
        self.broken_shields = set()
        self.shards = []
        self.wrecks = []

    def update(self, game, dt):
        nearby = {}
        for shard in self.shards:
            shard.step(dt)
        self.shards=[s for s in self.shards if s.life>0 and abs(s.x-game.x)<440 and
                     not any(i.left<=s.x<i.right and i.top<=s.y<i.top+i.depth(s.x)
                             for i in game.world.islands)]
        for island in game.world.islands:
            n = island.number
            far_bank = island.site == 'bank' and abs(island.center) >= SECOND_BRIDGE and (
                abs(island.center) % SPACING < SPACING//2)
            if not n or (island.site not in ('', 'ridge') and not far_bank):
                continue
            kinds = (Slime, Bird) if abs(n) % 4 == 1 else ((Slime,) if n % 2 == 0 else (Bird,))
            if abs(island.center) > CASTLE:
                if far_bank:
                    kinds = (CorruptBot,)
                elif abs(n) % 3 == 0:
                    continue
                elif abs(island.center) > CASTLE + 70*16 and abs(n) % 9 in (2, 7):
                    kinds = (MaceLich,)
                else:
                    kinds = (CastleLich,) if n % 2 == 0 else (ShieldLich,)
            elif abs(island.center) > VOLCANO:
                kinds = (FireSkeleton,) if n % 2 == 0 else (FireSprite,)
            elif abs(island.center) > PASS:
                kinds=(Spitter,) if abs(n)%2==0 else (Yeti,)
            if island.site == 'ridge':
                kinds = (Lich,)
            elif game.pack.dragon and SUMMIT < abs(island.center) < VOLCANO and n % 3 == 0:
                kinds += (Lich,)
            for kind in kinds:
                key = n, kind
                if key in self.defeated:
                    continue
                enemy = self.active.get(key)
                if enemy is None:
                    enemy = kind(island)
                    if kind is ShieldLich and key in self.broken_shields:
                        enemy.shield = False
                    if kind is Lich and not island.site:
                        enemy.x = island.center - (island.right - island.left)//4
                enemy.stun = max(0, enemy.stun-dt)
                if enemy is not game.combat.trapped and enemy.stun <= 0:
                    enemy.step(game, dt)
                nearby[key] = enemy
        # A pursuing bot can outlive the bank that supplied its spawn key.
        for key, bot in self.active.items():
            if isinstance(bot, CorruptBot) and key not in nearby and abs(bot.x-game.x)<512:
                bot.step(game, dt)
                nearby[key] = bot
        # Track the hunter independently of its spawn island as terrain scrolls out.
        if game.pack.dragon and not game.pack.dark_lich:
            key = (0, DarkLich)
            hunter = self.active.get(key)
            if hunter is None and game.safe.site == 'caldera':
                hunter = DarkLich(game.safe)
            if hunter and abs(hunter.x - game.x) < 510:
                hunter.stun = max(0, hunter.stun - dt)
                if hunter is not game.combat.trapped and not hunter.stun and not game.wipe:
                    hunter.step(game, dt)
                nearby[key] = hunter
        self.active = nearby
        events = ['burst' for bot in nearby.values()
                  if isinstance(bot, CorruptBot) and bot.recoil == bot.interval and dt]
        for wreck in self.wrecks[:]:
            if wreck.step(game.world, dt):
                events.append('quake')
            if wreck.age >= wreck.duration:
                self.wrecks.remove(wreck)
        return events

    def resolve(self, game, protected):
        hurt = False
        for key, enemy in list(self.active.items()):
            if enemy.hp == 0:
                self.defeated.add(key)
                if isinstance(enemy, CorruptBot):
                    self.wrecks.append(BotWreck(enemy))
                elif isinstance(enemy, Slime):
                    game.pack.slimes += 1
                elif isinstance(enemy,Bird):
                    game.pack.birds += 1
                elif type(enemy) is DarkLich:
                    game.pack.dark_lich = True
                    game.earn(35)
                    game.notify('DARK LICH DEFEATED')
                del self.active[key]
            elif (not protected and not game.flash and not enemy.stun
                  and enemy is not game.combat.trapped
                  and (enemy.touches(game) if hasattr(enemy, "touches") else
                       abs(enemy.x - game.x) < (20 if isinstance(enemy,Yeti) else 14)
                       and abs(enemy.y - (game.y - 12)) < (26 if isinstance(enemy,Yeti) else 17))):
                game.hurt()
                hurt = True
        for s in self.shards[:]:
            if s.touches(game):
                volley = None
                if isinstance(s, Shell):
                    if s.struck:
                        continue
                    s.struck = True
                    volley = s.volley
                else:
                    self.shards.remove(s)
                if protected or game.combat.guard>0 or game.hp<=0:
                    continue
                # Only this same volley can continue through its own hit protection.
                if game.flash and (not volley or game.hit_volley is not volley):
                    continue
                if volley is not None:
                    if not volley.connects():
                        continue
                elif game.safe.site:
                    continue
                game.hurt(volley)
                hurt = True
        return hurt
