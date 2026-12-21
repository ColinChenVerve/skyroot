"""Dark Castle traversal and combat on both routes."""
import unittest
from combat import Bolt
from world import Game, DT, World
from keep import CASTLE, BRIDGE, bridge_number, CastleLich, ShieldLich, MaceLich, CorruptBot, Shell, Volley


class CastleTests(unittest.TestCase):
    def test_enter_exit_and_respawn(self):
        for side in (-1, 1):
            g = Game(21)
            g.teleport(3000, side)
            self.assertEqual(g.destinations()[9], (3200, 'DARK CASTLE'))
            g.teleport(3200, side)
            self.assertEqual(g.biome, 'volcano')
            for direction, biome in [(side,'castle'), (-side,'volcano'), (side,'castle')]:
                for _ in range(250):
                    g.step(direction, False)
                    if g.wipe:
                        break
                self.assertEqual(g.wipe_boundary, CASTLE)
                self.assertEqual(g.wipe_direction, direction)
                for _ in range(140):
                    g.step(0,False)
                self.assertEqual(g.biome, biome)
            self.assertEqual(g.checkpoint, 3000*16*side)
            g.hp = 0
            self.assertIn('return', g.step(0,False))
            self.assertEqual(g.x, 3000*16*side)
            self.assertEqual(g.biome, 'volcano')
            for mark in range(CASTLE, 4400*16, 512):
                g.world.update(mark*side)
                self.assertFalse(any(i.is_checkpoint for i in g.world.islands))

    def test_guards_jump_between_islands(self):
        for side in (-1, 1):
            g = Game(21)
            g.world.update(side*(CASTLE+870))
            g.biome = 'castle'
            g.enemies.update(g, 0)
            islands = {i.number for i in g.world.islands if i.site != 'castle'}
            guards = [a for a in g.enemies.active.values()
                      if type(a) in (CastleLich, ShieldLich) and a.origin-side in islands]
            self.assertEqual({type(a) for a in guards}, {CastleLich, ShieldLich})
            for guard in guards:
                dest = next(i for i in g.world.islands if i.number == guard.origin-side)
                g.safe = dest
                g.x = dest.right-18 if side>0 else dest.left+18
                g.y = dest.top
                jumped = False
                for _ in range(240):
                    guard.step(g, DT)
                    jumped |= guard.phase=='leap' and guard.y<dest.top-32
                    if guard.home == dest:
                        break
                self.assertTrue(jumped)
                self.assertEqual(guard.home, dest)
                self.assertEqual(guard.y, dest.top-17)
                guard.hp = 0
            g.enemies.resolve(g, False)
            self.assertFalse(g.pack.dark_lich)
            self.assertEqual(g.pack.gold, 0)

    def test_shield_absorbs_only_first_attack(self):
        for shot in (True, False):
            g = Game(21)
            g.teleport(3238, 1)
            guard = next(a for a in g.enemies.active.values() if isinstance(a, ShieldLich))
            guard.x, guard.y = g.x+26, g.y-17
            guard.stun = 2
            for attack in range(2):
                if shot:
                    g.combat.fire()
                else:
                    g.combat.slash()
                events = []
                for _ in range(32):
                    events.extend(g.step(0, False))
                if attack == 0:
                    self.assertEqual(events.count('guard'), 1)
                    self.assertFalse(guard.shield)
                    self.assertEqual(guard.hp, guard.max_hp)
                    self.assertEqual(g.combat.combo, 0)
                else:
                    self.assertLess(guard.hp, guard.max_hp)
                    self.assertEqual(g.combat.combo, 0 if shot else 1)
            g.teleport(0, 1)
            g.teleport(3238, 1)
            self.assertFalse(g.enemies.active[guard.spawn_key].shield)

    def test_mace_windup_smash_and_recovery(self):
        g = Game(21)
        g.world.update(3350*16)
        g.biome = 'castle'
        g.enemies.update(g, 0)
        guard = next(a for a in g.enemies.active.values() if isinstance(a, MaceLich))
        self.assertGreater(guard.hp, ShieldLich.max_hp)
        self.assertGreater(ShieldLich.max_hp, CastleLich.max_hp)
        self.assertGreater(CastleLich.max_hp, 56)
        g.safe, g.x, g.y = guard.home, guard.x-40, guard.home.top
        for _ in range(60):
            guard.step(g, DT)
            self.assertFalse(guard.touches(g))
        self.assertEqual(guard.phase, 'raise')
        for _ in range(40):
            guard.step(g, DT)
        self.assertTrue(guard.touches(g))
        g.y -= 40
        self.assertFalse(guard.touches(g))
        g.y += 40
        for _ in range(20):
            guard.step(g, DT)
        self.assertEqual(guard.phase, 'rest')
        self.assertFalse(guard.touches(g))

    def test_corrupt_bot_blade_locks_direction_and_recovers(self):
        for side in (-1, 1):
            g = Game(21)
            g.teleport(3600, side)
            bot = next(a for a in g.enemies.active.values() if isinstance(a, CorruptBot))
            self.assertEqual(bot.hp, 600)
            g.x, g.y = bot.x-48*side, bot.home.top
            for _ in range(80):
                bot.step(g, DT)
                self.assertFalse(bot.touches(g))
            self.assertEqual(bot.phase, 'rev')
            self.assertFalse(g.enemies.shards)
            connected = False
            for _ in range(90):
                bot.step(g, DT)
                g.x = bot.x+48*side
                self.assertFalse(bot.touches(g))
                g.x = bot.x-48*side
                if bot.touches(g):
                    self.assertEqual(bot.phase, 'cut')
                    connected = True
                    g.y -= 65
                    self.assertFalse(bot.touches(g))
                    g.y += 65
            self.assertTrue(connected)
            self.assertEqual(bot.phase, 'recover')
            self.assertFalse(bot.touches(g))
            self.assertFalse(g.enemies.shards)

    def test_bot_shield_absorbs_only_its_remaining_charge(self):
        g = Game(21)
        g.teleport(3600, 1)
        bot = next(a for a in g.enemies.active.values() if isinstance(a, CorruptBot))
        def shoot():
            g.combat.bolts.append(Bolt(bot.x,bot.y,0,0))
            return g.step(0,False)
        shoot()
        self.assertEqual(bot.hp,593.5)
        self.assertEqual(bot.barrier,101.5)
        bot.barrier = 2
        self.assertIn('guard',shoot())
        self.assertEqual(bot.hp,585.5)
        self.assertEqual(bot.barrier,0)
        self.assertNotIn('guard',shoot())
        self.assertEqual(bot.hp,575.5)

    def test_bot_runs_and_leaps_over_broken_bridge(self):
        for side in (-1, 1):
            g = Game(21)
            g.teleport(3600, side)
            g.world.bridges[2*side].state = 'broken'
            g.flash = 20
            bot = next(a for a in g.enemies.active.values() if isinstance(a, CorruptBot))
            bank = bot.home
            self.assertGreaterEqual(bank.right-bank.left, 232)
            phases = []
            highest = bot.y
            for _ in range(500):
                g.step(0,False)
                highest = min(highest, bot.y)
                if not phases or phases[-1]!=bot.phase:
                    phases.append(bot.phase)
                if bot.phase == 'land':
                    break
            self.assertEqual(phases[-4:], ['run','spring','leap','land'])
            self.assertGreater(bot.stride, 5)
            self.assertLess(highest,bank.top-95)
            self.assertEqual(bot.home,g.safe)
            self.assertEqual(bot.y,g.safe.top-17)
            self.assertTrue(g.safe.left<bot.x<g.safe.right)
            self.assertIs(g.enemies.active[bank.number, CorruptBot],bot)

    def test_bot_pursues_beyond_spawn_bank(self):
        for side in (-1, 1):
            g = Game(21)
            g.teleport(3600, side)
            bot = next(a for a in g.enemies.active.values() if isinstance(a, CorruptBot))
            key = bot.home.number, CorruptBot
            bot.engaged = True
            bot.timer = 0
            for _ in range(5):
                dest = next(i for i in g.world.islands if i.number==bot.home.number-side)
                g.safe = g.floor = dest
                g.x, g.y, g.vx = dest.center, dest.top, -side*137
                g.world.update(g.x)
                for tick in range(600):
                    g.enemies.update(g, DT)
                    if bot.home == dest:
                        break
                self.assertEqual(bot.home,dest)
                self.assertIs(g.enemies.active[key],bot)

    def test_bot_burst_locks_and_pierces_once(self):
        g = Game(21)
        g.teleport(3600, 1)
        bot = next(a for a in g.enemies.active.values() if isinstance(a, CorruptBot))
        g.pack.helmet = True
        g.hp = g.pack.max_hp
        ticks = []
        for tick in range(200):
            if 'burst' in g.step(0,False):
                ticks.append(tick)
        self.assertEqual(len(ticks), 6)
        self.assertLess(ticks[-1]-ticks[0], 60)
        self.assertEqual(bot.phase, 'reload')
        self.assertEqual(bot.rounds, 0)
        rounds = [s for s in g.enemies.shards if isinstance(s, Shell)]
        self.assertTrue(rounds)
        self.assertEqual(len({(s.vx,s.vy) for s in rounds}), 1)
        self.assertAlmostEqual(rounds[0].vx**2+rounds[0].vy**2, 610**2)
        for _ in range(35):
            g.step(0,False)
        self.assertEqual(g.hp,1)
        shot = Shell(g.x,g.y-12,610,0)
        g.enemies.shards = [shot]
        g.flash = 0
        self.assertTrue(g.enemies.resolve(g,False))
        self.assertIn(shot,g.enemies.shards)
        g.flash = 0
        self.assertFalse(g.enemies.resolve(g,False))
        shot.step(DT)
        self.assertGreater(shot.x,g.x)

    def test_partial_burst_respects_dashes_and_other_hit_protection(self):
        g = Game(21)
        g.teleport(3600,1)
        g.flash = 0
        volley = Volley()
        for i in range(6):
            g.enemies.shards = [Shell(g.x,g.y-12,610,0,volley=volley)]
            g.enemies.resolve(g, i%2==0)
        self.assertEqual(volley.hits,3)
        self.assertEqual(g.hp,1)
        g.enemies.shards = [Shell(g.x,g.y-12,610,0)]
        self.assertFalse(g.enemies.resolve(g,False))
        self.assertEqual(g.hp,1)

    def test_burst_defeat_and_respawn(self):
        g = Game(21)
        g.teleport(3600,-1)
        for _ in range(250):
            if 'return' in g.step(0,False):
                break
        self.assertEqual(g.x,0)
        self.assertEqual(g.hp,g.pack.max_hp)
        self.assertFalse(g.enemies.shards)

    def test_bot_death_disarms_and_expires(self):
        for phase in ('burst','leap'):
            g = Game(21)
            g.teleport(3600,1)
            g.flash = 10
            bot = next(a for a in g.enemies.active.values() if isinstance(a,CorruptBot))
            for _ in range(400):
                g.step(0,False)
                if bot.phase==phase:
                    break
            self.assertEqual(bot.phase,phase)
            bot.hp = 0
            g.enemies.resolve(g,False)
            self.assertNotIn(bot,g.enemies.active.values())
            self.assertEqual(len(g.enemies.wrecks),1)
            events = []
            for _ in range(200):
                events.extend(g.step(0,False))
            self.assertNotIn('burst',events)
            self.assertEqual(events.count('quake'),1)
            self.assertFalse(g.enemies.wrecks)
            self.assertFalse(any(isinstance(a,CorruptBot) for a in g.enemies.active.values()))

    def test_wide_castle_islands_and_bridge_positions(self):
        for side in (-1,1):
            world = World(789)
            for x in range(CASTLE,4800*16,160):
                world.update(side*x)
                for i in world.islands:
                    if not i.site and abs(i.center)>CASTLE:
                        self.assertGreaterEqual(i.right-i.left,160)
                    if i.site=='bank':
                        deck = world.bridges[bridge_number(i.center)].deck
                        self.assertTrue(i.right==deck.left or i.left==deck.right)

    def test_repeated_bridges_and_bots(self):
        for side in (-1, 1):
            g = Game(21)
            for number in (1, 2, 3, 10, 2):
                distance = 3400+number*100
                g.teleport(distance, side)
                bridge = g.world.bridges[side*number]
                self.assertEqual(bridge.deck.center, distance*16*side)
                self.assertFalse(g.safe.is_checkpoint)
                bots = [a for a in g.enemies.active.values() if isinstance(a, CorruptBot)]
                self.assertEqual(len(bots), int(number>1))
                if bots:
                    self.assertGreater(side*bots[0].x, distance*16+72)
            bot = bots[0]
            for _ in range(60):
                g.step(0,False)
            self.assertEqual(bot.phase, 'aim')
            self.assertFalse(g.enemies.shards)
            for _ in range(100):
                g.step(0,False)
            shot = next(s for s in g.enemies.shards if isinstance(s, Shell))
            self.assertLess(side*shot.vx, 0)
            for _ in range(150):
                if 'hurt' in g.step(0,False):
                    break
            self.assertLess(g.hp, g.pack.max_hp)

    def test_bridge_connects_level_banks(self):
        for seed in range(8):
            world = World(seed)
            for side in (-1,1):
                world.update(side*BRIDGE)
                left,right = [i for i in world.islands if i.site=='bank']
                deck = world.bridges[side].deck
                self.assertEqual(deck.center, side*BRIDGE)
                self.assertEqual((left.right,right.left), (deck.left,deck.right))
                self.assertEqual((left.top,right.top), (deck.top,deck.top))

    def test_stable_crossing_and_collapse(self):
        for side in (-1,1):
            g = Game(21)
            g.teleport(3500, side)
            bridge = g.world.bridges[side]
            bridge.rng.seed(2)
            for _ in range(200):
                g.step(side,False)
            self.assertEqual(g.floor.site,'bank')
            self.assertGreater(side*g.x, BRIDGE+72)
            self.assertEqual(bridge.state, 'ready')
            bank = g.safe
            bridge.rng.seed(1)
            for _ in range(100):
                g.step(-side,False)
                if bridge.state=='cracking':
                    break
            self.assertEqual(bridge.state, 'cracking')
            self.assertIs(g.floor,bridge.deck)
            self.assertEqual(g.safe,bank)
            for _ in range(200):
                if 'return' in g.step(0,False):
                    break
            self.assertEqual(bridge.state, 'broken')
            self.assertEqual(g.floor,bank)
            self.assertEqual(g.world.bridges[-side].state,'ready')
            g.teleport(3500, side)
            self.assertEqual(bridge.state,'broken')
            for tick in range(200):
                if tick in (39, 93):
                    g.jump()
                self.assertNotIn('return',g.step(side,True))
            self.assertEqual(g.floor.site,'bank')
            self.assertGreater(side*g.x, BRIDGE+72)
            self.assertEqual(g.checkpoint,0)


if __name__ == '__main__':
    unittest.main()
