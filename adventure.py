"""Quest and inventory state plus the flooded temple encounter."""
from math import sin, cos, pi


ARENA_WIDTH, ARENA_HEIGHT = 640, 360
GROUND = 287
GAUNTLETS = "LAVA GAUNTLETS"
HAMMER = "VARGOS' HAMMER"
FURY = "RIMEWING'S FURY"

STATIONS = {49: 'EXIT', 156: 'MIRA', 267: 'QUEST BOARD', 397: 'BRAM'}
SHOPS = {
    'MIRA': [('HEALING POTION', 4, 'PRESS H TO RESTORE TWO HEARTS'),
             ('TIDE SHIELD', 12, 'BLOCKS THE NEXT THREE HITS'),
             ('HEART UPGRADE', 22, 'ADD A HEART UP TO FIVE')],
    'BRAM': [('COPPER SABER', 14, '5 DAMAGE AND LONGER REACH'),
             ('SUN BLADE', 32, '8 DAMAGE AND THE LONGEST REACH'),
              ('BLASTER UPGRADE', 38, 'ADD ONE DAMAGE TO EACH SHOT')]
}
DIALOGUE = {
    'MIRA': ['COLD WIND OUT THERE. NEED A WARM BREW?',
             'THE QUEST BOARD COUNTS YOUR WHOLE JOURNEY.',
             'EVERY FLOATING STAR IS WORTH ONE GOLD.',
             'THE TEMPLE GATE OPENS AT 1000m.'],
    'BRAM': ['GOOD STEEL CAN CRACK EVEN VARGOS ARMOR.',
             'WATCH THE HAMMER. PARRY AS IT FALLS.',
             'JUMP THE SWEEP. DASH THROUGH THE WAVES.',
             'LAND THREE HITS THEN TAP J TO TRAP A FOE.'],
    'QUEST BOARD': ['CLAIM A REWARD FOR EACH COMPLETED JOB.']
}


class Pack:
    def __init__(self):
        self.gold = self.potions = self.shield = self.sword = 0
        self.slimes = self.birds = 0
        self.base_hp = 3
        self.hammer = self.helmet = self.gauntlets = False
        self.reserve = 2
        self.blaster = 0
        self.claimed = set()
        self.victory = self.dragon = self.golem = False
        self.dark_lich = False

    @property
    def max_hp(self):
        return self.base_hp + (2 if self.helmet else 0)

    @property
    def weapon(self):
        return 3 if self.hammer else self.sword

    @property
    def damage(self):
        return (3, 5, 8, 12)[self.weapon] + (4 if self.gauntlets else 0)

    def toggle(self, game, item):
        before = self.hammer, self.gauntlets, self.helmet
        if item == HAMMER and self.victory:
            self.hammer = not self.hammer
        elif item == GAUNTLETS and self.golem:
            self.gauntlets = not self.gauntlets
        elif item == FURY and self.dragon:
            # Keep unused bonus hearts with the helmet. Swapping cannot heal.
            if self.helmet:
                self.reserve = max(0, game.hp - self.base_hp)
                game.hp -= self.reserve
            else:
                game.hp += self.reserve
            self.helmet = not self.helmet
        if before != (self.hammer, self.gauntlets, self.helmet):
            game.audio_events.append('equip')

    def quests(self, game):
        return [('GATHER STARS', len(game.collected), 20, 12),
                ('DEFEAT SLIMES', self.slimes, 6, 10),
                ('HUNT BIRDS', self.birds, 4, 10),
                ('VISIT THE INN', int(game.room == 'tavern'), 1, 14),
                ('DEFEAT VARGOS', int(self.victory), 1, 40)]

    def trade(self, game, menu, row):
        if menu == 'QUEST BOARD':
            name, count, goal, reward = self.quests(game)[row]
            if name in self.claimed:
                return 'ALREADY CLAIMED'
            if count < goal:
                return 'STILL IN PROGRESS'
            self.claimed.add(name)
            game.earn(reward)
            return f'+{reward} GOLD'
        name, price, _ = SHOPS[menu][row]
        if name == 'HEART UPGRADE' and self.base_hp >= 5:
            return 'HEALTH ALREADY AT MAX'
        if name == 'BLASTER UPGRADE' and self.blaster:
            return 'BLASTER ALREADY UPGRADED'
        if menu == 'BRAM' and self.sword >= row + 1:
            return 'ALREADY EQUIPPED OR BETTER'
        if name == 'TIDE SHIELD' and self.shield:
            return 'YOUR SHIELD IS STILL ACTIVE'
        if self.gold < price:
            return 'NOT ENOUGH GOLD'
        self.gold -= price
        if name == 'HEART UPGRADE':
            self.base_hp += 1
            game.hp += 1
        elif name == 'BLASTER UPGRADE':
            self.blaster = 1
        elif menu == 'BRAM':
            self.sword = row + 1
        elif row == 0:
            self.potions += 1
        else:
            self.shield = 3
        return name + ' PURCHASED'


def smooth(u):
    u = min(1., max(0., u))
    return u*u*(3-2*u)


class IronKnight:
    """Vargos. The same hammer pose drives rendering and collision."""
    name, loot, reward = 'VARGOS', HAMMER, 60
    max_hp = 1200

    def __init__(self):
        self.hp = self.max_hp
        self.x, self.y = 389., float(GROUND)
        self.facing = -1
        self.hit = -10
        self.waves = []
        self.round = 0
        self.dead_time = self.stride = 0.
        self.attack = 'smash'
        self.angle = -.62
        self.lean = self.duck = self.impact = 0.
        self.enraged = False
        self.begin('stalk', 1.28)

    def begin(self, phase, duration):
        self.phase, self.duration, self.timer = phase, duration, duration
        self.from_angle, self.from_lean, self.from_duck = self.angle, self.lean, self.duck

    @property
    def pivot(self):
        return self.x + (9+self.lean)*self.facing, self.y - 56 + self.duck

    @property
    def hammer(self):
        x,y = self.pivot
        return x + self.facing * 78*cos(self.angle), y + 78*sin(self.angle)

    def contains(self, x, y):
        return abs(x-self.x-self.lean*.6) <= 23 and self.y-99+self.duck <= y <= self.y

    def closest(self, x, y):
        cx = self.x+self.lean*.6
        return min(cx+21,max(cx-21,x)), min(self.y-5,max(self.y-94+self.duck,y))

    def pose(self, angle, lean, duck, f):
        self.angle = self.from_angle + (angle-self.from_angle)*f
        self.lean = self.from_lean + (lean-self.from_lean)*f
        self.duck = self.from_duck + (duck-self.from_duck)*f

    def stagger(self):
        self.waves.clear()
        self.impact = 0
        self.begin('stunned',1.18)

    def enter_rage(self, game):
        # Break out once at half health and give a clear warning before the slam.
        self.enraged = True
        game.combat.stop_super()
        self.waves.clear()
        self.impact = 0
        self.attack = 'smash'
        self.facing = 1 if game.x > self.x else -1
        self.begin('rage', .48)

    def step(self, game, dt):
        if self.hp <= 0:
            self.dead_time += dt
            return
        self.impact = max(0,self.impact-dt)
        self.timer -= dt
        u = min(1.,1-self.timer/self.duration)
        fast = self.hp <= self.max_hp//2
        diff = game.x - self.x
        sweep = self.attack == 'sweep'
        if self.phase == 'rage':
            self.pose(-1.6, -8, 8, smooth(u))
            self.y = GROUND - 30*sin(pi*u)
            self.x -= self.facing*dt*290
            if self.timer <= 0:
                self.y = GROUND
                self.facing = 1 if diff>0 else -1
                self.begin('windup', .48)
        elif self.phase == 'stalk':
            if abs(diff)>12:
                self.facing = 1 if diff>0 else -1
            if abs(diff)>105:
                speed = 186 if fast else 112
                self.stride += speed*dt*.095
                self.x += self.facing * speed*dt
            self.pose(-.62+.05*sin(game.time*4), 0, 2*sin(self.stride)**2, smooth(4*u))
            if self.timer<=0:
                self.attack = 'sweep' if self.round%2 and not fast else 'smash'
                self.round += 1
                self.begin('windup',.46 if fast else .80)
        elif self.phase == 'windup':
            self.pose(-1.24 if sweep else -2.05, -9, 9 if sweep else -4, smooth(1.3*u))
            if fast and not sweep:
                self.y = GROUND-34*sin(pi*u)
                self.x += self.facing*dt*110
            if self.timer<=0:
                self.y = GROUND
                self.begin('strike', (.29 if sweep else .20) if fast else (.36 if sweep else .25))
        elif self.phase == 'strike':
            self.pose(.35, 10, 9, smooth(u * 1.65) if sweep else u*u)
            speed = (565 if sweep else 125) if fast else (412 if sweep else 90)
            self.x += self.facing * dt * speed
            if self.timer<=0:
                self.impact = .28
                if not sweep:
                    speed = 305 if fast else 227
                    self.waves = [(self.hammer[0],v) for v in (-speed,speed)]
                if fast and not sweep:
                    self.begin('followup', .21)
                else:
                    self.begin('rest',.44 if fast else .94)
        elif self.phase == 'followup':
            if self.timer <= 0:
                self.attack = 'sweep'
                self.facing = 1 if diff>0 else -1
                self.begin('windup', .39)
        elif self.phase == 'stunned':
            self.y = min(GROUND,self.y + dt*180)
            self.pose(.18, -6, 18, smooth(5*u))
            if self.timer<=0:
                self.begin('stalk',.40 if fast else .92)
        else:
            self.pose(-.62,0,0,smooth((u-.38)/.62))
            if self.timer<=0:
                self.begin('stalk',.44 if fast else .94)
        # Leave space for the hammer between the brute and the arena wall.
        self.x = max(125,min(ARENA_WIDTH-125,self.x))
        self.waves = [(x+v*dt,v) for x,v in self.waves if 8<x<ARENA_WIDTH-8]

    def touches(self, game):
        if self.hp <= 0:
            return False
        if any(abs(x-game.x)<12 and game.y>GROUND-23 for x,_ in self.waves):
            return True
        if self.phase != 'strike' and self.impact < .18:
            return False
        hx,hy = self.hammer
        # The head and the armored fist are dangerous during the swing.
        return (abs(hx-game.x)<27 and abs(hy-game.y+12)<35 or
                abs(game.x-self.x)<90 and game.y>GROUND-35 and
                -21<(game.x-self.x)*self.facing and self.angle>0)
