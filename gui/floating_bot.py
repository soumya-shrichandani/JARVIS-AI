"""
JARVIS - Floating Desktop AI Companion Bot Widget
A sleek, draggable, always-on-top translucent holographic orb that stays on screen when the
main window is minimized, providing voice and quick command assistance without obstructing work.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import math
from typing import Callable, Optional

from PyQt6.QtCore import QPoint, QRectF, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import (
    QBrush, QColor, QFont, QLinearGradient, QMouseEvent, QPainter, QPainterPath,
    QPen, QRadialGradient
)
from PyQt6.QtWidgets import (
    QApplication, QFrame, QHBoxLayout, QLineEdit, QMenu, QPushButton,
    QVBoxLayout, QWidget
)

from gui.theme_engine import get_current_theme


class FloatingBotWidget(QWidget):
    """Movable on-top holographic orb companion for the desktop."""

    restore_main_window_requested = pyqtSignal()
    command_submitted = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JARVIS Assistant Orb")
        self.setFixedSize(140, 160)

        # Frameless, translucent, and stays on top of all windows
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self._drag_pos = QPoint()
        self._audio_level = 0.0
        self._target_level = 0.0
        self._phase = 0.0
        self._state = "ONLINE"  # "ONLINE", "LISTENING", "SPEAKING", "THINKING"
        self._input_visible = False

        # Position in bottom-right corner by default
        self._init_position()
        self._init_ui()

        # 60 FPS animation timer
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._animate)
        self._timer.start(16)

    def _init_position(self) -> None:
        screen = QApplication.primaryScreen()
        if screen:
            geom = screen.availableGeometry()
            # Position at bottom-right corner with 24px padding
            x = geom.width() - self.width() - 30
            y = geom.height() - self.height() - 40
            self.move(x, y)

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        # Top spacer for orb drawing area
        layout.addStretch(1)

        # Mini Input field (toggleable on click)
        self.mini_input = QLineEdit(self)
        self.mini_input.setPlaceholderText("Command...")
        self.mini_input.setStyleSheet("""
            QLineEdit {
                background: rgba(3, 10, 20, 0.92);
                border: 1px solid #00f3ff;
                border-radius: 12px;
                color: #e0f7fa;
                padding: 4px 10px;
                font-size: 11px;
                font-family: 'Segoe UI', sans-serif;
            }
        """)
        self.mini_input.returnPressed.connect(self._on_command_entered)
        self.mini_input.hide()
        layout.addWidget(self.mini_input)

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def set_audio_level(self, level: float) -> None:
        """Injects live audio amplitude (0.0 to 1.0) to pulse the orb."""
        self._target_level = max(0.0, min(1.0, level))

    def set_state(self, state: str) -> None:
        """Updates bot operational state."""
        self._state = state.upper()
        self.update()

    def _animate(self) -> None:
        self._phase += 0.045
        self._audio_level += (self._target_level - self._audio_level) * 0.25
        self.update()

    def _on_command_entered(self) -> None:
        cmd = self.mini_input.text().strip()
        if cmd:
            self.command_submitted.emit(cmd)
            self.mini_input.clear()
            self.mini_input.hide()
            self._input_visible = False

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
        elif event.button() == Qt.MouseButton.RightButton:
            self._show_context_menu(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if event.buttons() == Qt.MouseButton.LeftButton and not self._drag_pos.isNull():
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._drag_pos = QPoint()

    def mouseDoubleClickEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            # Double-click restores the main full command center
            self.restore_main_window_requested.emit()

    def _show_context_menu(self, global_pos: QPoint) -> None:
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: rgba(5, 16, 28, 0.95);
                color: #e0f7fa;
                border: 1px solid #00f3ff;
                border-radius: 6px;
                padding: 6px;
                font-size: 12px;
            }
            QMenu::item:selected {
                background-color: rgba(0, 243, 255, 0.25);
                color: #ffffff;
            }
        """)

        act_restore = menu.addAction("🖥️ Open Command Center")
        act_input = menu.addAction("💬 Quick Command Bar")
        act_gesture = menu.addAction("🖐️ Hand Gesture Workstation")
        act_sentinel = menu.addAction("🛡️ Advanced Protection (Sentinel)")
        act_shortcut = menu.addAction("📌 Create Desktop Shortcut")
        act_briefing = menu.addAction("📰 Executive Briefing")
        act_diag = menu.addAction("⚡ Diagnostics")
        act_screenshot = menu.addAction("📸 Capture Screenshot")
        act_hide = menu.addAction("✕ Hide to Tray")

        action = menu.exec(global_pos)
        if action == act_restore:
            self.restore_main_window_requested.emit()
        elif action == act_input:
            self._input_visible = not self._input_visible
            self.mini_input.setVisible(self._input_visible)
            if self._input_visible:
                self.mini_input.setFocus()
        elif action == act_gesture:
            self.command_submitted.emit("activate hand gesture")
        elif action == act_sentinel:
            self.command_submitted.emit("start advanced protection")
        elif action == act_shortcut:
            self.command_submitted.emit("create desktop shortcut")
        elif action == act_briefing:
            self.command_submitted.emit("morning briefing")
        elif action == act_diag:
            self.command_submitted.emit("diagnostics")
        elif action == act_screenshot:
            self.command_submitted.emit("take screenshot")
        elif action == act_hide:
            self.hide()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        theme = get_current_theme()
        p_col = QColor(theme["primary"])
        s_col = QColor(theme["secondary"])

        w = float(self.width())
        h = float(self.height())
        cx = w / 2.0
        cy = 55.0  # Center of orb in upper half
        base_radius = 42.0

        # Outer pulsing acoustic halo
        halo_r = base_radius * (1.1 + 0.35 * self._audio_level)
        halo_grad = QRadialGradient(cx, cy, halo_r)
        c_glow = QColor(p_col)
        c_glow.setAlpha(int(30 + 80 * self._audio_level))
        halo_grad.setColorAt(0.0, c_glow)
        halo_grad.setColorAt(0.75, QColor(0, 0, 0, 0))
        painter.setBrush(QBrush(halo_grad))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(cx - halo_r, cy - halo_r, halo_r * 2, halo_r * 2))

        # Outer rotating gyro ring
        painter.save()
        painter.translate(cx, cy)
        painter.rotate(math.degrees(self._phase))
        pen_ring = QPen(p_col, 2.0)
        pen_ring.setStyle(Qt.PenStyle.DashLine)
        painter.setPen(pen_ring)
        painter.drawEllipse(QRectF(-base_radius, -base_radius, base_radius * 2, base_radius * 2))
        painter.restore()

        # Counter-rotating inner ring
        painter.save()
        painter.translate(cx, cy)
        painter.rotate(math.degrees(-self._phase * 1.5))
        painter.scale(0.8, 1.0)
        pen_inner = QPen(s_col, 1.6)
        painter.setPen(pen_inner)
        r_in = base_radius * 0.72
        painter.drawEllipse(QRectF(-r_in, -r_in, r_in * 2, r_in * 2))
        painter.restore()

        # Central Glowing Plasma Core
        core_r = base_radius * (0.35 + 0.3 * self._audio_level)
        core_grad = QRadialGradient(cx, cy, core_r)
        core_grad.setColorAt(0.0, QColor("#ffffff"))
        c1 = QColor(p_col)
        c1.setAlpha(240)
        core_grad.setColorAt(0.5, c1)
        core_grad.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.setBrush(QBrush(core_grad))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(QRectF(cx - core_r, cy - core_r, core_r * 2, core_r * 2))

        # Bottom Subtitle Label: JARVIS
        painter.setPen(QPen(QColor(theme["primary"])))
        font = QFont("Consolas", 9, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(QRectF(0, cy + base_radius + 6, w, 16), Qt.AlignmentFlag.AlignCenter, "J.A.R.V.I.S.")

        # Status badge below name
        state_col = QColor(theme["success"] if self._state == "ONLINE" else theme["warning"])
        painter.setPen(QPen(state_col))
        font_s = QFont("Segoe UI", 7, QFont.Weight.Bold)
        painter.setFont(font_s)
        painter.drawText(QRectF(0, cy + base_radius + 22, w, 14), Qt.AlignmentFlag.AlignCenter, f"● {self._state}")
