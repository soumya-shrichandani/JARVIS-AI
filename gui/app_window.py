"""
JARVIS - Main Tactical Application Window
Cyber-glassmorphic frameless container, cyber dock navigation, safety confirmation modal,
audio streaming, and seamless integration with the floating desktop AI bot companion.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import sys
from typing import Optional

from PyQt6.QtCore import QEvent, QPoint, Qt, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QCloseEvent, QColor, QFont, QIcon, QMouseEvent
from PyQt6.QtWidgets import (
    QApplication, QFrame, QHBoxLayout, QLabel, QMainWindow, QMessageBox,
    QPushButton, QStackedWidget, QVBoxLayout, QWidget
)

from config import get_user_name
from core.action_registry import GLOBAL_REGISTRY, ToolExecutionResult
from core.audio_manager import GLOBAL_AUDIO_MANAGER
from core.engine import GLOBAL_ENGINE
from core.safety_gate import GLOBAL_SAFETY_GATE
from core.stt_engine import GLOBAL_STT
from core.voice_engine import GLOBAL_VOICE
from core.wake_word import GLOBAL_WAKE
from gui.chat_terminal import ChatTerminal
from gui.floating_bot import FloatingBotWidget
from gui.hud_deck import HudDeck
from gui.memory_view import MemoryView
from gui.research_lab import ResearchLab
from gui.settings_dialog import SettingsDialog
from gui.telemetry_view import TelemetryView
from gui.theme_engine import (
    build_global_stylesheet, get_current_theme, set_active_theme
)


class MainWindow(QMainWindow):
    """The central Cyber-Holographic window of JARVIS."""

    # Thread-safe Qt signals
    sig_audio_level = pyqtSignal(float)
    sig_status = pyqtSignal(str)
    sig_subtitle = pyqtSignal(str)
    sig_chat_message = pyqtSignal(str, str)
    sig_tool_card = pyqtSignal(str, dict, object)
    sig_confirm_request = pyqtSignal(str, str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. — Autonomous System — By Soumya shrichandani")
        self.setMinimumSize(960, 680)
        self.resize(1120, 780)

        # Frameless window with custom cyber chrome
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)

        self._drag_pos = QPoint()

        # Floating Desktop Companion Bot
        self.floating_bot = FloatingBotWidget()

        self._init_ui()
        self._connect_signals()
        self._apply_theme()
        self.switch_view(0)

    def _init_ui(self) -> None:
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        root_layout = QVBoxLayout(central_widget)
        root_layout.setContentsMargins(2, 2, 2, 2)
        root_layout.setSpacing(0)

        # Outer border frame
        self.outer_frame = QFrame()
        self.outer_frame.setProperty("class", "glassCardGlow")
        frame_layout = QVBoxLayout(self.outer_frame)
        frame_layout.setContentsMargins(0, 0, 0, 0)
        frame_layout.setSpacing(0)

        # 1. Custom Cyber Titlebar
        self.titlebar = QFrame()
        self.titlebar.setFixedHeight(46)
        self.titlebar.setProperty("class", "glassCard")
        tb_layout = QHBoxLayout(self.titlebar)
        tb_layout.setContentsMargins(16, 0, 10, 0)

        lbl_logo = QLabel("◈ J.A.R.V.I.S.")
        lbl_logo.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        lbl_logo.setStyleSheet("color: #00f3ff; letter-spacing: 1px;")
        tb_layout.addWidget(lbl_logo)

        lbl_sub = QLabel("// STARK TACTICAL INTERFACE")
        lbl_sub.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        lbl_sub.setStyleSheet("color: #709aa8;")
        tb_layout.addWidget(lbl_sub)

        tb_layout.addStretch()

        # Floating Bot Toggle Button
        self.btn_bot = QPushButton("🤖 Desktop Bot")
        self.btn_bot.setStyleSheet("""
            QPushButton {
                background: rgba(0, 243, 255, 0.12);
                border: 1px solid #00f3ff;
                padding: 4px 10px;
                font-size: 11px;
            }
        """)
        self.btn_bot.clicked.connect(self._toggle_floating_bot)
        tb_layout.addWidget(self.btn_bot)

        # Window controls
        btn_min = QPushButton("―")
        btn_min.setFixedSize(32, 28)
        btn_min.clicked.connect(self._minimize_to_bot)
        tb_layout.addWidget(btn_min)

        btn_max = QPushButton("□")
        btn_max.setFixedSize(32, 28)
        btn_max.clicked.connect(self._toggle_maximize)
        tb_layout.addWidget(btn_max)

        btn_close = QPushButton("✕")
        btn_close.setFixedSize(32, 28)
        btn_close.setStyleSheet("QPushButton:hover { background-color: #ff0044; color: #fff; }")
        btn_close.clicked.connect(self.close)
        tb_layout.addWidget(btn_close)

        frame_layout.addWidget(self.titlebar)

        # 2. Cyber Navigation Dock
        nav_dock = QFrame()
        nav_dock.setFixedHeight(48)
        nav_dock.setProperty("class", "glassCard")
        nav_layout = QHBoxLayout(nav_dock)
        nav_layout.setContentsMargins(14, 4, 14, 4)
        nav_layout.setSpacing(10)

        self.btn_nav_hud = QPushButton("⚡ CORE HUD")
        self.btn_nav_chat = QPushButton("💬 AI TERMINAL")
        self.btn_nav_lab = QPushButton("🔬 RESEARCH LAB")
        self.btn_nav_telemetry = QPushButton("📊 TELEMETRY")
        self.btn_nav_memory = QPushButton("🧠 NEURAL MEMORY")
        self.btn_nav_settings = QPushButton("⚙️ SETTINGS")

        self.nav_buttons = [
            (self.btn_nav_hud, 0),
            (self.btn_nav_chat, 1),
            (self.btn_nav_lab, 2),
            (self.btn_nav_telemetry, 3),
            (self.btn_nav_memory, 4),
        ]

        for btn, idx in self.nav_buttons:
            btn.clicked.connect(lambda ch, i=idx: self.switch_view(i))
            nav_layout.addWidget(btn)

        nav_layout.addStretch()
        self.btn_nav_settings.clicked.connect(self._open_settings)
        nav_layout.addWidget(self.btn_nav_settings)

        frame_layout.addWidget(nav_dock)

        # 3. Stacked Content Views
        self.stack = QStackedWidget()
        self.view_hud = HudDeck(self)
        self.view_chat = ChatTerminal(self)
        self.view_lab = ResearchLab(self)
        self.view_telemetry = TelemetryView(self)
        self.view_memory = MemoryView(self)

        self.stack.addWidget(self.view_hud)        # Index 0
        self.stack.addWidget(self.view_chat)       # Index 1
        self.stack.addWidget(self.view_lab)        # Index 2
        self.stack.addWidget(self.view_telemetry)  # Index 3
        self.stack.addWidget(self.view_memory)     # Index 4

        frame_layout.addWidget(self.stack, stretch=1)

        # 4. Bottom Watermark Status Bar
        footer = QFrame()
        footer.setFixedHeight(28)
        f_layout = QHBoxLayout(footer)
        f_layout.setContentsMargins(16, 2, 16, 2)

        lbl_watermark = QLabel("JARVIS | Made by - Soumya shrichandani | All Rights Reserved")
        lbl_watermark.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
        lbl_watermark.setStyleSheet("color: #709aa8;")
        f_layout.addWidget(lbl_watermark)

        f_layout.addStretch()

        self.lbl_footer_status = QLabel("SYSTEM: ACTIVE // 31 AUTONOMOUS TOOLS LOADED")
        self.lbl_footer_status.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
        self.lbl_footer_status.setStyleSheet("color: #00f3ff;")
        f_layout.addWidget(self.lbl_footer_status)

        frame_layout.addWidget(footer)
        root_layout.addWidget(self.outer_frame)

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def _connect_signals(self) -> None:
        # Main UI Signals
        self.sig_audio_level.connect(self.view_hud.set_audio_level)
        self.sig_audio_level.connect(self.floating_bot.set_audio_level)
        self.sig_status.connect(self.view_hud.set_status_text)
        self.sig_status.connect(self.floating_bot.set_state)
        self.sig_subtitle.connect(self.view_hud.set_subtitle)
        self.sig_chat_message.connect(self.view_chat.append_message)
        self.sig_tool_card.connect(self.view_chat.append_tool_card)
        self.sig_confirm_request.connect(self._show_confirm_dialog)

        # Core Engine Callbacks
        GLOBAL_AUDIO_MANAGER.add_level_callback(self.sig_audio_level.emit)
        GLOBAL_VOICE.add_viseme_callback(self.sig_audio_level.emit)
        GLOBAL_ENGINE.add_status_callback(self.sig_status.emit)
        GLOBAL_ENGINE.add_message_callback(self.sig_chat_message.emit)
        GLOBAL_ENGINE.add_message_callback(self._relay_subtitle)
        GLOBAL_ENGINE.add_tool_callback(self.sig_tool_card.emit)

        # Floating Bot Integration
        self.floating_bot.restore_main_window_requested.connect(self._restore_from_bot)
        self.floating_bot.command_submitted.connect(self._handle_text_command)

        # Safety Gate registration
        GLOBAL_SAFETY_GATE.register_gui_callbacks(
            show_cb=self.sig_confirm_request.emit,
            hide_cb=lambda: None
        )

        # UI Actions
        self.view_hud.action_requested.connect(self._handle_tactical_action)
        self.view_chat.message_submitted.connect(self._handle_text_command)

    def switch_view(self, index: int) -> None:
        self.stack.setCurrentIndex(index)
        theme = get_current_theme()
        for btn, idx in self.nav_buttons:
            if idx == index:
                btn.setStyleSheet(
                    f"background-color: {theme['primary_dim']}; "
                    f"border: 1px solid {theme['primary']}; "
                    f"color: {theme['primary']}; font-weight: bold;"
                )
            else:
                btn.setStyleSheet("")

    def _toggle_maximize(self) -> None:
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

    def _toggle_floating_bot(self) -> None:
        if self.floating_bot.isVisible():
            self.floating_bot.hide()
            self.btn_bot.setText("🤖 Desktop Bot")
        else:
            self.floating_bot.show()
            self.btn_bot.setText("🤖 Hide Bot")

    def _minimize_to_bot(self) -> None:
        """Minimizes main command deck and displays floating assistant orb on screen."""
        self.showMinimized()
        self.floating_bot.show()

    def _restore_from_bot(self) -> None:
        """Restores main window from floating bot double-click."""
        self.showNormal()
        self.activateWindow()
        self.raise_()

    def changeEvent(self, event: QEvent) -> None:
        if event.type() == QEvent.Type.WindowStateChange:
            if self.isMinimized():
                # Ensure the floating desktop companion bot stays visible when minimized
                self.floating_bot.show()
                self.floating_bot.raise_()
        super().changeEvent(event)

    def closeEvent(self, event: QCloseEvent) -> None:
        try:
            self.floating_bot.close()
        except Exception:
            pass
        super().closeEvent(event)

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton and event.position().y() < 46:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if event.buttons() == Qt.MouseButton.LeftButton and not self._drag_pos.isNull():
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        self._drag_pos = QPoint()

    def _apply_theme(self) -> None:
        qss = build_global_stylesheet()
        self.setStyleSheet(qss)

    def _open_settings(self) -> None:
        dialog = SettingsDialog(self)
        dialog.theme_changed.connect(lambda _: self._apply_theme())
        dialog.exec()

    def _relay_subtitle(self, sender: str, text: str) -> None:
        prefix = f"{get_user_name()}: " if sender.lower() == "user" else "JARVIS: "
        preview = text.strip().replace("\n", " ")
        if len(preview) > 160:
            preview = preview[:157] + "..."
        self.sig_subtitle.emit(prefix + preview)

    def _handle_text_command(self, text: str) -> None:
        GLOBAL_ENGINE.process_command(text, source="terminal")

    def _handle_tactical_action(self, action_key: str) -> None:
        user = get_user_name()
        if action_key == "listen":
            GLOBAL_AUDIO_MANAGER.set_muted(False)
            GLOBAL_STT.set_muted(False)
            GLOBAL_STT.set_paused(False)
            GLOBAL_WAKE.wake("manual_button")
            GLOBAL_ENGINE.speak(f"Listening, {user}.")
            self.view_hud.set_status_text("LISTENING")
        elif action_key == "mute":
            new_mute = not GLOBAL_AUDIO_MANAGER.is_muted
            GLOBAL_AUDIO_MANAGER.set_muted(new_mute)
            GLOBAL_STT.set_muted(new_mute)
            msg = f"Microphone muted, {user}." if new_mute else "Microphone unmuted."
            GLOBAL_ENGINE.speak(msg)
            self.view_hud.set_status_text("MUTED" if new_mute else "LISTENING")
        elif action_key == "hand_gesture":
            GLOBAL_ENGINE.process_command("toggle hand gesture", source="action_dock")
        elif action_key == "scan_screen":
            GLOBAL_ENGINE.process_command("Capture and inspect the current desktop screen", source="action_dock")
        elif action_key == "scan_camera":
            GLOBAL_ENGINE.process_command("Take an optical webcam snapshot", source="action_dock")
        elif action_key == "morning_briefing":
            GLOBAL_ENGINE.process_command("Generate the executive morning briefing", source="action_dock")
        elif action_key == "diagnostics":
            GLOBAL_ENGINE.process_command("Run a comprehensive hardware diagnostic check", source="action_dock")
        elif action_key == "undo":
            from core.undo_system import GLOBAL_UNDO
            ok, msg = GLOBAL_UNDO.pop_and_undo()
            GLOBAL_ENGINE.speak(msg)

    def _show_confirm_dialog(self, title: str, details: str) -> None:
        res = QMessageBox.warning(
            self,
            title,
            f"{details}\n\nDo you authorize this critical operation, {get_user_name()}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        approved = (res == QMessageBox.StandardButton.Yes)
        GLOBAL_SAFETY_GATE.respond(approved)
