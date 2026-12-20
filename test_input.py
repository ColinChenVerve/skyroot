import unittest
import pygame as pg
from main import cancel_attacks, fit_frame
from menus import Menus
from world import Game


class InputTests(unittest.TestCase):
    def test_skinny_window(self):
        frame = fit_frame(pg.Surface((512, 288)), pg.Surface((1, 32)))
        self.assertEqual(frame.size, (1, 1))
        menu = Menus()
        menu.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, pos=(0, 0), button=1),
                    Game(1), pg.Rect(0, 0, 0, 1))
        self.assertTrue(menu.title)

    def test_menu_discards_pending_attacks(self):
        combat = Game(1).combat
        combat.press_blade(1)
        combat.fire()
        combat.release = True
        cancel_attacks(combat)
        self.assertFalse(combat.release or combat.charging or combat.slashes or combat.shot_buffer)
