"""Window and overlay regressions; run with SDL's dummy drivers headlessly."""
import unittest
from unittest.mock import Mock, patch

import pygame as pg
import main
from menus import Menus
from world import Game


class WindowTests(unittest.TestCase):
    def tearDown(self):
        pg.quit()

    def test_empty_viewport_ignores_mouse_on_each_overlay(self):
        game = Game(1)
        for bag in (False, True):
            for size in ((0, 10), (10, 0), (0, 0)):
                for kind in (pg.MOUSEMOTION, pg.MOUSEBUTTONDOWN):
                    with self.subTest(bag=bag, size=size, kind=kind):
                        menu = Menus()
                        menu.title, menu.bag = not bag, bag
                        event = pg.event.Event(kind, pos=(0, 0), button=1)
                        self.assertTrue(menu.handle(event, game, pg.Rect((0, 0), size)))
                        self.assertEqual((menu.title, menu.bag), (not bag, bag))
                        self.assertEqual((menu.row, menu.item), (0, 0))

    def test_focus_loss_stays_paused_after_closing_each_overlay(self):
        for bag in (False, True):
            with self.subTest(bag=bag):
                menu = Menus()
                menu.title, menu.bag = not bag, bag
                key = pg.K_TAB if bag else pg.K_RETURN
                batches = [
                    [pg.event.Event(pg.WINDOWFOCUSLOST)],
                    [pg.event.Event(pg.WINDOWFOCUSGAINED),
                     pg.event.Event(pg.KEYDOWN, key=key, mod=0)],
                    [pg.event.Event(pg.QUIT)],
                ]
                game = Game(1)
                with (patch.object(main, 'Menus', return_value=menu),
                      patch.object(main, 'new_game', return_value=game),
                      patch.object(main, 'sounds', return_value={}),
                      patch.object(pg.event, 'get', side_effect=batches),
                      patch.object(pg.time, 'Clock', return_value=Mock(tick=Mock(return_value=17))),
                      patch.object(main, 'hud') as hud):
                    main.main()
                self.assertFalse(menu.title or menu.bag)
                self.assertTrue(hud.call_args.args[2])
                self.assertEqual(game.time, 0)

    def test_tiny_window_renders_and_quits(self):
        set_mode = pg.display.set_mode
        batches = [[pg.event.Event(pg.MOUSEMOTION, pos=(0, 0))],
                   [pg.event.Event(pg.QUIT)]]
        with (patch.object(pg.display, 'set_mode', side_effect=lambda *args: set_mode((1, 1))),
              patch.object(pg.event, 'get', side_effect=batches),
              patch.object(main, 'sounds', return_value={})):
            main.main()


if __name__ == '__main__':
    unittest.main()
