"""
JARVIS - Autonomous Research Lab Deck
Deep autonomous inquiry control station with live progress streaming and intelligence report rendering.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit, QProgressBar, QPushButton,
    QTextBrowser, QVBoxLayout, QWidget
)

from actions.deep_researcher import GLOBAL_RESEARCHER, REPORTS_DIR
from gui.theme_engine import get_current_theme


class ResearchLab(QWidget):
    """Deep Research mission interface."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(12)

        # 1. Mission Control Header Card
        ctrl_frame = QFrame()
        ctrl_frame.setProperty("class", "glassCard")
        c_layout = QHBoxLayout(ctrl_frame)
        c_layout.setContentsMargins(12, 10, 12, 10)
        c_layout.setSpacing(10)

        lbl_icon = QLabel("🔬")
        lbl_icon.setFont(QFont("Segoe UI", 16))
        c_layout.addWidget(lbl_icon)

        self.txt_topic = QLineEdit()
        self.txt_topic.setPlaceholderText("Enter topic to investigate (e.g. 'Advances in fusion energy 2026')...")
        c_layout.addWidget(self.txt_topic, stretch=1)

        self.btn_launch = QPushButton("🚀 Engage Research")
        self.btn_launch.clicked.connect(self._launch_research)
        c_layout.addWidget(self.btn_launch)

        layout.addWidget(ctrl_frame)

        # 2. Live Progress Card
        prog_frame = QFrame()
        prog_frame.setProperty("class", "glassCard")
        p_layout = QVBoxLayout(prog_frame)
        p_layout.setContentsMargins(12, 8, 12, 8)

        self.lbl_status = QLabel("RESEARCH LAB STATUS: IDLE // READY FOR MISSION INPUT")
        self.lbl_status.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        p_layout.addWidget(self.lbl_status)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        p_layout.addWidget(self.progress_bar)
        layout.addWidget(prog_frame)

        # 3. Report Display Deck
        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(True)
        self.browser.setFont(QFont("Segoe UI", 10))
        self.browser.setProperty("class", "glassCard")
        layout.addWidget(self.browser, stretch=1)

        # Initial display
        self._display_recent_reports()

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def _display_recent_reports(self) -> None:
        theme = get_current_theme()
        if not REPORTS_DIR.exists():
            REPORTS_DIR.mkdir(parents=True, exist_ok=True)

        reports = list(REPORTS_DIR.glob("*.md"))
        if reports:
            latest = max(reports, key=os.path.getmtime)
            content = latest.read_text(encoding="utf-8", errors="replace")
            self.browser.setMarkdown(content)
            self.lbl_status.setText(f"DISPLAYING REPORT: {latest.name}")
        else:
            self.browser.setHtml(
                f"<div style='text-align: center; color: {theme['text_dim']}; margin-top: 60px;'>"
                "<h3>No Intelligence Reports Found</h3>"
                "<p>Enter a research topic above to deploy autonomous web collectors and citation verifiers.</p>"
                "</div>"
            )

    def _launch_research(self) -> None:
        topic = self.txt_topic.text().strip()
        if not topic:
            return

        self.btn_launch.setEnabled(False)
        self.progress_bar.setValue(10)
        self.lbl_status.setText(f"ENGAGING AUTONOMOUS AGENT FOR: '{topic.upper()}'")

        def on_progress(status_text: str, percent: int):
            self.lbl_status.setText(status_text.upper())
            self.progress_bar.setValue(percent)
            if percent >= 100:
                self.btn_launch.setEnabled(True)
                self._display_recent_reports()

        GLOBAL_RESEARCHER.start_mission(topic, depth_queries=3, progress_cb=on_progress)
