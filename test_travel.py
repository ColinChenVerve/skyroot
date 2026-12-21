import unittest

from adventure import ARENA_WIDTH, GROUND
from frost import Lich, SUMMIT
from world import Game, World, CHECKPOINT


class TravelTests(unittest.TestCase):
    def test_checkpoints_stop_at_castle(self):
        for seed in range(3):
            world = World(seed)
            for k in (*range(1, 17), 10, 5, 2):
                for side in (-1, 1):
                    mark = k * CHECKPOINT * side
                    world.update(mark)
                    site = next(i for i in world.islands if i.center == mark)
                    self.assertEqual(site.site, {5:'portal', 10:'summit', 16:'castle'}.get(k, 'checkpoint'))
                    self.assertEqual(site.is_checkpoint, k<16)

    def test_200m_camps_replace_old_marks_and_keep_shortcuts(self):
        self.assertEqual(CHECKPOINT, 200 * 16)
        for side in (-1, 1):
            g = Game(21)
            shortcuts = g.destinations()
            for mark in (200, 400, 600, 800, 1000, 1200, 1400, 1600, 1800, 2000, 2200):
                g.hp = 1
                g.teleport(mark, side)
                self.assertEqual(g.checkpoint, side * mark * 16)
                self.assertEqual(g.hp, g.pack.max_hp)
                self.assertEqual(g.destinations()[:len(shortcuts)], shortcuts)
            g.hp = 1
            g.teleport(750, side)
            self.assertEqual(g.nearby(), 'TAVERN')
            self.assertEqual(g.hp, 1)
            self.assertEqual(g.checkpoint, side * 2200 * 16)
            for mark in (750, 1500, 2250):
                g.world.update(side * mark * 16)
                self.assertFalse(any(i.is_checkpoint and abs(i.center)==mark*16
                                     for i in g.world.islands))

    def test_respawn_preserves_progress(self):
        g = Game(1)
        g.teleport(2200, -1)
        self.assertIn((2200, 'CHECKPOINT'), g.destinations())
        g.earn(7)
        g.teleport(1975, -1)
        g.hp = 0
        self.assertIn('return', g.step(0,False))
        self.assertEqual(g.x, -2200*16)
        self.assertEqual(g.hp, g.pack.max_hp)
        self.assertEqual(g.pack.gold, 7)
        self.assertTrue(g.snow)
        self.assertFalse(g.enemies.shards)

    def test_menu_and_both_gates(self):
        g = Game(2)
        for index,hp in ((2,1200), (6,1800)):
            g.open_travel()
            g.travel_side = -1
            g.select(index)
            g.interact()
            self.assertLess(g.x,0)
            g.interact()
            self.assertEqual(g.boss.hp, hp)
            self.assertEqual(g.floor.right, ARENA_WIDTH)
            self.assertEqual(g.y, GROUND)
            g.x = ARENA_WIDTH - 26
            g.step(1,False)
            self.assertEqual(g.x, 614)
            g.open_travel()
            self.assertEqual(g.travel_side, -1)
            g.interact()
            self.assertFalse(g.room)
            self.assertIsNone(g.boss)
            self.assertEqual(g.x, 0)
            self.assertFalse(g.snow)
            self.assertFalse(g.pack.victory or g.pack.dragon)

    def test_dragon_death_keeps_background_transparent(self):
        import winter
        from frost import IceDragon
        boss = IceDragon()
        boss.hp = 0
        backdrop = winter.lair()
        for age in (0, .4, .84, 1.8):
            boss.dead_time = age
            screen = backdrop.copy()
            winter.dragon(screen, boss, age)
            # Corners of the sprite box are transparent during the entire fade.
            for x in (330, 625):
                for y in (100, 294):
                    self.assertEqual(screen.get_at((x,y)), backdrop.get_at((x,y)))
        self.assertEqual(screen.get_buffer().raw, backdrop.get_buffer().raw)

    def test_climb_and_lich_rush(self):
        for side in (-1,1):
            g = Game(5)
            g.teleport(2000,side)
            self.assertEqual(g.x,side*SUMMIT)
            guards = [e for e in g.enemies.active.values() if isinstance(e,Lich)]
            self.assertEqual(len(guards),6)
            self.assertEqual(sorted(set(e.home.top-g.floor.top for e in guards)), [32,64,96])
            g.teleport(1975,side)
            lich = g.enemies.active[g.floor.number,Lich]
            phases = set()
            for _ in range(120):
                g.step(0,False)
                phases.add(lich.phase)
            self.assertTrue({'warn','rush','rest'} <= phases)
            self.assertTrue(lich.home.left < lich.x < lich.home.right)


if __name__ == '__main__':
    unittest.main()
