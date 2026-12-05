"""
JARVIS - Settings & Provider Matrix Console
Interactive configuration deck for cognitive LLM engines, neural voices, audio hardware, and theme palettes.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

from typing import Callable, Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QComboBox, QDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QScrollArea, QSlider, QVBoxLayout, QWidget
)

from config import get_user_name, load_config, save_config, set_value
from core.audio_manager import GLOBAL_AUDIO_MANAGER
from core.voice_engine import GLOBAL_VOICE
from gui.theme_engine import THEMES, get_current_theme, set_active_theme


class SettingsDialog(QDialog):
    """Full settings and provider customization dialog."""

    theme_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JARVIS - Settings & Provider Matrix")
        self.setMinimumSize(680, 520)
        self._cfg = load_config()
        self._init_ui()

    def _init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 16, 18, 16)
        main_layout.setSpacing(14)

        # Title Header
        header = QLabel("⚙️ SYSTEM CONFIGURATION & PROVIDER MATRIX")
        header.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        main_layout.addWidget(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setProperty("class", "glassCard")

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setSpacing(14)

        # 0. User Profile & Personalization
        u_frame = QFrame()
        u_frame.setProperty("class", "glassCard")
        u_grid = QGridLayout(u_frame)
        u_grid.setContentsMargins(14, 12, 14, 12)
        u_grid.setVerticalSpacing(10)

        u_title = QLabel("0. User Profile & Personalization")
        u_title.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        u_grid.addWidget(u_title, 0, 0, 1, 2)

        u_grid.addWidget(QLabel("Your Name (How JARVIS addresses you):"), 1, 0)
        self.txt_user_name = QLineEdit(self._cfg.get("system", {}).get("user_name", "Tony Stark"))
        self.txt_user_name.setPlaceholderText("Enter your name (e.g. Tony Stark, Alex, Boss)...")
        u_grid.addWidget(self.txt_user_name, 1, 1)

        layout.addWidget(u_frame)

        # 1. Cognitive Provider Matrix
        p_frame = QFrame()
        p_frame.setProperty("class", "glassCard")
        p_grid = QGridLayout(p_frame)
        p_grid.setContentsMargins(14, 12, 14, 12)
        p_grid.setVerticalSpacing(10)

        p_title = QLabel("1. Cognitive Intelligence Engine (LLM)")
        p_title.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        p_grid.addWidget(p_title, 0, 0, 1, 2)

        p_grid.addWidget(QLabel("Active Provider:"), 1, 0)
        self.combo_llm = QComboBox()
        self.combo_llm.addItems(["gemini", "openai", "groq", "deepseek", "ollama", "lm_studio"])
        self.combo_llm.setCurrentText(self._cfg.get("providers", {}).get("llm_provider", "gemini"))
        p_grid.addWidget(self.combo_llm, 1, 1)

        p_grid.addWidget(QLabel("Gemini API Key:"), 2, 0)
        self.txt_gemini = QLineEdit(self._cfg.get("providers", {}).get("gemini_api_key", ""))
        self.txt_gemini.setEchoMode(QLineEdit.EchoMode.Password)
        p_grid.addWidget(self.txt_gemini, 2, 1)

        p_grid.addWidget(QLabel("OpenAI / Groq API Key:"), 3, 0)
        self.txt_openai = QLineEdit(self._cfg.get("providers", {}).get("openai_api_key", ""))
        self.txt_openai.setEchoMode(QLineEdit.EchoMode.Password)
        p_grid.addWidget(self.txt_openai, 3, 1)

        layout.addWidget(p_frame)

        # 2. Voice & Speech Synthesis
        v_frame = QFrame()
        v_frame.setProperty("class", "glassCard")
        v_grid = QGridLayout(v_frame)
        v_grid.setContentsMargins(14, 12, 14, 12)
        v_grid.setVerticalSpacing(10)

        v_title = QLabel("2. Vocal Acoustics & Speech Synthesis (TTS)")
        v_title.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        v_grid.addWidget(v_title, 0, 0, 1, 2)

        v_grid.addWidget(QLabel("TTS Provider:"), 1, 0)
        self.combo_tts = QComboBox()
        self.combo_tts.addItems(["edgetts", "pyttsx3"])
        self.combo_tts.setCurrentText(self._cfg.get("voice", {}).get("tts_provider", "edgetts"))
        v_grid.addWidget(self.combo_tts, 1, 1)

        v_grid.addWidget(QLabel("Neural Voice Model:"), 2, 0)
        self.combo_voice = QComboBox()
        current_v = self._cfg.get("voice", {}).get("edge_voice", "en-US-ChristopherNeural")
        for label, val in GLOBAL_VOICE.get_available_voices():
            self.combo_voice.addItem(label, val)
            if val == current_v:
                self.combo_voice.setCurrentText(label)
        v_grid.addWidget(self.combo_voice, 2, 1)

        btn_test_voice = QPushButton("🔊 Test Voice Synthesis")
        btn_test_voice.clicked.connect(self._test_voice)
        v_grid.addWidget(btn_test_voice, 3, 1)

        layout.addWidget(v_frame)

        # 3. Holographic Theme & Styling
        t_frame = QFrame()
        t_frame.setProperty("class", "glassCard")
        t_grid = QGridLayout(t_frame)
        t_grid.setContentsMargins(14, 12, 14, 12)

        t_title = QLabel("3. Holographic HUD Theme & Luminescence")
        t_title.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        t_grid.addWidget(t_title, 0, 0, 1, 2)

        t_grid.addWidget(QLabel("Color Preset:"), 1, 0)
        self.combo_theme = QComboBox()
        for k, v in THEMES.items():
            self.combo_theme.addItem(f"{v['name']}", k)
        # Select active
        cur_t = self._cfg.get("ui", {}).get("theme", "arc_cyan")
        idx = self.combo_theme.findData(cur_t)
        if idx >= 0:
            self.combo_theme.setCurrentIndex(idx)
        t_grid.addWidget(self.combo_theme, 1, 1)

        layout.addWidget(t_frame)

        scroll.setWidget(content)
        main_layout.addWidget(scroll, stretch=1)

        # Bottom Buttons
        btn_box = QHBoxLayout()

        btn_shortcut = QPushButton("📌 Create Desktop Shortcut")
        btn_shortcut.setStyleSheet("background: rgba(0, 243, 255, 0.15); border: 1px solid #00f3ff; color: #00f3ff; padding: 6px 14px; border-radius: 6px; font-weight: bold;")
        btn_shortcut.clicked.connect(self._create_shortcut)
        btn_box.addWidget(btn_shortcut)

        btn_box.addStretch()

        btn_save = QPushButton("💾 Save & Apply Changes")
        btn_save.clicked.connect(self._save_settings)
        btn_box.addWidget(btn_save)

        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(self.reject)
        btn_box.addWidget(btn_cancel)

        main_layout.addLayout(btn_box)

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def _create_shortcut(self) -> None:
        from create_shortcut import create_desktop_shortcut
        ok, msg = create_desktop_shortcut()
        name = self.txt_user_name.text().strip() or get_user_name()
        if ok:
            QMessageBox.information(
                self,
                "Desktop Shortcut Created",
                f"{msg}\n\nYou can now launch JARVIS directly from your desktop like any native app, {name}!"
            )
        else:
            QMessageBox.warning(self, "Shortcut Failed", f"Could not create shortcut: {msg}")

    def _test_voice(self) -> None:
        provider = self.combo_tts.currentText()
        selected_voice = self.combo_voice.currentData()
        name = self.txt_user_name.text().strip() or get_user_name()
        GLOBAL_VOICE.set_provider(provider)
        if selected_voice:
            GLOBAL_VOICE.set_voice(selected_voice)
        GLOBAL_VOICE.speak(f"Hey {name}, acoustic voice synthesis is verified and ready.", priority=True)

    def _save_settings(self) -> None:
        cfg = load_config()

        # Update User Profile
        user_name = self.txt_user_name.text().strip()
        if user_name:
            cfg.setdefault("system", {})["user_name"] = user_name

        # Update LLM
        cfg.setdefault("providers", {})["llm_provider"] = self.combo_llm.currentText()
        cfg["providers"]["gemini_api_key"] = self.txt_gemini.text().strip()
        cfg["providers"]["openai_api_key"] = self.txt_openai.text().strip()

        # Update TTS & Voice
        tts_prov = self.combo_tts.currentText()
        selected_voice = self.combo_voice.currentData()
        cfg.setdefault("voice", {})["tts_provider"] = tts_prov
        if selected_voice:
            cfg["voice"]["edge_voice"] = selected_voice
            GLOBAL_VOICE.set_voice(selected_voice)
        GLOBAL_VOICE.set_provider(tts_prov)

        # Update Theme
        theme_key = self.combo_theme.currentData()
        cfg.setdefault("ui", {})["theme"] = theme_key
        set_active_theme(theme_key)

        save_config(cfg)
        self.theme_changed.emit(theme_key)
        self.accept()
