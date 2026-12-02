"""
JARVIS - 3D Holographic Cyber Core Canvas
High-framerate 60 FPS vector renderer with gyroscopic rotating rings and dynamic acoustic reactor pulsation.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import math
import random
import time
from typing import List, Tuple

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import (
    QBrush, QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen,
    QRadialGradient
)
from PyQt6.QtWidgets import QWidget

from gui.theme_engine import get_current_theme, get_qcolor


class Particle:
    def __init__(self, cx: float, cy: float, radius: float):
        self.angle = random.uniform(0, 2 * math.pi)
        self.speed = random.uniform(0.02, 0.06) * (1 if random.random() > 0.5 else -1)
        self.dist = radius * random.uniform(0.2, 0.95)
        self.size = random.uniform(1.5, 3.5)
        self.alpha = random.uniform(0.3, 0.9)


class CyberCore3D(QWidget):
    """Futuristic 3D gyroscopic Cyber Core canvas animated at 60 FPS."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(280, 280)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, False)

        self._phase_inner = 0.0
        self._phase_mid = 0.0
        self._phase_outer = 0.0
        self._audio_amplitude = 0.0
        self._target_amplitude = 0.0
        self._particles: List[Particle] = []
        self._status_text = "ARC CORE: ONLINE"

        # 60 FPS refresh timer
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._update_animation)
        self._timer.start(16)

    def set_audio_level(self, level: float) -> None:
        """Injects live 0.0 - 1.0 sound amplitude to expand core pulsation."""
        self._target_amplitude = max(0.0, min(1.0, level))

    def set_status_text(self, text: str) -> None:
        self._status_text = text

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def _update_animation(self) -> None:
        # Rotate gyro rings at varied velocities
        self._phase_inner += 0.035
        self._phase_mid -= 0.022
        self._phase_outer += 0.015

        # Smooth audio amplitude decay
        self._audio_amplitude += (self._target_amplitude - self._audio_amplitude) * 0.25

        # Spawn or update particles
        w = self.width()
        h = self.height()
        r = min(w, h) * 0.45
        if len(self._particles) < 40 and r > 10:
            self._particles.append(Particle(w / 2, h / 2, r))

        for p in self._particles:
            p.angle += p.speed
            p.alpha = 0.3 + 0.7 * abs(math.sin(p.angle * 2.0))

        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        theme = get_current_theme()
        primary_col = QColor(theme["primary"])
        secondary_col = QColor(theme["secondary"])

        w = self.width()
        h = self.height()
        cx = w / 2.0
        cy = h / 2.0
        radius = min(w, h) * 0.44

        # 1. Background radial energy field
        bg_grad = QRadialGradient(cx, cy, radius * 1.2)
        c_glow = QColor(primary_col)
        c_glow.setAlpha(int(25 + 60 * self._audio_amplitude))
        bg_grad.setColorAt(0.0, c_glow)
        bg_grad.setColorAt(0.7, QColor(0, 0, 0, 0))
        painter.setBrush(QBrush(bg_grad))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(cx, cy), radius * 1.2, radius * 1.2)

        # 2. Outer Static Telemetry Ring
        pen_outer = QPen(secondary_col, 2.0)
        painter.setPen(pen_outer)
        painter.drawEllipse(QPointF(cx, cy), radius, radius)

        # Compass tick marks
        tick_count = 60
        for i in range(tick_count):
            angle = (2 * math.pi / tick_count) * i
            is_major = (i % 5 == 0)
            inner_r = radius - (12 if is_major else 6)
            x1 = cx + radius * math.cos(angle)
            y1 = cy + radius * math.sin(angle)
            x2 = cx + inner_r * math.cos(angle)
            y2 = cy + inner_r * math.sin(angle)
            tick_col = QColor(primary_col if is_major else secondary_col)
            tick_col.setAlpha(180 if is_major else 80)
            painter.setPen(QPen(tick_col, 1.8 if is_major else 1.0))
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

        # 3. Rotating Gyroscopic Ring 1 (Tilted ellipse)
        r_mid = radius * 0.78
        painter.save()
        painter.translate(cx, cy)
        tilt1 = math.sin(self._phase_outer) * 0.35
        painter.rotate(math.degrees(self._phase_outer))
        painter.scale(1.0, 0.7 + tilt1)
        pen_ring1 = QPen(primary_col, 2.5)
        pen_ring1.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(pen_ring1)
        painter.drawEllipse(QPointF(0, 0), r_mid, r_mid)
        painter.restore()

        # 4. Rotating Gyroscopic Ring 2 (Counter-rotation)
        painter.save()
        painter.translate(cx, cy)
        tilt2 = math.cos(self._phase_mid) * 0.4
        painter.rotate(math.degrees(self._phase_mid))
        painter.scale(0.75 + tilt2, 1.0)
        pen_ring2 = QPen(QColor(theme["accent"]), 2.0)
        painter.setPen(pen_ring2)
        painter.drawEllipse(QPointF(0, 0), r_mid * 0.85, r_mid * 0.85)
        painter.restore()

        # 5. Segmented Magnetic Coils (10 arc blocks)
        coil_radius = radius * 0.52
        num_coils = 10
        coil_len = 0.45  # radians
        for c_idx in range(num_coils):
            base_angle = self._phase_inner + (2 * math.pi / num_coils) * c_idx
            coil_path = QPainterPath()
            r_in = coil_radius * 0.75
            r_out = coil_radius * 1.15

            # Arc segment points
            for a_step in (base_angle, base_angle + coil_len):
                px = cx + r_out * math.cos(a_step)
                py = cy + r_out * math.sin(a_step)
                if a_step == base_angle:
                    coil_path.moveTo(px, py)
                else:
                    coil_path.lineTo(px, py)

            for a_step in (base_angle + coil_len, base_angle):
                px = cx + r_in * math.cos(a_step)
                py = cy + r_in * math.sin(a_step)
                coil_path.lineTo(px, py)
            coil_path.closeSubpath()

            coil_color = QColor(primary_col)
            coil_color.setAlpha(120 + int(90 * math.sin(self._phase_inner * 3 + c_idx)))
            painter.setBrush(QBrush(coil_color))
            painter.setPen(QPen(primary_col, 1.2))
            painter.drawPath(coil_path)

        # 6. Orbiting Energy Particles
        for p in self._particles:
            px = cx + p.dist * math.cos(p.angle)
            py = cy + p.dist * math.sin(p.angle)
            p_col = QColor(primary_col)
            p_col.setAlpha(int(255 * p.alpha))
            painter.setBrush(QBrush(p_col))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(QPointF(px, py), p.size, p.size)

        # 7. Central Pulsating Plasma Core (Reactions to Audio)
        core_base_r = radius * 0.28
        core_r = core_base_r * (1.0 + 0.45 * self._audio_amplitude)

        core_grad = QRadialGradient(cx, cy, core_r)
        core_grad.setColorAt(0.0, QColor("#ffffff"))
        c_p = QColor(primary_col)
        c_p.setAlpha(240)
        core_grad.setColorAt(0.4, c_p)
        c_p2 = QColor(secondary_col)
        c_p2.setAlpha(100)
        core_grad.setColorAt(0.8, c_p2)
        core_grad.setColorAt(1.0, QColor(0, 0, 0, 0))

        painter.setBrush(QBrush(core_grad))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QPointF(cx, cy), core_r, core_r)

        # 8. Center Inscription & Watermark
        painter.setPen(QPen(QColor(theme["text_dim"])))
        font = QFont("Consolas", 8, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(QRectF(0, cy + radius * 0.82, w, 20), Qt.AlignmentFlag.AlignCenter, "JARVIS // AI CORE")
        painter.drawText(QRectF(0, cy + radius * 0.89, w, 20), Qt.AlignmentFlag.AlignCenter, "AUTONOMOUS SYSTEM")
