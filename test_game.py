"""Simulation checks, no window or sound required."""
import unittest
from world import Game, World, DT


class GameTests(unittest.TestCase):
    def test_return_trip_preserves_terrain(self):
        world = World(13)
        start = list(world.islands)
        for x in range(0, 100000, 330):
            world.update(x)
            self.assertLess(len(world.islands), 13)
        for x in reversed(range(0, 100000, 330)):
            world.update(x)
        self.assertEqual(list(world.islands), start)

    def test_running_jumps(self):
        for direction in [-1, 1]:
            game = Game(789)
            # Exercise terrain reachability independently of contact damage.
            game.flash = 2000
            for _ in range(130000):
                if game.floor:
                    edge = game.floor.right if direction > 0 else game.floor.left
                    if direction * (edge - game.x) <= 16:
                        game.jump()
                self.assertNotIn('return', game.step(direction, True))
            self.assertGreater(direction * game.safe.number, 500)
            self.assertGreater(len(game.collected), 400)

    def test_respawn(self):
        game = Game(98)
        for _ in range(240):
            if 'return' in game.step(1, False):
                break
        self.assertEqual((game.x, game.y, game.vx, game.vy), (0, 0, 0, 0))
        self.assertEqual(game.floor.number, 0)

    def test_variable_jump(self):
        for hold in [False, True]:
            game = Game(7)
            game.jump()
            self.assertIn('jump', game.step(0, hold))
            highest = 0
            for _ in range(int(1 / DT)):
                self.assertNotIn('jump', game.step(0, hold))
                highest = min(highest, game.y)
            self.assertEqual(game.y, 0)
            self.assertEqual(highest < -40, hold)

    def test_coyote_time(self):
        game = Game(99)
        while game.floor:
            game.step(-1, False)
        for _ in range(4):
            game.step(-1, False)
        game.jump()
        self.assertIn('jump', game.step(-1, True))


if __name__ == '__main__':
    unittest.main()
