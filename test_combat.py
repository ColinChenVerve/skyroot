import unittest
from world import Game, DASH_STEPS


class ActionTests(unittest.TestCase):
    def setUp(self):
        self.game = Game(11)
        self.target = self.game.combat.targets[0]

    def advance(self, ticks, direction=0, shooting=False, aim=0):
        events = []
        for _ in range(ticks):
            events.extend(self.game.step(direction, True, shooting, aim))
        return events

    def double_tap(self, direction):
        self.game.tap(direction)
        self.advance(8)
        self.game.tap(direction)

    def test_dash_both_directions(self):
        for direction in [-1, 1]:
            self.game = Game(3)
            self.double_tap(direction)
            self.assertIn('dash', self.advance(DASH_STEPS))
            self.assertEqual(self.game.x, 68 * direction)
            self.double_tap(direction)
            self.assertFalse(self.game.dashing)
            self.advance(60)
            self.double_tap(-direction)
            self.assertTrue(self.game.dashing)

    def test_slow_taps_and_reversals(self):
        self.game.tap(1)
        self.advance(36)
        self.game.tap(1)
        self.assertFalse(self.game.dashing)
        self.game.tap(-1)
        self.assertFalse(self.game.dashing)
        self.assertNotIn('dash', self.advance(70, -1))

    def test_air_dash(self):
        self.game.jump()
        self.advance(35)
        self.double_tap(1)
        y = self.game.y
        self.advance(DASH_STEPS)
        self.assertEqual(y, self.game.y)
        self.advance(29)
        self.double_tap(-1)
        self.assertFalse(self.game.dashing)
        self.advance(45)
        self.assertIsNotNone(self.game.floor)
        self.double_tap(-1)
        self.assertTrue(self.game.dashing)

    def test_three_shots_and_respawn(self):
        events = self.advance(45, shooting=True)
        self.assertEqual(events.count('hit'), 2)
        self.assertEqual(events.count('break'), 1)
        self.assertEqual(self.target.hp, 0)
        self.advance(370)
        self.assertEqual(self.target.hp, self.target.max_hp)
        self.assertFalse(self.game.combat.bolts)

    def test_slash_direction_and_range(self):
        self.game.combat.slash()
        self.advance(34)
        self.assertEqual(self.target.hp, self.target.max_hp)
        self.game.x = 40
        self.game.facing = -1
        self.game.combat.slash()
        self.advance(34)
        self.assertEqual(self.target.hp, self.target.max_hp)
        self.game.facing = 1
        self.game.combat.slash()
        self.assertIn('hit', self.advance(2))
        self.assertEqual(self.target.hp, self.target.max_hp-3)

    def test_downward_bounce(self):
        self.game.x = self.target.x
        self.game.jump()
        self.advance(54)
        self.game.combat.slash()
        self.assertIn('break', self.advance(10, aim=1))
        self.assertLess(self.game.vy, -140)

    def test_dash_to_point_blank(self):
        self.double_tap(1)
        self.advance(DASH_STEPS)
        self.game.combat.fire()
        events = self.advance(1)
        self.assertIn('volley', events)
        self.assertIn('break', events)


if __name__ == '__main__':
    unittest.main()
