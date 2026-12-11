"""Unit tests for pure logic (no Qt, no audio). Run from OpenPiano/:
    python -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from collections import deque
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from openpiano.core import settings_store
from openpiano.core.audio_levels import normalize_volume
from openpiano.core.config import DATA_DIR_NAME, STAT_TITLES, normalize_ui_scale
from openpiano.core.music_logic import clamp_transposed_note, sustain_hold_ms
from openpiano.core.normalize import clamp_float, clamp_int, quantize_step
from openpiano.core.stats_logic import collect_stats_values, trim_kps_events


class NormalizeTests(unittest.TestCase):
    def test_clamp_int(self):
        self.assertEqual(clamp_int(5, 0, 10, default=1), 5)
        self.assertEqual(clamp_int(99, 0, 10, default=1), 10)
        self.assertEqual(clamp_int("x", 0, 10, default=1), 1)

    def test_clamp_float_and_quantize(self):
        self.assertEqual(clamp_float(-1, 0.0, 2.0, default=1.0), 0.0)
        self.assertEqual(quantize_step(1.03, 0.75, 2.0, 0.05), 1.05)
        self.assertEqual(normalize_ui_scale(99), 2.0)


class MusicLogicTests(unittest.TestCase):
    def test_transpose_clamps(self):
        self.assertEqual(clamp_transposed_note(60, 12, 21, 108), 72)
        self.assertEqual(clamp_transposed_note(108, 12, 21, 108), 108)

    def test_sustain_hold(self):
        self.assertEqual(sustain_hold_ms(0), 0)
        self.assertIsNone(sustain_hold_ms(100))
        self.assertTrue(80 < sustain_hold_ms(50) < 2400)


class VolumeTests(unittest.TestCase):
    def test_normalize_volume(self):
        self.assertEqual(normalize_volume(0.5), 0.5)
        self.assertEqual(normalize_volume(99), 2.0)
        self.assertEqual(normalize_volume("bad"), 1.0)
        self.assertEqual(normalize_volume(float("inf")), 1.0)


class StatsTests(unittest.TestCase):
    def test_trim_and_collect(self):
        events = deque([0.9, 1.5, 2.0])  # 0.9 is outside the 1s window
        trim_kps_events(events, 1.0, now=2.0)
        self.assertEqual(list(events), [1.5, 2.0])
        values = collect_stats_values(
            volume=1.0, sustain_percent=100, sustain_temporarily_off=False,
            transpose=0, note_sources={60: {"kb"}}, sustained_notes={64: None},
            kps_events=deque(), kps_window_seconds=1.0,
            stats_order=("volume", "polyphony"),
        )
        self.assertEqual(values["volume"], "100%")
        self.assertEqual(values["polyphony"], "002")

    def test_plain_language_titles(self):
        self.assertEqual(STAT_TITLES["kps"], "Keys / sec")
        self.assertEqual(STAT_TITLES["polyphony"], "Notes sounding")


class SettingsMigrationTests(unittest.TestCase):
    def test_legacy_settings_read_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            legacy_dir = Path(tmp) / "OpenPiano"
            legacy_dir.mkdir()
            (legacy_dir / settings_store.SETTINGS_FILE_NAME).write_text(
                json.dumps({"volume": 0.25, "transpose": 3}), encoding="utf-8")
            settings_store._SETTINGS_DIR_CACHE = None
            try:
                with mock.patch.dict(os.environ, {"LOCALAPPDATA": tmp}):
                    loaded = settings_store.load_settings()
                    self.assertEqual(loaded.volume, 0.25)
                    self.assertEqual(loaded.transpose, 3)
                    # New saves go to the fork's own folder.
                    settings_store.save_settings(loaded)
                    self.assertTrue(
                        (Path(tmp) / DATA_DIR_NAME
                         / settings_store.SETTINGS_FILE_NAME).exists())
            finally:
                settings_store._SETTINGS_DIR_CACHE = None


if __name__ == "__main__":
    unittest.main()
