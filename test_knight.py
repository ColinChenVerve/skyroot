import unittest
from world import Game
from enemies import Slime
from adventure import IronKnight


class KnightTests(unittest.TestCase):
    def setUp(self):
        self.game = Game(21)
        self.combat = self.game.combat

    def advance(self, ticks):
        events = []
        for _ in range(ticks):
            events.extend(self.game.step(0,False))
        return events

    def test_missing_does_not_build_or_refresh_combo(self):
        for _ in range(3):
            self.combat.slash()
        events = self.advance(78)
        self.assertNotIn('super',events)
        self.assertEqual(self.combat.combo,0)
        self.game.x=40
        self.combat.slash()
        self.advance(25)
        remaining=self.combat.chain_time
        self.game.facing=-1
        self.combat.slash()
        self.advance(25)
        self.assertEqual(self.combat.combo,1)
        self.assertLess(self.combat.chain_time,remaining)
        self.advance(200)
        self.assertEqual(self.combat.combo,0)

    def test_charge(self):
        self.combat.press_blade(0)
        self.assertIn('ready',self.advance(70))
        self.assertEqual(self.combat.combo,0)
        self.combat.release_blade()
        events=self.advance(32)
        self.assertIn('crescent',events)
        self.assertIn('break',events)

    def test_air_jump_and_slam(self):
        g=self.game
        g.jump()
        for _ in range(38):
            g.step(0,True)
        g.jump()
        self.assertIn('wings',self.advance(1))
        g.jump()
        self.assertNotIn('wings',self.advance(15))
        g.jump(True)
        events=self.advance(56)
        self.assertIn('quake',events)
        self.assertIn('break',events)
        self.assertFalse(g.double_used)

    def test_parry_contact(self):
        g=self.game
        slime=g.enemies.active[1,Slime]
        g.x,g.y=slime.x,slime.home.top
        self.combat.parry()
        self.assertIn('counter',self.advance(1))
        self.assertEqual(g.hp,3)
        self.assertIn((1,Slime),g.enemies.defeated)

    def test_hammer_parry(self):
        g=self.game
        g.world.update(16000)
        g.floor=next(i for i in g.world.islands if i.site)
        g.change_room('arena')
        self.assertIsInstance(g.boss,IronKnight)
        for _ in range(500):
            if g.boss.phase=='strike' and g.boss.timer<.14:
                g.x = 130
                g.combat.parry()
                break
            self.advance(1)
        self.assertIn('counter',self.advance(20))
        self.assertEqual(g.boss.phase,'stunned')
        self.assertEqual(g.hp,3)
        self.assertEqual(g.boss.hp,g.boss.max_hp-8)

    def test_gold_and_upgrade_caps(self):
        g=self.game
        island=next(i for i in g.world.islands if i.number==1)
        g.x,g.y=island.center,island.top
        self.assertIn('star',self.advance(1))
        self.assertEqual(g.pack.gold,1)
        self.assertGreater(g.gold_time,0)
        self.advance(165)
        self.assertEqual(g.gold_time,0)
        self.assertEqual(g.pack.gold,1)
        g.earn(100)
        for _ in range(3):
            g.pack.trade(g,'MIRA',2)
            g.pack.trade(g,'BRAM',2)
        self.assertEqual(g.pack.max_hp,5)
        self.assertEqual(g.pack.blaster,1)
        self.assertEqual(g.pack.gold,19)
        events=g.step(0,False,True,-1)
        self.assertIn('break',events)
        self.assertEqual(g.pack.birds,1)


if __name__ == '__main__':
    unittest.main()
