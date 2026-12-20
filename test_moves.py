import unittest
from math import hypot

from world import Game


class MoveTests(unittest.TestCase):
    def setUp(self):
        self.game = Game(21)
        self.combat = self.game.combat

    def advance(self, ticks):
        events = []
        for _ in range(ticks):
            events.extend(self.game.step(0, False))
        return events

    def test_three_hits_unlock_super(self):
        self.game.x = 40
        for _ in range(3):
            self.combat.slash()
        events = self.advance(75)
        self.assertEqual(events.count('slash'), 3)
        self.assertNotIn('super', events)
        self.assertEqual(self.combat.combo, 3)
        target = self.combat.targets[0]
        for n in range(1,5):
            self.combat.slash()
            self.assertIn('super',self.advance(13))
            self.assertIs(self.combat.trapped,target)
            self.assertEqual(self.combat.streak,n)
        hp = target.hp
        self.advance(50)
        self.assertIsNone(self.combat.trapped)
        self.assertEqual(target.hp,hp)
        self.assertEqual(self.combat.combo,0)

    def test_super_traps_on_contact_only(self):
        for _ in range(5):
            self.combat.slash()
            self.assertNotIn('super',self.advance(25))
        self.assertEqual(self.combat.combo,0)
        self.assertIsNone(self.combat.trapped)

    def test_piercing_finisher(self):
        self.game.x = 40
        self.combat.slash()
        self.advance(10)
        self.combat.slash()
        self.advance(5)
        self.combat.fire()
        events = self.advance(48)
        self.assertIn('burst', events)
        self.assertIn('break', events)
        self.assertTrue(self.combat.bolts[0].charged)
        self.assertGreater(self.combat.bolts[0].x, 72)

    def test_rise_dive_bounce(self):
        self.game.x = 32
        self.combat.slash(-1)
        self.combat.slash(1)
        events = []
        for _ in range(22):
            events.extend(self.game.step(1, False))
        self.assertIn('rise', events)
        self.assertEqual(self.combat.targets[0].hp, self.combat.targets[0].max_hp)
        self.assertLess(self.game.y, -20)
        events = self.advance(7)
        self.assertIn('plunge', events)
        self.assertIn('break', events)
        self.assertLess(self.game.vy, 0)
        self.assertFalse(self.combat.rise_used)

    def test_dash_attack(self):
        self.game.tap(1)
        self.game.tap(1)
        self.combat.slash()
        events = self.advance(3)
        self.assertIn('thrust', events)
        self.assertIn('break', events)
        self.assertTrue(self.game.dashing)

    def test_eight_directions(self):
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
            game = Game(21)
            game.step(dx, False, True, dy)
            bolt = game.combat.bolts[0]
            self.assertAlmostEqual(bolt.vx, 427*dx/hypot(dx,dy))
            self.assertAlmostEqual(bolt.vy, 427*dy/hypot(dx,dy))

    def test_fire_and_holster(self):
        self.game.step(0,False,False,-1)
        self.assertFalse(self.combat.bolts)
        for _ in range(55):
            self.game.step(0,False,True)
        self.assertEqual(self.combat.targets[0].hp, 0)
        self.assertGreater(self.combat.reload, 0)
        self.advance(14)
        self.assertLessEqual(self.combat.reload, 0)


if __name__ == '__main__':
    unittest.main()
