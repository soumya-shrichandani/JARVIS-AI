"""
JARVIS - Central Tactical HUD Deck
Integrates the 3D Cyber Core, live audio oscilloscope, dynamic subtitles, and tactical quick-action dock.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

from typing import Callable, Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QVBoxLayout, QWidget
)

from gui.core_visualizer import CyberCore3D
from gui.audio_visualizer import AudioVisualizer
from gui.theme_engine import get_current_theme


class HudDeck(QWidget):
    """The central tactical command view for JARVIS."""

    action_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 12, 16, 12)
        main_layout.setSpacing(10)

        # 1. Top Telemetry Header
        header_frame = QFrame()
        header_frame.setProperty("class", "glassCard")
        h_layout = QHBoxLayout(header_frame)
        h_layout.setContentsMargins(14, 8, 14, 8)

        self.lbl_system = QLabel("JARVIS // AUTONOMOUS SYSTEM ONLINE")
        self.lbl_system.setFont(QFont("Consolas", 10, QFont.Weight.Bold))

        self.lbl_status = QLabel("[ STATUS: STANDBY ]")
        self.lbl_status.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        self.lbl_status.setAlignment(Qt.AlignmentFlag.AlignRight)

        h_layout.addWidget(self.lbl_system)
        h_layout.addStretch()
        h_layout.addWidget(self.lbl_status)
        main_layout.addWidget(header_frame)

        # 2. 3D Cyber Core Center Canvas
        self.reactor = CyberCore3D(self)
        self.reactor.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        main_layout.addWidget(self.reactor, stretch=5)

        # 3. Dynamic Subtitle / Speech Ticker
        sub_frame = QFrame()
        sub_frame.setProperty("class", "glassCard")
        sub_layout = QVBoxLayout(sub_frame)
        sub_layout.setContentsMargins(12, 6, 12, 6)

        self.lbl_subtitle = QLabel("Standing by for vocal command, Sir. Say 'Hey Jarvis' or choose an action below.")
        self.lbl_subtitle.setFont(QFont("Segoe UI", 11, QFont.Weight.DemiBold))
        self.lbl_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_subtitle.setWordWrap(True)
        sub_layout.addWidget(self.lbl_subtitle)
        main_layout.addWidget(sub_frame)

        # 4. Audio Waveform Oscilloscope
        self.visualizer = AudioVisualizer(self)
        self.visualizer.setFixedHeight(70)
        main_layout.addWidget(self.visualizer)

        # 5. Tactical Quick Action Dock
        dock_frame = QFrame()
        dock_frame.setProperty("class", "glassCard")
        d_layout = QHBoxLayout(dock_frame)
        d_layout.setContentsMargins(10, 8, 10, 8)
        d_layout.setSpacing(8)

        actions = [
            ("🎤 Listen Now", "listen"),
            ("🔇 Toggle Mute", "mute"),
            ("🖐️ Hand Gesture", "hand_gesture"),
            ("🛡️ Protection", "advanced_protection"),
            ("👁️ Scan Screen", "scan_screen"),
            ("📷 Optical Cam", "scan_camera"),
            ("📰 Briefing", "morning_briefing"),
            ("⚡ Diagnostics", "diagnostics"),
            ("↩️ Undo", "undo")
        ]

        for label, act_key in actions:
            btn = QPushButton(label)
            btn.clicked.connect(lambda checked, a=act_key: self.action_requested.emit(a))
            d_layout.addWidget(btn)

        main_layout.addWidget(dock_frame)

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def set_status_text(self, text: str) -> None:
        self.lbl_status.setText(f"[ STATUS: {text.upper()} ]")
        self.reactor.set_status_text(text)

    def set_subtitle(self, text: str) -> None:
        self.lbl_subtitle.setText(text)

    def set_audio_level(self, level: float) -> None:
        self.reactor.set_audio_level(level)
        self.visualizer.set_level(level)
