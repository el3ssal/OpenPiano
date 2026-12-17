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
from openpiano.core.instrument_registry import InstrumentInfo, is_deletable_user_sound
from openpiano.core.config import DATA_DIR_NAME, DEFAULT_TRANSPOSE, LEGACY_DATA_DIR_NAME, STAT_TITLES, normalize_ui_scale
from openpiano.core.data_migration import migrate_legacy_data_dir
from openpiano.core.music_logic import clamp_transposed_note, sustain_hold_ms
from openpiano.core.native_audio import parse_output_devices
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


class DeletableUserSoundTests(unittest.TestCase):
    def _item(self, path: Path, source: str) -> InstrumentInfo:
        return InstrumentInfo(
            id=f"{source}:{path.name.lower()}",
            name=path.stem,
            path=path,
            source=source,  # type: ignore[arg-type]
        )

    def test_user_sound_in_user_dir_is_deletable(self):
        with tempfile.TemporaryDirectory() as tmp:
            user_dir = Path(tmp) / "soundfonts"
            user_dir.mkdir()
            for name in ("Mine.sf2", "Other.SF3"):
                item = self._item(user_dir / name, "localappdata")
                self.assertTrue(is_deletable_user_sound(item, user_dir), name)

    def test_builtin_is_never_deletable(self):
        with tempfile.TemporaryDirectory() as tmp:
            user_dir = Path(tmp) / "soundfonts"
            user_dir.mkdir()
            # Even a builtin item pointing inside the user folder is refused.
            item = self._item(user_dir / "GrandPiano.sf2", "builtin")
            self.assertFalse(is_deletable_user_sound(item, user_dir))

    def test_outside_user_dir_is_not_deletable(self):
        with tempfile.TemporaryDirectory() as tmp:
            user_dir = Path(tmp) / "soundfonts"
            user_dir.mkdir()
            elsewhere = self._item(Path(tmp) / "Mine.sf2", "localappdata")
            self.assertFalse(is_deletable_user_sound(elsewhere, user_dir))
            nested_dir = user_dir / "nested"
            nested_dir.mkdir()
            nested = self._item(nested_dir / "Mine.sf2", "localappdata")
            self.assertFalse(is_deletable_user_sound(nested, user_dir))

    def test_bad_suffix_is_not_deletable(self):
        with tempfile.TemporaryDirectory() as tmp:
            user_dir = Path(tmp) / "soundfonts"
            user_dir.mkdir()
            for name in ("Mine.wav", "Mine.sf2.json", "Mine"):
                item = self._item(user_dir / name, "localappdata")
                self.assertFalse(is_deletable_user_sound(item, user_dir), name)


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
                    # Pre-2.2.0 settings: pitch shift reset to 0 once.
                    self.assertEqual(loaded.transpose, 0)
                    # New saves go to the fork's own folder.
                    settings_store.save_settings(loaded)
                    self.assertTrue(
                        (Path(tmp) / DATA_DIR_NAME
                         / settings_store.SETTINGS_FILE_NAME).exists())
            finally:
                settings_store._SETTINGS_DIR_CACHE = None


class AudioOutputDeviceTests(unittest.TestCase):
    def test_parse_output_devices(self):
        devices = parse_output_devices(
            "{0.0.0.1}\tSpeakers (Realtek)\t1\n"
            "{0.0.0.2}\tHeadset Stereo\t0\n"
            "garbage line\n\tNo id\t0\n")
        self.assertEqual(len(devices), 2)
        self.assertTrue(devices[0]["is_default"])
        self.assertEqual(devices[1]["name"], "Headset Stereo")

    def test_output_device_setting_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "settings.json"
            settings_store.save_settings(settings_store.AppSettings(
                audio_output_device_id="{0.0.0.2}",
                audio_output_device_name="Headset Stereo"), path)
            loaded = settings_store.load_settings(path)
            self.assertEqual(loaded.audio_output_device_id, "{0.0.0.2}")
            self.assertEqual(loaded.audio_output_device_name, "Headset Stereo")


class FreshInstallDefaultTests(unittest.TestCase):
    def test_pitch_shift_starts_at_zero(self):
        self.assertEqual(DEFAULT_TRANSPOSE, 0)
        self.assertEqual(settings_store.AppSettings().transpose, 0)
        with tempfile.TemporaryDirectory() as tmp:
            loaded = settings_store.load_settings(Path(tmp) / "missing.json")
            self.assertEqual(loaded.transpose, 0)

    def test_pitch_shift_one_time_reset_on_upgrade(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "settings.json"
            path.write_text('{"transpose": 14}', encoding="utf-8")
            loaded = settings_store.load_settings(path)
            self.assertEqual(loaded.transpose, 0)
            # User changes it afterwards: must persist, not reset again.
            from dataclasses import replace
            settings_store.save_settings(replace(loaded, transpose=5), path)
            self.assertEqual(settings_store.load_settings(path).transpose, 5)

    def test_data_dir_name_is_openpiano(self):
        self.assertEqual(DATA_DIR_NAME, "OpenPiano")


class DataMigrationTests(unittest.TestCase):
    def test_copies_missing_never_overwrites_keeps_old(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            old = base / LEGACY_DATA_DIR_NAME
            (old / "soundfonts").mkdir(parents=True)
            (old / settings_store.SETTINGS_FILE_NAME).write_text('{"transpose": 3}')
            (old / "soundfonts" / "mine.sf2").write_bytes(b"sf2")
            (old / "soundfonts" / "mine.sf2.json").write_text("{}")
            new = base / DATA_DIR_NAME
            (new / "soundfonts").mkdir(parents=True)
            (new / "soundfonts" / "mine.sf2").write_bytes(b"newer")

            copied = migrate_legacy_data_dir(base)
            self.assertEqual(copied, 2)  # settings + sidecar, not the sf2
            self.assertEqual((new / settings_store.SETTINGS_FILE_NAME).read_text(),
                             '{"transpose": 3}')
            self.assertEqual((new / "soundfonts" / "mine.sf2").read_bytes(), b"newer")
            self.assertTrue((old / "soundfonts" / "mine.sf2").exists())
            # Idempotent: second run copies nothing.
            self.assertEqual(migrate_legacy_data_dir(base), 0)

    def test_no_legacy_folder_is_noop(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(migrate_legacy_data_dir(Path(tmp)), 0)


class ThemeModeTests(unittest.TestCase):
    def test_amoled_is_pure_black_and_cycles(self):
        from openpiano.core.theme import get_theme, next_theme_mode, normalize_theme_mode
        self.assertEqual(get_theme("amoled").app_bg, "#000000")
        self.assertEqual(get_theme("amoled").panel_bg, "#000000")
        self.assertEqual(next_theme_mode("light"), "dark")
        self.assertEqual(next_theme_mode("dark"), "amoled")
        self.assertEqual(next_theme_mode("amoled"), "light")
        self.assertEqual(normalize_theme_mode("bogus"), "dark")

    def test_amoled_setting_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "settings.json"
            settings_store.save_settings(
                settings_store.AppSettings(theme_mode="amoled"), path)
            self.assertEqual(settings_store.load_settings(path).theme_mode, "amoled")


class InstallerUpgradeTests(unittest.TestCase):
    def test_in_place_upgrade_and_data_preservation(self):
        from openpiano.core.config import INNO_SETUP_APP_ID
        iss = (Path(__file__).resolve().parents[2]
               / "installer" / "OpenPiano.iss").read_text(encoding="utf-8")
        # Stable AppId = in-place upgrade, never a second program.
        self.assertIn(f"AppId={INNO_SETUP_APP_ID}", iss)
        self.assertIn("UsePreviousAppDir=yes", iss)
        self.assertIn("CloseApplications=yes", iss)
        # Installer must never delete user data.
        sections = [line.strip() for line in iss.splitlines()
                    if line.strip().startswith("[")]
        self.assertNotIn("[InstallDelete]", sections)
        self.assertNotIn("[UninstallDelete]", sections)
        self.assertNotIn("LOCALAPPDATA", iss.split("[Files]")[1])


if __name__ == "__main__":
    unittest.main()
