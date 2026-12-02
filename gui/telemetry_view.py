"""
JARVIS - Hardware Telemetry Matrix Deck
Real-time diagnostic cockpit featuring circular radial gauges and per-core processor monitors.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import math
from typing import Dict, List

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QBrush, QColor, QFont, QPainter, QPen
from PyQt6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QProgressBar, QScrollArea,
    QSizePolicy, QVBoxLayout, QWidget
)

from actions.system_telemetry import get_telemetry_snapshot
from gui.theme_engine import get_current_theme


class CircularGauge(QWidget):
    """Custom circular dial gauge rendering 0-100% metrics with neon sweep."""

    def __init__(self, title: str, unit: str = "%", parent=None):
        super().__init__(parent)
        self.title = title
        self.unit = unit
        self._value = 0.0
        self.setMinimumSize(120, 120)

    def set_value(self, val: float) -> None:
        self._value = max(0.0, min(100.0, val))
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        theme = get_current_theme()
        p_col = QColor(theme["primary"])
        b_col = QColor(theme["border_glow"])

        w = float(self.width())
        h = float(self.height())
        cx = w / 2.0
        cy = h / 2.0
        r = min(w, h) * 0.42

        # 1. Background Arc Track (240 degrees sweep)
        start_angle = 210 * 16
        span_total = -240 * 16

        pen_track = QPen(b_col, 7.0)
        pen_track.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen_track)
        painter.drawArc(QRectF(cx - r, cy - r, r * 2, r * 2), start_angle, span_total)

        # 2. Foreground Neon Value Arc
        span_val = int((-240 * 16) * (self._value / 100.0))
        pen_val = QPen(p_col, 7.5)
        pen_val.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen_val)
        painter.drawArc(QRectF(cx - r, cy - r, r * 2, r * 2), start_angle, span_val)

        # 3. Text Value Centered
        painter.setPen(QPen(QColor(theme["text_main"])))
        painter.setFont(QFont("Consolas", 14, QFont.Weight.Bold))
        painter.drawText(QRectF(0, cy - 14, w, 24), Qt.AlignmentFlag.AlignCenter, f"{int(self._value)}{self.unit}")

        # 4. Title Below Value
        painter.setPen(QPen(QColor(theme["text_dim"])))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.drawText(QRectF(0, cy + 12, w, 20), Qt.AlignmentFlag.AlignCenter, self.title)


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


class TelemetryView(QWidget):
    """Telemetry Dashboard with live CPU, RAM, GPU, and Storage telemetry."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

        # Telemetry refresh timer (1.5 seconds)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh_telemetry)
        self._timer.start(1500)

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(14)

        # Top Gauges Row
        gauges_frame = QFrame()
        gauges_frame.setProperty("class", "glassCard")
        g_layout = QHBoxLayout(gauges_frame)
        g_layout.setContentsMargins(14, 14, 14, 14)

        self.gauge_cpu = CircularGauge("CPU LOAD")
        self.gauge_ram = CircularGauge("RAM USAGE")
        self.gauge_disk = CircularGauge("DISK C:")
        self.gauge_gpu = CircularGauge("GPU LOAD")

        g_layout.addWidget(self.gauge_cpu)
        g_layout.addWidget(self.gauge_ram)
        g_layout.addWidget(self.gauge_disk)
        g_layout.addWidget(self.gauge_gpu)
        layout.addWidget(gauges_frame)

        # Telemetry Details Card
        details_frame = QFrame()
        details_frame.setProperty("class", "glassCard")
        d_layout = QVBoxLayout(details_frame)
        d_layout.setContentsMargins(16, 14, 16, 14)

        self.lbl_cpu_detail = QLabel("PROCESSOR: Initializing diagnostic probes...")
        self.lbl_cpu_detail.setFont(QFont("Consolas", 10))

        self.lbl_ram_detail = QLabel("MEMORY: Inquiring hardware address space...")
        self.lbl_ram_detail.setFont(QFont("Consolas", 10))

        self.lbl_gpu_detail = QLabel("GRAPHICS: NVIDIA / Integrated Pipeline")
        self.lbl_gpu_detail.setFont(QFont("Consolas", 10))

        self.lbl_power_detail = QLabel("POWER: Battery status nominal")
        self.lbl_power_detail.setFont(QFont("Consolas", 10))

        d_layout.addWidget(self.lbl_cpu_detail)
        d_layout.addWidget(self.lbl_ram_detail)
        d_layout.addWidget(self.lbl_gpu_detail)
        d_layout.addWidget(self.lbl_power_detail)

        layout.addWidget(details_frame, stretch=1)

    def _refresh_telemetry(self) -> None:
        snap = get_telemetry_snapshot()
        self.gauge_cpu.set_value(snap["cpu_percent"])
        self.gauge_ram.set_value(snap["ram_percent"])
        self.gauge_disk.set_value(snap["disk_percent"])
        self.gauge_gpu.set_value(snap["gpu"]["load"])

        cores_str = ", ".join([f"{c}%" for c in snap["cpu_cores"][:8]])
        self.lbl_cpu_detail.setText(f"PROCESSOR: {snap['cpu_count']} Logical Cores | Active: [{cores_str}]")
        self.lbl_ram_detail.setText(f"MEMORY: {snap['ram_used_gb']} GB used of {snap['ram_total_gb']} GB total ({snap['ram_percent']}%)")
        self.lbl_gpu_detail.setText(f"GRAPHICS: {snap['gpu']['name']} | Temp: {snap['gpu']['temp_c']}°C | Mem: {snap['gpu']['mem_percent']}%")
        bat = snap["battery"]
        state = "AC Power Connected" if bat["plugged"] else "On Battery Power"
        self.lbl_power_detail.setText(f"POWER: Battery at {bat['percent']}% ({state})")
