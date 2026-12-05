"""
JARVIS - Acoustic Waveform & Oscilloscope Visualizer
Real-time dynamic dual-channel neon soundwave oscilloscope with spectrum equalizer bars.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import math
import random
import time
from typing import List

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import (
    QBrush, QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
)
from PyQt6.QtWidgets import QWidget

from gui.theme_engine import get_current_theme


class AudioVisualizer(QWidget):
    """Futuristic neon oscilloscope and frequency spectrum equalizer."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(80)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, False)

        self._level = 0.0
        self._target_level = 0.0
        self._phase = 0.0
        self._bars_count = 32
        self._bar_heights = [0.0] * self._bars_count

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._animate)
        self._timer.start(25)  # 40 FPS

    def set_level(self, level: float) -> None:
        """Sets target audio amplitude (0.0 to 1.0)."""
        self._target_level = max(0.0, min(1.0, level))

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def _animate(self) -> None:
        self._phase += 0.08
        self._level += (self._target_level - self._level) * 0.3

        # Update spectrum bars with decay physics
        for i in range(self._bars_count):
            target_h = self._level * (0.4 + 0.6 * math.sin(self._phase + i * 0.35)**2)
            # Add slight ambient motion even on silence
            ambient = 0.04 * math.sin(self._phase * 0.7 + i * 0.2)**2
            val = max(ambient, target_h)
            self._bar_heights[i] += (val - self._bar_heights[i]) * 0.25

        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        theme = get_current_theme()
        p_col = QColor(theme["primary"])
        s_col = QColor(theme["secondary"])

        w = float(self.width())
        h = float(self.height())
        mid_y = h / 2.0

        # 1. Background gridlines
        grid_pen = QPen(QColor(s_col))
        grid_pen.setColor(QColor(theme["border_glow"]))
        grid_pen.setStyle(Qt.PenStyle.DotLine)
        grid_pen.setWidth(1)
        painter.setPen(grid_pen)
        painter.drawLine(QPointF(0, mid_y), QPointF(w, mid_y))

        # 2. Spectrum Bars in Background with Neon Peak Caps
        bar_w = (w - (self._bars_count * 3)) / max(1, self._bars_count)
        for i in range(self._bars_count):
            bh = self._bar_heights[i] * (h * 0.85)
            bx = i * (bar_w + 3) + 2
            by = mid_y - (bh / 2.0)

            bar_grad = QLinearGradient(bx, by, bx, by + bh)
            c1 = QColor(p_col)
            c1.setAlpha(185)
            c2 = QColor(s_col)
            c2.setAlpha(45)
            bar_grad.setColorAt(0.0, c1)
            bar_grad.setColorAt(1.0, c2)

            painter.setBrush(QBrush(bar_grad))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(QRectF(bx, by, bar_w, max(2.0, bh)), 2.0, 2.0)

            # Glowing peak dot
            peak_col = QColor("#ffffff")
            peak_col.setAlpha(190)
            painter.setBrush(QBrush(peak_col))
            painter.drawRoundedRect(QRectF(bx, by - 3.0, bar_w, 2.0), 1.0, 1.0)

        # 3. Oscilloscope Continuous Waveform Path
        wave_path = QPainterPath()
        points = 64
        dx = w / (points - 1)

        wave_path.moveTo(0, mid_y)
        for i in range(points):
            x = i * dx
            # Wave modulation: frequency combined with level
            amp = max(3.0, self._level * (h * 0.38))
            y_offset = amp * math.sin(self._phase * 2.5 + i * 0.35) * math.cos(i * 0.1)
            wave_path.lineTo(x, mid_y + y_offset)

        # Outer Neon Glow line
        glow_pen = QPen(p_col, 3.5)
        c_glow = QColor(p_col)
        c_glow.setAlpha(90)
        glow_pen.setColor(c_glow)
        painter.setPen(glow_pen)
        painter.drawPath(wave_path)

        # Sharp Inner Line
        sharp_pen = QPen(QColor("#ffffff"), 1.8)
        painter.setPen(sharp_pen)
        painter.drawPath(wave_path)
