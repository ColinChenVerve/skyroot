import unittest
from world import Game, World


class AdventureTests(unittest.TestCase):
    def test_landmarks(self):
        for seed in range(12):
            world = World(seed)
            for x in (12000,16000,-12000,-16000,12000):
                world.update(x)
                site = next(i for i in world.islands if i.site)
                self.assertEqual(site.center,x)
                self.assertEqual(site.site,'tavern' if abs(x)==12000 else 'portal')
                self.assertIn(site.right-site.left, (320,336))

    def test_inventory(self):
        g = Game(3)
        p = g.pack
        p.trade(g,'MIRA',0)
        self.assertEqual(p.potions,0)
        p.gold = 50
        p.trade(g,'BRAM',0)
        p.trade(g,'BRAM',0)
        self.assertEqual(p.gold,36)
        self.assertEqual(p.sword,1)
        p.trade(g,'MIRA',1)
        for _ in range(3):
            g.hurt()
        self.assertEqual((g.hp,p.shield),(3,0))
        g.hurt()
        g.hurt()
        p.trade(g,'MIRA',0)
        g.heal()
        self.assertEqual((g.hp,p.potions,p.gold),(3,0,20))

    def test_complete_run(self):
        game = Game(21)

        def travel(place):
            for i in range(26000):
                if game.floor and game.floor.right-game.x <= 16:
                    game.jump()
                if i%48 == 0:
                    game.combat.slash()
                if not game.floor and game.vy>75 and any(
                        isle.left<game.x<isle.right for isle in game.world.islands):
                    game.jump(True)
                game.step(1,True,i%180<62)
                if game.nearby()==place and abs(game.x-game.floor.center)<8:
                    game.interact()
                    return
            self.fail('Could not reach '+place)

        def approach(name, direction):
            for _ in range(500):
                if game.nearby()==name:
                    game.interact()
                    return
                game.step(direction,False)
            self.fail('Could not interact with '+name)

        travel('TAVERN')
        self.assertEqual(game.room,'tavern')
        self.assertGreater(len(game.collected),0)
        self.assertEqual(game.pack.gold,len(game.collected))
        approach('QUEST BOARD',1)
        for _ in range(4):
            game.interact()
            earned = game.pack.gold
            game.interact()
            self.assertEqual(game.pack.gold,earned)
            game.select(1)
        self.assertEqual(len(game.pack.claimed),4)
        game.menu=''
        approach('MIRA',-1)
        game.interact()
        game.select(1)
        game.interact()
        game.menu=''
        approach('BRAM',1)
        game.select(1)
        game.interact()
        self.assertEqual((game.pack.potions,game.pack.shield,game.pack.sword),(1,3,2))
        game.menu=''
        approach('EXIT',-1)
        self.assertFalse(game.room)
        travel('PORTAL')
        self.assertEqual(game.room,'arena')
        self.assertEqual(game.screen_position(),(78,287))
        for _ in range(3600):
            if not game.room:
                break
            game.step(0,False)
        self.assertEqual(game.nearby(),'PORTAL')
        self.assertFalse(game.pack.victory)
        gold = game.pack.gold
        game.interact()
        for i in range(120*40):
            if not game.room:
                break
            if i%25 == 0:
                game.combat.slash()
            if game.hp==1:
                game.heal()
            game.step(1 if game.boss.x>game.x else -1,False)
            if game.room:
                self.assertTrue(26<=game.x<=614)
        self.assertTrue(game.pack.victory)
        self.assertEqual(game.pack.gold,gold+60)
        game.interact()
        self.assertFalse(game.room)


if __name__ == '__main__':
    unittest.main()
