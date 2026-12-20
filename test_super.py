import unittest
from enemies import Slime, Bird
from world import Game


class TrapTests(unittest.TestCase):
    def setUp(self):
        self.g=Game(21)

    def tap(self, ticks):
        self.g.combat.press_blade(0)
        self.g.step(0,False)
        self.g.combat.release_blade()
        for _ in range(ticks-1):
            self.g.step(0,False)

    def begin(self,foe):
        for _ in range(3):
            self.tap(25)
        self.assertEqual(self.g.combat.combo,3)
        self.tap(12)
        self.assertIs(self.g.combat.trapped,foe)

    def test_slime_trapped_until_defeat(self):
        g=self.g
        foe=g.enemies.active[1,Slime]
        g.enemies.active[1,Bird].cooldown=4  # Isolate contact with the trapped slime.
        g.floor=g.safe=foe.home
        g.x,g.y=foe.x-15,foe.home.top
        self.begin(foe)
        pos=foe.x,foe.y
        for _ in range(5):
            self.tap(14)
            self.assertEqual((foe.x,foe.y),pos)
        self.assertEqual(g.hp,3)
        self.assertEqual(g.pack.slimes,1)
        self.assertIsNone(g.combat.trapped)

    def test_bird_resumes_when_taps_stop(self):
        g=self.g
        foe=g.enemies.active[1,Bird]
        foe.phase,foe.timer='warn',0
        foe.ox=foe.x=35
        foe.oy=foe.y=-16
        self.begin(foe)
        timer=foe.timer
        self.tap(18)
        self.assertEqual(foe.timer,timer)
        for _ in range(50):
            g.step(0,False)
        self.assertIsNone(g.combat.trapped)
        self.assertGreater(foe.timer,timer)

    def test_knight_lock_and_dash_cancel(self):
        g=self.g
        g.world.update(16000)
        g.floor=next(i for i in g.world.islands if i.site)
        g.change_room('arena')
        g.x=g.boss.x-42
        self.begin(g.boss)
        hp=g.boss.hp
        timer=g.boss.timer
        for _ in range(8):
            self.tap(14)
        self.assertEqual(g.boss.hp,hp-32)
        self.assertEqual(g.boss.timer,timer)
        g.tap(-1)
        g.tap(-1)
        g.step(-1,False)
        self.assertIsNone(g.combat.trapped)
        self.assertLess(g.boss.timer,timer)


if __name__ == '__main__':
    unittest.main()
