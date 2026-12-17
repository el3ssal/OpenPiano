"""Regression tests: footer buttons visible, sliders jump on track click.

Ahmed testing 2.2.0 on Windows (17 Dec 2026) could not find the Sheets
(book) footer button, and asked for sliders that move when the track is
clicked, not only when the knob is dragged.
"""
from __future__ import annotations

import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

try:
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtGui import QMouseEvent
    from PySide6.QtWidgets import QApplication
except Exception:  # pragma: no cover - Qt unavailable in pure-logic envs
    QApplication = None


@unittest.skipIf(QApplication is None, "PySide6 unavailable")
class FooterAndSliderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def test_all_footer_buttons_visible_with_icons(self) -> None:
        from openpiano.core.theme import get_theme
        from openpiano.ui.main_window import MainWindow

        window = MainWindow(theme=get_theme("dark"))
        window.resize(1100, 700)
        window.show()
        self.app.processEvents()
        try:
            for name in (
                "theme_toggle_button",
                "pin_toggle_button",
                "settings_toggle_button",
                "controls_toggle_button",
                "stats_toggle_button",
                "sheets_button",
                "website_button",
                "tutorial_button",
            ):
                button = getattr(window, name)
                self.assertTrue(button.isVisible(), f"{name} not visible")
                self.assertGreater(button.width(), 0, f"{name} zero width")
                if name != "tutorial_button":
                    self.assertFalse(button.icon().isNull(), f"{name} has no icon")
        finally:
            window.close()

    def test_slider_track_click_jumps(self) -> None:
        from openpiano.ui.panel_sections import ClickJumpSlider

        slider = ClickJumpSlider(Qt.Horizontal)
        slider.setRange(0, 100)
        slider.setValue(0)
        slider.resize(400, 30)
        slider.show()
        self.app.processEvents()
        try:
            pos = QPoint(360, 15)
            event = QMouseEvent(
                QMouseEvent.MouseButtonPress,
                pos,
                Qt.LeftButton,
                Qt.LeftButton,
                Qt.NoModifier,
            )
            slider.mousePressEvent(event)
            self.assertGreater(slider.value(), 75)
        finally:
            slider.close()


    def test_steinway_single_status_line_no_overlap(self) -> None:
        from openpiano.core.theme import get_theme
        from openpiano.ui.main_window import MainWindow

        window = MainWindow(theme=get_theme("dark"))
        window.resize(900, 700)
        window.show()
        window.settings_panel.show()
        window._select_settings_page(3)
        # Installed + explicit status (the exact state Ahmed saw).
        window.set_piano_download_state(
            available=True, installed=True,
            status="Select Steinway D-274 Hi-Fi in the Instrument list.")
        self.app.processEvents()
        try:
            # Duplicate installed label is gone: one status widget only.
            self.assertFalse(hasattr(window, "piano_installed_label"))
            label = window.piano_download_status_label
            self.assertTrue(label.isVisible())
            self.assertEqual(
                label.text(),
                "Select Steinway D-274 Hi-Fi in the Instrument list.")
            for other in (window.piano_download_button,
                          window.reset_defaults_button):
                self.assertFalse(
                    label.geometry().intersects(other.geometry()),
                    f"status {label.geometry()} overlaps {other.geometry()}")
            # Real width, not a one-word-per-line narrow cell.
            self.assertGreater(label.width(), 200)
        finally:
            window.close()

    def test_interface_size_not_auto_shrunk_to_fit(self) -> None:
        from openpiano.core.theme import get_theme
        from openpiano.ui.main_window import MainWindow

        window = MainWindow(theme=get_theme("dark"))
        window.resize(1100, 700)
        window.show()
        self.app.processEvents()
        try:
            window.set_ui_scale(1.5)
            self.app.processEvents()
            window.refresh_fixed_size()
            self.app.processEvents()
            self.assertAlmostEqual(window._ui_scale, 1.5, places=2)
            self.assertEqual(window.ui_scale_value.text(), "150%")
        finally:
            window.close()


    def test_native_window_controls_present(self) -> None:
        from openpiano.core.theme import get_theme
        from openpiano.ui.main_window import MainWindow

        window = MainWindow(theme=get_theme("dark"))
        window.show()
        self.app.processEvents()
        try:
            flags = window.windowFlags()
            self.assertFalse(flags & Qt.FramelessWindowHint)
            for hint in (Qt.WindowTitleHint, Qt.WindowSystemMenuHint,
                         Qt.WindowMinimizeButtonHint,
                         Qt.WindowMaximizeButtonHint, Qt.WindowCloseButtonHint):
                self.assertTrue(flags & hint, f"missing {hint}")
        finally:
            window.close()

    def test_audio_loading_state_is_clear(self) -> None:
        from openpiano.core.theme import get_theme
        from openpiano.ui.main_window import MainWindow

        window = MainWindow(theme=get_theme("dark"))
        window.show()
        self.app.processEvents()
        try:
            window.set_audio_loading("My Sound")
            self.assertIn("Loading", window.instrument_label.text())
            self.assertFalse(window.instrument_combo.isEnabled())
            window.set_audio_loading("")
            self.assertEqual(window.instrument_label.text(), "Instrument")
            self.assertTrue(window.instrument_combo.isEnabled())
        finally:
            window.close()


if __name__ == "__main__":
    unittest.main()
