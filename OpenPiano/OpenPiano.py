"""
OpenPiano - Virtual Piano for Windows

Copyright 2026 Justagwas

This program is licensed under the GNU General Public License v3.0
See the LICENSE file in the project root for the full license text.

Original project:
https://justagwas.com/projects/openpiano
https://github.com/justagwas/openpiano

SPDX-License-Identifier: GPL-3.0-or-later
"""
from __future__ import annotations

import ctypes
import os
import signal
import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from openpiano.core.config import APP_NAME, SINGLE_INSTANCE_MUTEX
from openpiano.core.runtime_paths import icon_path_candidates


class SingleInstanceGuard:
    def __init__(self, mutex_name: str) -> None:
        self._mutex_name = str(mutex_name or "").strip() or "OpenPianoMutex"
        self._handle = None

    def acquire(self) -> bool:
        if os.name != "nt":
            return True
        try:
            kernel32 = ctypes.windll.kernel32
            kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
            kernel32.CreateMutexW.restype = ctypes.c_void_p
            handle = kernel32.CreateMutexW(None, 0, self._mutex_name)
            if not handle:
                return False
            error_already_exists = 183
            if kernel32.GetLastError() == error_already_exists:
                kernel32.CloseHandle(handle)
                return False
            self._handle = handle
            return True
        except Exception:
            return True

    def release(self) -> None:
        if os.name != "nt":
            return
        if self._handle is None:
            return
        try:
            ctypes.windll.kernel32.CloseHandle(self._handle)
        except Exception:
            pass      
        self._handle = None


def _resolve_icon_path() -> Path | None:
    candidates = icon_path_candidates(extra_dirs=[Path(__file__).resolve().parent])
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def _self_check() -> int:
    """Headless dependency check for CI: `OpenPiano --self-check`.

    Imports every third-party module the app loads dynamically at runtime
    (fluidsynth, mido, rtmidi) so a packaging mistake that drops them
    from the frozen bundle fails the build instead of reaching users.
    Exit code 0 = all present, 1 = something missing. Results also go to
    the file named by OPENPIANO_SELF_CHECK_LOG when set (the windowed
    build has no console).
    """
    import importlib

    lines: list[str] = []
    ok = True

    def check(name: str, loader) -> None:
        nonlocal ok
        try:
            loader()
        except Exception as exc:  # noqa: BLE001 - report, don't crash
            ok = False
            lines.append(f"FAIL {name}: {type(exc).__name__}: {exc}")
        else:
            lines.append(f"OK {name}")

    def load_fluidsynth() -> None:
        from openpiano.core.fluidsynth_loader import (
            configure_dll_search_paths,
            ensure_fluidsynth_loaded,
        )

        configure_dll_search_paths()
        module, error = ensure_fluidsynth_loaded()
        if module is None:
            raise RuntimeError(f"fluidsynth unavailable: {error}")

    check("fluidsynth", load_fluidsynth)
    check("mido", lambda: importlib.import_module("mido"))
    check("mido.backends.rtmidi", lambda: importlib.import_module("mido.backends.rtmidi"))
    check("rtmidi", lambda: importlib.import_module("rtmidi"))
    # Sheets PDF viewer (upstream 2.1.0): PySide6.QtPdf must be bundled.
    check("PySide6.QtPdf", lambda: importlib.import_module("PySide6.QtPdf"))
    check("PySide6.QtPdfWidgets", lambda: importlib.import_module("PySide6.QtPdfWidgets"))

    report = "\n".join(lines)
    log_path = os.environ.get("OPENPIANO_SELF_CHECK_LOG", "").strip()
    if log_path:
        try:
            Path(log_path).write_text(report + "\n", encoding="utf-8")
        except OSError:
            pass
    try:
        print(report)
    except Exception:
        pass
    return 0 if ok else 1


def main() -> int:
    if "--self-check" in sys.argv[1:]:
        return _self_check()
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(APP_NAME)
    signal.signal(signal.SIGINT, lambda _signum, _frame: app.exit(130))
    icon_path = _resolve_icon_path()
    if icon_path is not None:
        app.setWindowIcon(QIcon(str(icon_path)))
    instance_guard = SingleInstanceGuard(SINGLE_INSTANCE_MUTEX)
    if not instance_guard.acquire():
        from openpiano.core.settings_store import load_settings
        from openpiano.core.theme import get_theme
        from openpiano.ui.modal_utils import apply_dialog_button_cursors, message_box_stylesheet

        settings = load_settings()
        dialog = QMessageBox()
        dialog.setOption(QMessageBox.DontUseNativeDialog, True)
        dialog.setWindowTitle(APP_NAME)
        dialog.setIcon(QMessageBox.Information)
        dialog.setText("OpenPiano is already running.")
        dialog.setStandardButtons(QMessageBox.Ok)
        dialog.setStyleSheet(message_box_stylesheet(get_theme(settings.theme_mode), settings.ui_scale))
        apply_dialog_button_cursors(dialog)
        dialog.exec()
        return 0

    controller = None
    splash = None
    try:
        from openpiano.ui.loading_splash import create_loading_splash
        splash = create_loading_splash(APP_NAME)
        splash.show()
        app.processEvents()
        from openpiano.app_controller import PianoAppController
        controller = PianoAppController(app, icon_path=icon_path, startup_status=splash.set_status)
        splash.close()
        controller.run()
        try:
            return app.exec()
        except KeyboardInterrupt:
            app.quit()
            return 130
    finally:
        if splash is not None:
            splash.close()
        if controller is not None:
            controller.shutdown()
            controller.wait_for_audio_shutdown()
        instance_guard.release()


if __name__ == "__main__":
    raise SystemExit(main())
