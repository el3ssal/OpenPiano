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


if __name__ == "__main__":
    unittest.main()
