from __future__ import annotations

from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QSlider, QStyle, QStyleOptionSlider, QWidget


class ClickJumpSlider(QSlider):
    """Slider where clicking anywhere on the track jumps to that value.

    Qt's default only pages toward the click; beginners expect the knob to
    move to where they clicked (Ahmed, 17 Dec 2026). Dragging still works
    because the press is forwarded after the jump.
    """

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.LeftButton and self.orientation() == Qt.Horizontal:
            option = QStyleOptionSlider()
            self.initStyleOption(option)
            groove = self.style().subControlRect(
                QStyle.CC_Slider, option, QStyle.SC_SliderGroove, self
            )
            handle = self.style().subControlRect(
                QStyle.CC_Slider, option, QStyle.SC_SliderHandle, self
            )
            if groove.isValid() and not handle.contains(event.position().toPoint()):
                span = max(1, groove.width() - handle.width())
                offset = event.position().x() - groove.x() - handle.width() / 2
                ratio = min(1.0, max(0.0, offset / span))
                if self.invertedAppearance():
                    ratio = 1.0 - ratio
                value = round(self.minimum() + ratio * (self.maximum() - self.minimum()))
                self.setValue(value)
        super().mousePressEvent(event)


def add_settings_field(grid: QGridLayout, row: int, column: int, title: str, *controls: QWidget) -> None:
    label = QLabel(title, grid.parentWidget())
    label.setObjectName("settingLabel")
    label.setBuddy(controls[0])
    grid.addWidget(label, row, column, Qt.AlignLeft | Qt.AlignBottom)
    if len(controls) == 1:
        grid.addWidget(controls[0], row + 1, column, Qt.AlignLeft | Qt.AlignVCenter)
    else:
        group = QHBoxLayout()
        for control in controls:
            group.addWidget(control)
        group.addStretch()
        grid.addLayout(group, row + 1, column)


def add_labeled_slider_row(
    parent: QWidget,
    section_layout: QGridLayout,
    *,
    row: int,
    column: int,
    label_text: str,
    slider_object_name: str,
    slider_range: tuple[int, int],
    slider_value: int,
    value_text: str,
    on_value_changed: Callable[[int], None],
    label_above: bool = False,
) -> tuple[QSlider, QLabel]:
    label = QLabel(label_text, parent)
    label.setObjectName("settingLabel")
    slider = ClickJumpSlider(Qt.Horizontal, parent)
    slider.setObjectName(slider_object_name)
    slider.setRange(int(slider_range[0]), int(slider_range[1]))
    slider.setValue(int(slider_value))
    slider.setToolTip(f"{label_text}: click anywhere on the bar, or drag the knob")
    slider.valueChanged.connect(on_value_changed)
    value_label = QLabel(value_text, parent)
    value_label.setObjectName("settingValue")
    label.setBuddy(slider)
    slider.setAccessibleName(label_text)
    fields = QHBoxLayout()
    fields.addWidget(slider, 1)
    fields.addWidget(value_label)
    fields.addStretch()
    if label_above:
        section_layout.addWidget(label, row, column, Qt.AlignLeft | Qt.AlignBottom)
        section_layout.addLayout(fields, row + 1, column)
    else:
        section_layout.addWidget(label, row, column)
        section_layout.addLayout(fields, row, column + 1)
    return slider, value_label
