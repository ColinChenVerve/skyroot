import unittest

from cinder import FireSkeleton, FireSprite, Fireball, VOLCANO
from frost import Lich, WIPE
from world import Game, DT


class BossChanges(unittest.TestCase):
    def arena(self, metres):
        g = Game(21)
        g.teleport(metres, 1)
        g.interact()
        return g

    def test_rage_breaks_trap_chains_smash_and_sweep(self):
        g = self.arena(1000)
        b = g.boss
        g.combat.trapped = b
        b.stagger()
        b.hp = b.max_hp//2
        g.step(0,False)
        self.assertIsNone(g.combat.trapped)
        self.assertEqual(b.phase, 'rage')
        attacks = []
        last = b.phase
        for _ in range(240):
            g.step(0, False)
            if b.phase == 'strike' and last != 'strike':
                attacks.append(b.attack)
            last = b.phase
        self.assertEqual(attacks, ['smash','sweep'])
        self.assertTrue(b.enraged)

    def test_rage_armor_keeps_damage_and_allows_parry(self):
        g = self.arena(1000)
        b = g.boss
        b.hp = 600
        for _ in range(140):
            g.step(0,False)
            if b.phase=='windup':
                break
        g.x=b.x+27*b.facing
        g.facing=-b.facing
        g.combat.combo=3
        g.combat.chain_time=1
        g.combat.slash()
        self.assertIn('hit',g.step(0,False))
        self.assertEqual(b.hp,596)
        self.assertIsNone(g.combat.trapped)
        self.assertEqual(b.phase,'windup')
        for _ in range(150):
            if b.phase=='strike' and b.timer<.12:
                g.x=b.x+b.facing*54
                g.combat.parry()
                break
            g.step(0,False)
        for _ in range(25):
            if 'counter' in g.step(0,False):
                break
        self.assertEqual(b.phase,'stunned')

    def test_summon_limit_and_cleanup(self):
        g = self.arena(2000)
        b = g.boss
        b.hp = b.max_hp//2
        g.x = 320
        g.flash = 100
        for _ in range(460):
            g.step(0,False)
        self.assertEqual(len(b.runes),2)
        self.assertFalse(g.enemies.active)
        for _ in range(2000):
            g.step(0,False)
            self.assertLessEqual(len(g.enemies.active),2)
        self.assertEqual(len(g.enemies.active),2)
        self.assertTrue(all(isinstance(e,Lich) for e in g.enemies.active.values()))
        b.hp=0
        g.step(0,False)
        self.assertFalse(g.enemies.active)
        self.assertTrue(g.pack.dragon)

    def test_guard_parry_and_damage_are_separate_from_boss(self):
        g = self.arena(2000)
        for _ in range(550):
            g.step(0,False)
        guard, = g.enemies.active.values()
        g.x=guard.x-24
        g.combat.slash()
        g.step(0,False)
        self.assertEqual(guard.hp, guard.max_hp-3)
        before=g.boss.hp
        g.x=guard.x-5
        guard.stun=0
        g.combat.parry()
        self.assertIn('counter', g.step(0,False))
        self.assertEqual(g.boss.hp,before)
        self.assertFalse(g.enemies.active)


class VolcanoTests(unittest.TestCase):
    def test_both_routes_and_camps(self):
        for d in (-1,1):
            g=Game(8)
            g.teleport(2400,d)
            g.flash=100
            self.assertTrue(g.snow)
            seen=set()
            for _ in range(4500):
                if g.floor and (g.floor.right-g.x if d>0 else g.x-g.floor.left)<=16:
                    g.jump()
                g.step(d,True)
                if g.wipe:
                    seen.add(g.biome)
                if g.checkpoint==2600*16*d:
                    break
            self.assertEqual(seen,{'snow','volcano'})
            self.assertEqual(g.checkpoint,2600*16*d)
            self.assertEqual(g.biome,'volcano')
            self.assertTrue(all(isinstance(e,(FireSprite,FireSkeleton)) for e in g.enemies.active.values()))
            g.teleport(2500,d)
            self.assertEqual(g.floor.site,'caldera')
            self.assertEqual(g.x, d*VOLCANO)
            for _ in range(20):
                g.step(-d,False)
            for _ in range(round(WIPE/DT)+2):
                g.step(0,False)
            self.assertTrue(g.snow)
            self.assertFalse(g.wipe)
            self.assertEqual(g.checkpoint,2600*16*d)

    def test_fire_attacks(self):
        g=Game(21)
        g.teleport(2500,1)
        g.world.update(VOLCANO+750)
        g.safe=g.floor=next(i for i in g.world.islands if i.center>VOLCANO+500 and not i.site)
        g.x,g.y=g.floor.center+37,g.floor.top
        skeleton=FireSkeleton(g.floor)
        sprite=FireSprite(g.floor)
        for _ in range(66):
            skeleton.step(g,DT)
            sprite.step(g,DT)
        self.assertTrue(skeleton.touches(g))
        self.assertFalse(g.enemies.shards)
        for _ in range(95):
            skeleton.step(g,DT)
            sprite.step(g,DT)
        self.assertFalse(skeleton.touches(g))
        self.assertEqual(len(g.enemies.shards),2)
        self.assertTrue(all(isinstance(s,Fireball) for s in g.enemies.shards))


if __name__ == '__main__':
    unittest.main()
