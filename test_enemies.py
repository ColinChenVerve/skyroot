import unittest
from enemies import Slime, Bird
from world import Game, DT, DASH_STEPS


class EnemyTests(unittest.TestCase):
    def setUp(self):
        self.game = Game(21)
        self.slime = self.game.enemies.active[1, Slime]
        self.bird = self.game.enemies.active[1, Bird]
        self.island = self.slime.home

    def land(self, offset):
        g = self.game
        g.x = g.spawn_x = self.island.left + offset
        g.y = self.island.top
        g.safe = g.floor = self.island

    def test_slime_traverses_both_lips(self):
        seen = set()
        for _ in range(2400):
            self.slime.step(self.game, DT)
            if self.slime.hang > 0:
                seen.add(self.slime.side)
                self.assertEqual(self.slime.angle, 180)
                self.assertEqual(self.slime.y, self.island.top + self.island.depth(self.slime.x) + 7)
        self.assertEqual(seen, {-1, 1})

    def test_bird_warning_dive_and_return(self):
        for _ in range(300):
            self.game.step(0, False)
        self.assertEqual(self.bird.phase, 'patrol')
        self.assertEqual(self.game.hp, 3)
        self.land(40)
        self.slime.distance = -69
        self.slime.facing = 1
        self.slime.place()
        self.slime.hang = 4
        phases = []
        for _ in range(265):
            self.game.step(0, False)
            if not phases or self.bird.phase != phases[-1]:
                phases.append(self.bird.phase)
        self.assertEqual(phases, ['warn', 'dive', 'rise', 'patrol'])
        self.assertEqual(self.game.hp, 2)

    def test_blaster_kills_bird_and_does_not_respawn_it(self):
        self.land(40)
        # A slime at the player's feet must not intercept an upward shot.
        self.slime.distance = 40
        self.bird.phase, self.bird.timer = 'warn', 0
        self.bird.ox, self.bird.oy = self.game.x, self.island.top - 65
        self.bird.x = self.game.x
        for _ in range(50):
            self.game.step(0, False, True, -1)
        self.assertIn((1, Bird), self.game.enemies.defeated)
        self.assertEqual(self.slime.hp, self.slime.max_hp)
        self.game.world.update(1400)
        self.game.enemies.update(self.game, DT)
        self.game.world.update(0)
        self.game.enemies.update(self.game, DT)
        self.assertNotIn((1, Bird), self.game.enemies.active)

    def test_sword_hits_before_contact(self):
        self.land(self.slime.distance)
        self.game.combat.slash()
        self.assertIn('hit', self.game.step(0, False))
        self.assertEqual(self.game.hp, 3)
        self.assertGreater(self.slime.stun, 0)
        self.assertEqual(self.slime.hp, self.slime.max_hp-3)

    def test_dash_avoids_damage(self):
        self.land(6)
        self.game.tap(1)
        self.game.tap(1)
        for _ in range(DASH_STEPS):
            self.game.step(0, False)
        self.assertGreater(self.game.x, self.slime.x)
        self.assertEqual(self.game.hp, 3)

    def test_recovery_and_respawn(self):
        self.land(self.slime.distance)
        self.assertIn('hurt', self.game.step(0, False))
        for _ in range(20):
            self.game.step(0, False)
        self.assertEqual(self.game.hp, 2)
        self.game.flash = 0
        self.game.hp = 1
        self.game.spawn_x = self.island.left + 18
        self.assertIn('return', self.game.step(0, False))
        self.assertEqual(self.game.hp, 3)
        self.assertEqual(self.game.x, self.game.spawn_x)
        self.assertGreater(self.game.flash, 1)


if __name__ == '__main__':
    unittest.main()
