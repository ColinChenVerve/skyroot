import unittest
from cinder import FORGE, LavaGolem
from world import Game


class LavaGolemTests(unittest.TestCase):
    def test_island_between_checkpoints_both_directions(self):
        for d in (-1, 1):
            g = Game(21)
            g.teleport(2800, d)
            g.flash = 100
            seen = False
            for _ in range(4200):
                if g.floor and (g.floor.right-g.x if d > 0 else g.x-g.floor.left) <= 16:
                    g.jump()
                g.step(d,True)
                if g.floor and g.floor.site == 'forge':
                    seen = True
                    self.assertEqual(g.floor.center, d*2900*16)
                    self.assertIsInstance(g.boss, LavaGolem)
                    self.assertFalse(g.room)
                    self.assertEqual(g.checkpoint, 2800*16*d)
                if g.checkpoint == 3000*16*d:
                    break
            self.assertTrue(seen)
            self.assertEqual(g.checkpoint,3000*16*d)
            self.assertIsNone(g.boss)
            self.assertFalse(g.pack.golem)

    def test_teleport_parry_and_half_health(self):
        g = Game(0)
        g.open_travel()
        g.select(8)
        g.interact()
        self.assertEqual(g.x,FORGE)
        b = g.boss
        for _ in range(400):
            if b.phase == 'swing':
                g.combat.parry()
            events = g.step(0,False)
            if 'counter' in events:
                break
        self.assertIn('counter', events)
        self.assertEqual(b.phase, 'impact')
        self.assertEqual(len(b.waves), 2)
        self.assertEqual(b.hp,b.max_hp-8)
        self.assertEqual(g.hp,3)
        g.combat.combo = 3
        g.combat.chain_time = 1
        g.combat.slash()
        g.step(0,False)
        self.assertEqual(b.hp,b.max_hp-12)
        self.assertIsNone(g.combat.trapped)
        self.assertEqual(b.phase,'impact')
        b.hp = b.max_hp//2
        g.step(0,False)
        self.assertTrue(b.hot)
        self.assertIsNone(g.combat.trapped)
        self.assertEqual(b.phase,'mark')
        self.assertEqual(len(b.vents),5)
        for _ in range(120):
            g.step(0,False)
        self.assertEqual(g.hp,2)
        self.assertEqual(b.phase,'erupt')

    def test_defeat_and_retry(self):
        g = Game(4)
        g.teleport(2800,-1)
        g.teleport(2900,-1)
        for _ in range(2200):
            if 'return' in g.step(0,False):
                break
        self.assertEqual(g.x,-2800*16)
        self.assertFalse(g.pack.golem)
        self.assertIsNone(g.boss)
        g.teleport(2900,-1)
        self.assertEqual(g.boss.hp,1000)

    def test_fight_and_shatter_render_in_world(self):
        import pygame as pg
        from art import draw_world
        from places import draw_adventure_ui
        g = Game(21)
        g.teleport(2900,-1)
        screen = pg.Surface((512,288))
        for tick in range(1100):
            if tick == 780:
                g.boss.hp = 0
            g.step(0,False)
            if tick % 10 == 0:
                draw_world(screen,g)
                draw_adventure_ui(screen,g)
        self.assertTrue(g.pack.golem)
        self.assertIsNone(g.boss)

    def test_victory_only_pays_once(self):
        g = Game(21)
        g.teleport(2900,1)
        g.pack.victory = True
        g.pack.toggle(g, "VARGOS' HAMMER")
        for i in range(4000):
            if i%15==0:
                g.combat.slash()
            b = g.boss
            if b.phase == 'swing' or (b.phase == 'mark' and b.timer < .18):
                g.combat.parry()
            g.step(0,False)
            if g.pack.golem:
                break
        self.assertTrue(g.pack.golem)
        self.assertEqual(g.pack.gold,50)
        self.assertFalse(g.pack.dragon)
        self.assertTrue(g.pack.victory)
        for _ in range(300):
            g.step(0,False)
        self.assertIsNone(g.boss)
        g.teleport(2900,-1)
        self.assertIsNone(g.boss)
        self.assertEqual(g.pack.gold,50)


if __name__ == '__main__':
    unittest.main()
