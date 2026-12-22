"""Playback and semantic audio events, using SDL dummy drivers in CI."""
import json
import unittest
from unittest.mock import patch
import pygame as pg
from audio import Audio, ROOT, soundscape
from main import sounds
from world import Game, DT
from adventure import HAMMER


class AudioTests(unittest.TestCase):
    def tearDown(self):
        pg.mixer.quit()

    def test_imported_assets_decode_and_synthesized_timing_is_preserved(self):
        pg.mixer.quit()
        cues = sounds()
        self.assertEqual(pg.mixer.get_init(), (44100, -16, 2))
        self.assertAlmostEqual(cues['jump'].get_length(), .16, places=3)
        entries = json.loads((ROOT / 'SOURCES.json').read_text())
        for item in entries:
            with self.subTest(file=item['file']):
                self.assertGreater(pg.mixer.Sound(str(ROOT / item['file'])).get_length(), 0)

    def test_muting_stops_all_layers_and_unmuting_restores_scene(self):
        audio = Audio(sounds())
        game = Game(1)
        audio.update(game)
        audio.play('confirm')
        self.assertTrue(pg.mixer.music.get_busy())
        self.assertTrue(pg.mixer.Channel(2).get_busy())
        self.assertEqual(audio.ambience, 'valley')
        audio.mute(True)
        audio.play('victory')
        audio.update(game)
        self.assertFalse(pg.mixer.music.get_busy())
        self.assertFalse(pg.mixer.get_busy())
        audio.mute(False)
        audio.update(game)
        self.assertTrue(pg.mixer.music.get_busy())
        self.assertEqual(audio.music, 'valley')

    def test_scene_priority_and_rapid_transition_back(self):
        game = Game(1)
        game.teleport(2900, 1)
        self.assertEqual(soundscape(game), ('boss', None))
        self.assertEqual(soundscape(game, True), ('valley', None))
        game.boss.hp = 0
        self.assertEqual(soundscape(game), ('castle', 'volcano'))
        game.teleport(750, 1)
        game.interact()
        self.assertEqual(soundscape(game), ('inn', 'inn'))
        audio = Audio(sounds())
        with patch.object(pg.time, 'get_ticks', return_value=1000):
            audio.update(game)
            self.assertEqual(audio.music, 'inn')
            game.change_room('')
            audio.update(game)
            game.interact()
            audio.update(game)
        with patch.object(pg.time, 'get_ticks', return_value=2000):
            audio.update(game)
        self.assertEqual(audio.music, 'inn')
        self.assertTrue(pg.mixer.music.get_busy())

    def test_success_only_interactions_and_single_victory(self):
        game = Game(1)
        game.heal()
        self.assertNotIn('heal', game.audio_events)
        game.hp = 1
        game.pack.potions = 1
        game.heal()
        self.assertIn('heal', game.audio_events)
        game.audio_events.clear()
        game.menu = 'MIRA'
        game.interact()
        self.assertNotIn('purchase', game.audio_events)
        game.pack.gold = 10
        game.interact()
        self.assertIn('purchase', game.audio_events)
        game.audio_events.clear()
        game.pack.toggle(game, HAMMER)
        self.assertNotIn('equip', game.audio_events)
        game.teleport(1000, 1)
        self.assertIn('checkpoint', game.audio_events)
        self.assertIn('teleport', game.audio_events)
        game.interact()
        game.boss.hp = 0
        for _ in range(3):
            game.step(0, False)
        self.assertEqual(list(game.audio_events).count('victory'), 1)
        game.pack.toggle(game, HAMMER)
        self.assertIn('equip', game.audio_events)

    def test_audio_unavailable_is_safe(self):
        with patch.object(pg.mixer, 'init', side_effect=pg.error('no device')):
            audio = Audio(sounds())
        self.assertFalse(audio.enabled)
        audio.play('heal')
        audio.update(Game(1))
        audio.mute(True)


if __name__ == '__main__':
    unittest.main()
