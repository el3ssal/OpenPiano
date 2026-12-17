
from __future__ import annotations

import json
import os
import re
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from openpiano.core.config import (
    DATA_DIR_NAME,
    DEFAULT_TRANSPOSE,
    DEFAULT_PIANO_STYLE,
    DEFAULT_MASTER_VOLUME,
    DEFAULT_NOTE_VELOCITY,
    DEFAULT_THEME_MODE,
    INSTRUMENT_BANK_MAX,
    INSTRUMENT_BANK_MIN,
    INSTRUMENT_PRESET_MAX,
    INSTRUMENT_PRESET_MIN,
    NOTE_VELOCITY_MAX,
    NOTE_VELOCITY_MIN,
    SUSTAIN_PERCENT_MAX,
    SUSTAIN_PERCENT_MIN,
    TRANSPOSE_MAX,
    TRANSPOSE_MIN,
    PianoStyle,
    normalize_piano_style,
    normalize_ui_scale,
)
from openpiano.core.keymap import (
    KEYBIND_SCHEMA_VERSION,
    MIDI_END_88,
    MIDI_START_88,
    PianoMode,
    binding_from_id,
    binding_to_id,
)
from openpiano.core.keybind_remap import migrate_legacy_keybinds
from openpiano.core.normalize import clamp_int
from openpiano.core.audio_levels import normalize_volume
from openpiano.core.data_migration import migrate_legacy_data_dir

SETTINGS_FILE_NAME = "OpenPiano_config.json"
ThemeMode = Literal["dark", "light", "amoled"]
AnimationSpeed = Literal["instant", "fast", "normal", "slow", "very_slow"]


class SettingsSaveError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class AppSettings:
    mode: PianoMode = "61"
    instrument_id: str = ""
    volume: float = DEFAULT_MASTER_VOLUME
    velocity: int = DEFAULT_NOTE_VELOCITY
    show_stats: bool = True
    controls_open: bool = False
    transpose: int = DEFAULT_TRANSPOSE
    # One-time 2.2.0 migration: pitch shift reset to 0 on first run
    # after upgrading (Ahmed, 17 Dec 2026). Fresh installs start True;
    # settings files written before 2.2.0 lack the key, so loading one
    # resets transpose to 0 once, then later user changes persist.
    pitch_shift_reset_v220: bool = True
    sustain_percent: int = 100
    sustain_fade: int = 0
    hold_space_for_sustain: bool = False
    show_key_labels: bool = True
    show_note_labels: bool = False
    instrument_bank: int = 0
    instrument_preset: int = 0
    theme_mode: ThemeMode = DEFAULT_THEME_MODE
    ui_scale: float = 1.0
    piano_style: PianoStyle = DEFAULT_PIANO_STYLE
    animation_speed: AnimationSpeed = "instant"
    midi_input_device: str = ""
    audio_output_device_id: str = ""
    audio_output_device_name: str = ""
    white_key_color: str = ""
    white_key_pressed_color: str = ""
    black_key_color: str = ""
    black_key_pressed_color: str = ""
    window_x: int | None = None
    window_y: int | None = None
    window_width: int | None = None
    window_height: int | None = None
    window_maximized: bool = False
    custom_keybinds: dict[str, str | None] = field(default_factory=dict)
    sheet_autosave: bool = False
    sheet_height: int = 210
    sheet_delay: int = 3
    sheet_speed: int = 20
    sheet_text_size: int = 100


def _appdata_settings_dir() -> Path | None:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        return Path(local_app_data) / DATA_DIR_NAME
    return Path(__file__).resolve().parents[2]


def _ensure_settings_dir(path: Path) -> bool:
    try:
        path.mkdir(parents=True, exist_ok=True)
    except Exception:
        return False

    probe = path / ".openpiano_settings_probe.tmp"
    try:
        probe.write_text("ok", encoding="utf-8")
        probe.unlink(missing_ok=True)
    except Exception:
        try:
            if probe.exists():
                probe.unlink()
        except Exception:
            pass
        return False
    return True


_SETTINGS_DIR_CACHE: Path | None = None


def _settings_dir() -> Path:
    global _SETTINGS_DIR_CACHE
    if _SETTINGS_DIR_CACHE is not None:
        return _SETTINGS_DIR_CACHE

    appdata = _appdata_settings_dir()
    if appdata is None:
        appdata = Path(__file__).resolve().parents[2]
    if _ensure_settings_dir(appdata):
        _SETTINGS_DIR_CACHE = appdata
        return appdata

    fallback = Path(__file__).resolve().parents[2]
    if fallback != appdata and _ensure_settings_dir(fallback):
        _SETTINGS_DIR_CACHE = fallback
        return fallback
    return appdata


def _settings_path(path: Path | None = None) -> Path:
    if path is not None:
        return path
    return _settings_dir() / SETTINGS_FILE_NAME


def sheet_draft_path(settings_path: Path | None = None) -> Path:
    return _settings_path(settings_path).with_suffix(".sheet-draft.txt")


def _clamp_mode(value: Any) -> PianoMode:
    return value if isinstance(value, str) and value in {"61", "88"} else "61"


def _clamp_volume(value: Any) -> float:
    return normalize_volume(value)


def _clamp_bool(value: Any, default: bool) -> bool:
    return value if isinstance(value, bool) else default


def _clamp_int(value: Any, default: int, minimum: int, maximum: int) -> int:
    return clamp_int(value, minimum, maximum, default=default)


def _clamp_transpose(value: Any) -> int:
    return _clamp_int(value, 0, TRANSPOSE_MIN, TRANSPOSE_MAX)


def _clamp_sustain_percent(value: Any) -> int:
    return _clamp_int(value, 100, SUSTAIN_PERCENT_MIN, SUSTAIN_PERCENT_MAX)


def _clamp_sustain_fade(value: Any) -> int:
    return _clamp_int(value, 0, 0, 100)


def _clamp_velocity(value: Any) -> int:
    return _clamp_int(value, DEFAULT_NOTE_VELOCITY, NOTE_VELOCITY_MIN, NOTE_VELOCITY_MAX)


def _clamp_theme_mode(value: Any) -> ThemeMode:
    return value if isinstance(value, str) and value in {"dark", "light", "amoled"} else DEFAULT_THEME_MODE


def _clamp_animation_speed(value: Any) -> AnimationSpeed:
    if isinstance(value, str) and value in {"instant", "fast", "normal", "slow", "very_slow"}:
        return value
    return "instant"


def _clamp_midi_device_name(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    return value.strip()


_HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")


def _clamp_color(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    text = value.strip()
    if not text:
        return ""
    if _HEX_COLOR_RE.match(text):
        return text.lower()
    return ""


def _clamp_optional_window_position(value: Any) -> int | None:
    if value is None:
        return None
    try:
        parsed = int(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return max(-100000, min(100000, parsed))


def _clamp_optional_window_size(value: Any) -> int | None:
    if value is None:
        return None
    try:
        parsed = int(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return parsed if 200 <= parsed <= 100000 else None


def _clamp_custom_keybinds(value: Any) -> dict[str, str | None]:
    if not isinstance(value, dict):
        return {}
    parsed: dict[str, str | None] = {}
    for note_raw, binding_raw in value.items():
        if binding_raw is not None and not isinstance(binding_raw, str):
            continue
        try:
            note = int(str(note_raw).strip())
        except Exception:
            continue
        if note < MIDI_START_88 or note > MIDI_END_88:
            continue
        if binding_raw is None:
            parsed[str(note)] = None
            continue
        normalized = binding_from_id(binding_raw)
        parsed[str(note)] = binding_to_id(normalized) if normalized is not None else binding_raw
    return parsed


def _load_custom_keybinds(payload: dict[str, Any]) -> dict[str, str | None]:
    bindings = _clamp_custom_keybinds(payload.get("custom_keybinds"))
    if payload.get("keybind_schema_version") == KEYBIND_SCHEMA_VERSION:
        return bindings
    valid = {}
    for note, value in bindings.items():
        parsed = binding_from_id(value) if value is not None else None
        if value is None or parsed is not None:
            valid[int(note)] = parsed
    migrated = migrate_legacy_keybinds(valid, str(payload.get("keyboard_input_mode", "layout")))
    for note, binding in migrated.items():
        bindings[str(note)] = binding_to_id(binding) if binding is not None else None
    return bindings


def _preserve_previous_settings(file_path: Path) -> None:
    try:
        original = file_path.read_bytes()
    except FileNotFoundError:
        return
    try:
        payload = json.loads(original.decode("utf-8-sig"))
    except (ValueError, UnicodeError):
        payload = None
    if isinstance(payload, dict):
        try:
            version = int(payload.get("keybind_schema_version", 0))
        except (TypeError, ValueError, OverflowError):
            version = 0
        if version >= KEYBIND_SCHEMA_VERSION:
            return
        backup = file_path.with_name(f"{file_path.name}.keybinds-v1.bak")
        try:
            handle = backup.open("xb")
        except FileExistsError:
            return
    else:
        suffix = ".recovery.bak"
        number = 1
        while True:
            backup = file_path.with_name(file_path.name + suffix)
            try:
                handle = backup.open("xb")
                break
            except FileExistsError:
                if backup.read_bytes() == original:
                    return
                number += 1
                suffix = f".recovery.{number}.bak"
    try:
        with handle:
            handle.write(original)
            handle.flush()
            os.fsync(handle.fileno())
    except Exception:
        try:
            backup.unlink(missing_ok=True)
        except OSError:
            pass
        raise



def load_settings(path: Path | None = None) -> AppSettings:
    if path is None:
        # Copy settings/soundfonts from the old OpenPianoEl3ssal folder
        # into %LOCALAPPDATA%\OpenPiano if needed (never overwrites).
        migrate_legacy_data_dir()
    file_path = _settings_path(path)
    if not file_path.exists():
        return AppSettings()
    try:
        payload = json.loads(file_path.read_text(encoding="utf-8-sig"))
    except Exception:
        return AppSettings()
    if not isinstance(payload, dict):
        return AppSettings()

    mode = _clamp_mode(payload.get("mode"))
    instrument_id_raw = payload.get("instrument_id", "")
    instrument_id = str(instrument_id_raw).strip() if isinstance(instrument_id_raw, str) else ""
    volume = _clamp_volume(payload.get("volume"))
    velocity = _clamp_velocity(payload.get("velocity"))
    show_stats = _clamp_bool(payload.get("show_stats"), True)
    controls_open = _clamp_bool(payload.get("controls_open"), False)
    pitch_shift_reset_v220 = payload.get("pitch_shift_reset_v220") is True
    transpose = (
        _clamp_transpose(payload.get("transpose"))
        if pitch_shift_reset_v220 else DEFAULT_TRANSPOSE
    )
    sustain_percent = _clamp_sustain_percent(payload.get("sustain_percent"))
    sustain_fade = _clamp_sustain_fade(payload.get("sustain_fade"))
    hold_space_for_sustain = _clamp_bool(payload.get("hold_space_for_sustain"), False)
    show_key_labels = _clamp_bool(payload.get("show_key_labels"), True)
    show_note_labels = _clamp_bool(payload.get("show_note_labels"), False)
    instrument_bank = _clamp_int(payload.get("instrument_bank"), 0, INSTRUMENT_BANK_MIN, INSTRUMENT_BANK_MAX)
    instrument_preset = _clamp_int(
        payload.get("instrument_preset"),
        0,
        INSTRUMENT_PRESET_MIN,
        INSTRUMENT_PRESET_MAX,
    )
    theme_mode = _clamp_theme_mode(payload.get("theme_mode"))
    ui_scale = normalize_ui_scale(payload.get("ui_scale"))
    piano_style = normalize_piano_style(payload.get("piano_style"))
    animation_speed = _clamp_animation_speed(payload.get("animation_speed"))
    midi_input_device = _clamp_midi_device_name(payload.get("midi_input_device"))
    white_key_color = _clamp_color(payload.get("white_key_color"))
    white_key_pressed_color = _clamp_color(payload.get("white_key_pressed_color"))
    black_key_color = _clamp_color(payload.get("black_key_color"))
    black_key_pressed_color = _clamp_color(payload.get("black_key_pressed_color"))
    window_x = _clamp_optional_window_position(payload.get("window_x"))
    window_y = _clamp_optional_window_position(payload.get("window_y"))
    window_width = _clamp_optional_window_size(payload.get("window_width"))
    window_height = _clamp_optional_window_size(payload.get("window_height"))
    window_maximized = _clamp_bool(payload.get("window_maximized"), False)
    custom_keybinds = _load_custom_keybinds(payload)
    return AppSettings(
        mode=mode,
        instrument_id=instrument_id,
        volume=volume,
        velocity=velocity,
        show_stats=show_stats,
        controls_open=controls_open,
        transpose=transpose,
        pitch_shift_reset_v220=True,
        sustain_percent=sustain_percent,
        sustain_fade=sustain_fade,
        hold_space_for_sustain=hold_space_for_sustain,
        show_key_labels=show_key_labels,
        show_note_labels=show_note_labels,
        instrument_bank=instrument_bank,
        instrument_preset=instrument_preset,
        theme_mode=theme_mode,
        ui_scale=ui_scale,
        piano_style=piano_style,
        animation_speed=animation_speed,
        sheet_autosave=_clamp_bool(payload.get("sheet_autosave"), False),
        sheet_height=_clamp_int(payload.get("sheet_height"), 210, 96, 4096),
        sheet_delay=_clamp_int(payload.get("sheet_delay"), 3, 0, 30),
        sheet_speed=_clamp_int(payload.get("sheet_speed"), 20, 2, 100),
        sheet_text_size=_clamp_int(payload.get("sheet_text_size"), 100, 70, 200),
        midi_input_device=midi_input_device,
        audio_output_device_id=str(payload.get("audio_output_device_id") or "")[:512],
        audio_output_device_name=str(payload.get("audio_output_device_name") or "")[:256],
        white_key_color=white_key_color,
        white_key_pressed_color=white_key_pressed_color,
        black_key_color=black_key_color,
        black_key_pressed_color=black_key_pressed_color,
        window_x=window_x,
        window_y=window_y,
        window_width=window_width,
        window_height=window_height,
        window_maximized=window_maximized,
        custom_keybinds=custom_keybinds,
    )


def save_settings(settings: AppSettings, path: Path | None = None) -> None:
    payload = {
        "mode": _clamp_mode(settings.mode),
        "instrument_id": str(settings.instrument_id).strip(),
        "volume": _clamp_volume(settings.volume),
        "velocity": _clamp_velocity(settings.velocity),
        "show_stats": _clamp_bool(settings.show_stats, True),
        "controls_open": _clamp_bool(settings.controls_open, False),
        "transpose": _clamp_transpose(settings.transpose),
        "pitch_shift_reset_v220": True,
        "sustain_percent": _clamp_sustain_percent(settings.sustain_percent),
        "sustain_fade": _clamp_sustain_fade(settings.sustain_fade),
        "hold_space_for_sustain": _clamp_bool(settings.hold_space_for_sustain, False),
        "show_key_labels": _clamp_bool(settings.show_key_labels, True),
        "show_note_labels": _clamp_bool(settings.show_note_labels, False),
        "instrument_bank": _clamp_int(settings.instrument_bank, 0, INSTRUMENT_BANK_MIN, INSTRUMENT_BANK_MAX),
        "instrument_preset": _clamp_int(
            settings.instrument_preset,
            0,
            INSTRUMENT_PRESET_MIN,
            INSTRUMENT_PRESET_MAX,
        ),
        "theme_mode": _clamp_theme_mode(settings.theme_mode),
        "ui_scale": normalize_ui_scale(settings.ui_scale),
        "piano_style": normalize_piano_style(settings.piano_style),
        "animation_speed": _clamp_animation_speed(settings.animation_speed),
        "sheet_autosave": settings.sheet_autosave,
        "sheet_height": settings.sheet_height,
        "sheet_delay": settings.sheet_delay,
        "sheet_speed": settings.sheet_speed,
        "sheet_text_size": settings.sheet_text_size,
        "midi_input_device": _clamp_midi_device_name(settings.midi_input_device),
        "audio_output_device_id": str(settings.audio_output_device_id or "")[:512],
        "audio_output_device_name": str(settings.audio_output_device_name or "")[:256],
        "white_key_color": _clamp_color(settings.white_key_color),
        "white_key_pressed_color": _clamp_color(settings.white_key_pressed_color),
        "black_key_color": _clamp_color(settings.black_key_color),
        "black_key_pressed_color": _clamp_color(settings.black_key_pressed_color),
        "window_x": _clamp_optional_window_position(settings.window_x),
        "window_y": _clamp_optional_window_position(settings.window_y),
        "window_width": _clamp_optional_window_size(settings.window_width),
        "window_height": _clamp_optional_window_size(settings.window_height),
        "window_maximized": _clamp_bool(settings.window_maximized, False),
        "keybind_schema_version": KEYBIND_SCHEMA_VERSION,
        "custom_keybinds": _clamp_custom_keybinds(settings.custom_keybinds),
    }
    raw = json.dumps(payload, indent=2)

    file_path = _settings_path(path)
    temp_path: Path | None = None
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=str(file_path.parent),
            prefix=f".{file_path.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temp_path = Path(handle.name)
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        _preserve_previous_settings(file_path)
        os.replace(temp_path, file_path)
    except Exception as exc:
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except Exception:
                pass
        raise SettingsSaveError(f"Could not save settings to '{file_path}': {exc}") from exc
