import unittest

from frost import PASS, SUMMIT, WIPE, IceDragon, Spitter, Yeti
from world import DT, Game, World


class FrostTests(unittest.TestCase):
    def test_sites_on_both_routes(self):
        for seed in range(12):
            world = World(seed)
            for d in (-1, 1):
                for distance, name in ((PASS, 'pass'), (SUMMIT, 'summit')):
                    world.update(distance * d)
                    site = next(i for i in world.islands if i.site == name)
                    self.assertEqual(site.center, d * distance)
                    self.assertGreaterEqual(site.right - site.left, 192 if name == 'summit' else 320)

    def test_crossing_stops_and_backtracking(self):
        for d in (-1, 1):
            g = Game(3)
            g.world.update(d * PASS)
            g.safe = g.floor = next(i for i in g.world.islands if i.site == 'pass')
            g.y = g.camera_y = g.floor.top
            g.x = g.camera_x = d * PASS
            self.assertFalse(g.nearby())
            for direction, snowy in ((d, True), (-d, False)):
                for _ in range(60):
                    g.step(direction, False)
                    if g.wipe:
                        break
                self.assertEqual(g.wipe_direction, direction)
                self.assertEqual(g.wipe, WIPE)
                self.assertNotEqual(g.snow, snowy)
                for _ in range(int(WIPE / DT) + 10):
                    g.step(0, False)
                self.assertEqual(g.wipe, 0)
                self.assertEqual(g.snow, snowy)
                self.assertEqual(g.floor.site, 'pass')
                self.assertFalse(any(e.home == g.floor for e in g.enemies.active.values()))

    def test_spitter_locks_aim_and_yeti_lands(self):
        g = Game(21)
        g.world.update(PASS + 700)
        g.floor = g.safe = g.world.islands[1]
        g.y = g.floor.top
        g.x = g.floor.center - 25
        g.enemies.update(g, 0)
        self.assertEqual({type(e) for e in g.enemies.active.values()}, {Spitter, Yeti})
        spitter = Spitter(g.floor)
        while spitter.timer > .28:
            spitter.step(g, DT)
        g.x = g.floor.right
        for _ in range(40):
            spitter.step(g, DT)
        shot, = g.enemies.shards
        self.assertLess(shot.vx, 0)
        g.x, g.y = shot.x, shot.y + 12
        g.enemies.active.clear()
        self.assertTrue(g.enemies.resolve(g, False))
        self.assertFalse(g.enemies.shards)
        yeti = Yeti(g.floor)
        phases = set()
        for _ in range(200):
            yeti.step(g, DT)
            phases.add(yeti.phase)
        self.assertEqual(phases, {'walk', 'warn', 'leap'})
        self.assertAlmostEqual(yeti.y, g.floor.top - 19)
        self.assertEqual([s.vx for s in g.enemies.shards], [-129, 129])

    def test_sky_lasers_lock_and_fire_in_waves(self):
        import pygame as pg
        import winter
        for hp, count in ((1800,2),(900,3)):
            g = Game(21)
            g.teleport(2000,1)
            g.interact()
            b = g.boss
            b.hp = hp
            g.x = 320
            b.begin('swoop', DT)
            self.assertIn('laser_charge', g.step(0,False))
            for wave in range(count):
                self.assertIn(round(g.x), b.beams)
                self.assertFalse(b.touches(g))
                lanes = b.beams
                screen = pg.Surface((640,360))
                winter.dragon(screen,b,g.time)
                g.x += 32
                while b.phase == 'laser_charge':
                    events = g.step(0,False)
                self.assertIn('laser',events)
                self.assertEqual(lanes,b.beams)
                winter.dragon(screen,b,g.time)
                self.assertFalse(b.touches(g))
                g.x -= 32
                self.assertTrue(b.touches(g))
                if wave == 0:
                    g.combat.parry()
                    self.assertIn('counter', g.step(0,False))
                    self.assertEqual(b.phase, 'laser')
                    self.assertEqual(b.hp, hp-8)
                else:
                    g.flash = 0
                    self.assertIn('hurt', g.step(0,False))
                while b.phase == 'laser':
                    g.step(0,False)
            self.assertFalse(b.beams)
            self.assertEqual(b.phase,'perch')

    def test_super_cannot_pin_rimewing(self):
        g = Game(21)
        g.teleport(2000,1)
        g.interact()
        b = g.boss
        g.x = b.x - 52
        g.combat.combo, g.combat.chain_time = 3, 1
        g.combat.slash()
        self.assertIn('hit',g.step(0,False))
        self.assertIsNone(g.combat.trapped)
        self.assertEqual(b.phase,'perch')
        self.assertEqual(b.hp,b.max_hp-4)

    def test_reach_retry_and_defeat_dragon(self):
        for d in (-1, 1):
            g = Game(21)
            for i in range(65000):
                if g.floor and (g.floor.right-g.x if d > 0 else g.x-g.floor.left) <= 16:
                    g.jump()
                if i % 48 == 0:
                    g.combat.slash()
                if any(abs(e.x-g.x)<16 and abs(e.y-g.y+12)<20 for e in g.enemies.active.values()):
                    g.combat.parry()
                if g.nearby() == 'TAVERN' and not g.pack.blaster:
                    g.pack.trade(g, 'BRAM', 2)
                    for _ in range(g.pack.gold // 4):
                        g.pack.trade(g, 'MIRA', 0)
                if g.hp == 1 and g.pack.potions:
                    g.heal()
                g.step(d, True, i % 180 < 62)
                if g.nearby() == 'SUMMIT':
                    break
            self.assertEqual(g.nearby(), 'SUMMIT')
            self.assertTrue(g.snow)
            gold = g.pack.gold
            g.interact()
            self.assertIsInstance(g.boss, IceDragon)
            self.assertEqual(g.best, 2000)
            phases = set()
            for _ in range(2400):
                if not g.room:
                    break
                phases.add(g.boss.phase)
                g.step(0, False)
            self.assertTrue({'breath', 'hail', 'swoop'} <= phases)
            self.assertEqual(g.nearby(), 'SUMMIT')
            self.assertEqual(g.hp, g.pack.max_hp)
            self.assertFalse(g.pack.dragon)
            # Spend the ridge gold on a Sun Blade before retrying.
            g.teleport(750,d)
            g.interact()
            g.pack.trade(g,'BRAM',1)
            g.teleport(2000,d)
            gold = g.pack.gold
            g.interact()
            for i in range(120*120):
                if not g.room:
                    break
                if i % 16 == 0:
                    g.combat.slash()
                if (g.boss.phase == 'swoop' and abs(g.x-g.boss.x)<78 or
                        any(e.phase == 'rush' and abs(e.x-g.x)<54 for e in g.enemies.active.values())):
                    g.combat.parry()
                if g.boss.phase == 'hail' and g.floor:
                    g.jump()
                direction = 1 if g.boss.x > g.x else -1
                if g.boss.beams:
                    lane = min(g.boss.beams,key=lambda x: abs(x-g.x))
                    direction = (1 if lane < 320 else -1) if abs(lane-g.x) < 22 else 0
                g.step(direction, True, True)
            self.assertEqual(g.nearby(), 'SUMMIT')
            self.assertTrue(g.pack.dragon)
            self.assertFalse(g.pack.victory)
            g.interact()
            self.assertFalse(g.room)
            self.assertEqual(g.pack.gold, gold + 100)


if __name__ == '__main__':
    unittest.main()
