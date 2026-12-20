import unittest
import pygame as pg
from adventure import HAMMER, FURY, GAUNTLETS
from art import draw_world
from frost import DarkLich, Lich
from interface import hud
from menus import Menus, draw_bag, draw_title
from places import draw_adventure_ui
from scenery import Sky
from world import Game


class RewardTests(unittest.TestCase):
    def test_loot_and_equipment(self):
        g = Game(21)
        p = g.pack
        p.toggle(g, HAMMER)
        p.toggle(g, FURY)
        self.assertFalse(p.hammer or p.helmet)
        screen = pg.Surface((640,360))
        for mark,item in ((1000,HAMMER),(2000,FURY)):
            g.teleport(mark,1)
            g.interact()
            g.boss.hp = 0
            g.step(0,False)
            draw_adventure_ui(screen,g)
            p.toggle(g,item)
            for _ in range(310):
                g.step(0,False)
            self.assertFalse(g.room)
        self.assertEqual(p.gold,160)
        self.assertTrue(p.hammer and p.helmet)
        self.assertEqual((g.hp,p.max_hp),(5,5))
        g.hurt()
        p.toggle(g,FURY)
        self.assertEqual((g.hp,p.max_hp),(3,3))
        p.toggle(g,FURY)
        self.assertEqual(g.hp,4)
        for _ in range(3):
            p.trade(g,'MIRA',2)
        self.assertEqual((g.hp,p.max_hp),(6,7))
        g.teleport(0,-1)
        g.x,g.facing = 9,1
        g.combat.slash()
        g.step(0,False)
        self.assertEqual(g.combat.targets[0].hp,18)
        draw_world(screen,g)
        p.sword = 2
        p.toggle(g,HAMMER)
        self.assertEqual(p.damage,8)

    def test_lava_gauntlets_unlock_stack_and_toggle(self):
        g = Game(21)
        m = Menus()
        m.title = False
        frame = pg.Rect(0,0,512,288)
        g.pack.toggle(g,GAUNTLETS)
        self.assertFalse(g.pack.gauntlets)
        g.teleport(2900,1)
        g.boss.hp = 0
        g.step(0,False)
        for k in (pg.K_TAB,pg.K_RETURN):
            m.handle(pg.event.Event(pg.KEYDOWN,key=k),g,frame)
        self.assertTrue(g.pack.gauntlets)
        self.assertEqual(g.pack.damage,7)
        g.pack.victory = True
        g.pack.toggle(g,HAMMER)
        self.assertEqual(g.pack.damage,16)
        draw_bag(pg.Surface(frame.size),g,m.item,0)
        g.teleport(0,1)
        g.x = 25
        g.combat.slash()
        g.step(0,False)
        self.assertEqual(g.combat.targets[0].hp,14)
        draw_world(pg.Surface(frame.size),g)
        g.pack.toggle(g,GAUNTLETS)
        self.assertEqual(g.pack.damage,12)

    def test_dark_lich_keeps_moving_through_hits(self):
        g = Game(21)
        g.pack.dragon = True
        g.teleport(2500,1)
        b = g.enemies.active[0,DarkLich]
        self.assertEqual(b.max_hp,480)
        g.x = b.x - 32
        g.combat.slash()
        self.assertIn('hit',g.step(0,False))
        self.assertEqual(b.stun,0)
        for _ in range(26):
            g.step(0,False)
        g.combat.combo, g.combat.chain_time = 3,1
        g.combat.slash()
        self.assertIn('hit',g.step(0,False))
        self.assertIsNone(g.combat.trapped)
        self.assertEqual(b.hp,b.max_hp-7)
        self.assertEqual(b.phase,'warn')

    def test_menu_keyboard_and_mouse(self):
        g = Game(42)
        menu = Menus()
        screen = pg.Surface((512,288))
        frame = pg.Rect(10,30,1024,576)

        def press(key):
            self.assertTrue(menu.handle(pg.event.Event(pg.KEYDOWN,key=key),g,frame))

        def click(x,y):
            event = pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(10+2*x,30+2*y))
            self.assertTrue(menu.handle(event,g,frame))

        draw_title(screen,g,Sky(),menu.row,False,0)
        press(pg.K_DOWN)
        press(pg.K_LEFT)
        self.assertEqual(g.difficulty,'EASY')
        g.hurt()
        self.assertEqual(g.flash,2)
        click(250,156)
        click(250,156)
        self.assertEqual(g.difficulty,'HARD')
        g.hurt()
        self.assertEqual(g.flash,.8)
        click(150,198)
        self.assertTrue(menu.bag)
        press(pg.K_ESCAPE)
        click(164,125)
        self.assertFalse(menu.bag or menu.title)
        g.pack.dragon = True
        press(pg.K_TAB)
        press(pg.K_s)
        press(pg.K_RETURN)
        self.assertTrue(g.pack.helmet)
        draw_bag(screen,g,menu.item,0)
        click(222,141)
        self.assertFalse(g.pack.helmet)
        click(70,230)
        self.assertFalse(menu.bag)

    def test_post_dragon_patrols_and_jump_on_both_routes(self):
        for d in (-1,1):
            g = Game(21)
            g.teleport(2500,d)
            self.assertFalse(any(isinstance(e,Lich) for e in g.enemies.active.values()))
            g.pack.dragon = True
            g.teleport(2200,d)
            self.assertTrue(any(type(e) is Lich for e in g.enemies.active.values()))
            g.teleport(2500,d)
            self.assertGreater(g.floor.right-g.floor.left,336)
            b = g.enemies.active[0,DarkLich]
            self.assertGreater(b.hp,Lich.max_hp)
            screen = pg.Surface((512,288))
            draw_world(screen,g)
            hud(screen,g,False,False)
            g.flash = 100
            goal = g.floor.number + d
            jumped = False
            for _ in range(660):
                if g.floor and g.floor.site == 'caldera' and abs(g.x-g.floor.center)>=176:
                    g.jump()
                g.step(d if g.safe.number != goal else 0,True)
                if b.phase == 'leap' and b.y < b.home.top-50:
                    jumped = True
                if b.home.number == goal:
                    break
            self.assertTrue(jumped)
            self.assertIs(g.enemies.active[0,DarkLich],b)
            self.assertEqual(b.home,g.floor)
            self.assertEqual(b.y,g.floor.top-17)
            # Isolate the parry from the native patrol on the landing island.
            g.enemies.defeated.update(k for k in g.enemies.active if k[1] is not DarkLich)
            g.x = b.x
            g.combat.parry()
            self.assertIn('counter',g.step(0,False))
            self.assertEqual(b.hp,b.max_hp-8)
            b.hp = 0
            g.step(0,False)
            self.assertTrue(g.pack.dark_lich)
            g.teleport(2500,-d)
            self.assertNotIn((0,DarkLich),g.enemies.active)
