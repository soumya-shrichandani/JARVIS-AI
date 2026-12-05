"""
JARVIS - Neural Chat Terminal & Tool Execution Deck
Sci-Fi terminal interface displaying conversational turns, syntax highlighting, and verified tool execution cards.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import html
import time
from typing import Callable, Dict, Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QTextCursor
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTextBrowser,
    QVBoxLayout, QWidget
)

from config import get_user_name
from core.action_registry import ToolExecutionResult
from core.llm_matrix import GLOBAL_LLM
from gui.theme_engine import get_current_theme


class ChatTerminal(QWidget):
    """Interactive conversational stream and command terminal."""

    message_submitted = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)

        # 1. Terminal Browser for Chat & Cards
        self.browser = QTextBrowser()
        self.browser.setOpenExternalLinks(True)
        self.browser.setFont(QFont("Consolas", 10))
        self.browser.setProperty("class", "glassCard")
        layout.addWidget(self.browser, stretch=1)

        # Welcome message
        self.append_system_banner(
            "J.A.R.V.I.S. Neural Interface Initialized.<br>"
            "Created by Soumya shrichandani. All autonomous systems operational."
        )

        # 2. Command Input Bar
        input_frame = QFrame()
        input_frame.setProperty("class", "glassCard")
        in_layout = QHBoxLayout(input_frame)
        in_layout.setContentsMargins(8, 6, 8, 6)
        in_layout.setSpacing(8)

        self.txt_input = QLineEdit()
        self.txt_input.setPlaceholderText("Enter command or vocalize instruction (e.g. 'Search for quantum computing advancements')...")
        self.txt_input.returnPressed.connect(self._on_send)
        in_layout.addWidget(self.txt_input, stretch=1)

        btn_send = QPushButton("⚡ Execute")
        btn_send.clicked.connect(self._on_send)
        in_layout.addWidget(btn_send)

        btn_clear = QPushButton("🗑️ Clear")
        btn_clear.clicked.connect(self.clear_chat)
        in_layout.addWidget(btn_clear)

        layout.addWidget(input_frame)

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def _on_send(self) -> None:
        text = self.txt_input.text().strip()
        if not text:
            return
        self.txt_input.clear()
        self.message_submitted.emit(text)

    def append_message(self, sender: str, text: str) -> None:
        """Appends formatted message bubble."""
        theme = get_current_theme()
        is_user = (sender.lower() == "user")
        name_tag = get_user_name().upper() if is_user else "J.A.R.V.I.S."
        color = theme["warning"] if is_user else theme["primary"]
        bg = "rgba(255, 183, 0, 0.08)" if is_user else "rgba(0, 243, 255, 0.08)"
        border = theme["warning"] if is_user else theme["border"]

        safe_text = html.escape(text).replace("\n", "<br>")

        block_html = f"""
        <div style="margin: 8px 0px; padding: 10px 14px; background-color: {bg}; border-left: 3px solid {border}; border-radius: 6px;">
            <div style="font-weight: bold; color: {color}; font-size: 11px; margin-bottom: 4px;">
                [{html.escape(name_tag)}] &bull; {time.strftime('%H:%M:%S')}
            </div>
            <div style="color: {theme['text_main']}; line-height: 1.45;">{safe_text}</div>
        </div>
        """
        self.browser.append(block_html)
        self.browser.moveCursor(QTextCursor.MoveOperation.End)

    def append_tool_card(self, tool_name: str, args: Dict, result: ToolExecutionResult) -> None:
        """Displays a structured execution badge card (Qt QTextBrowser table layout)."""
        theme = get_current_theme()
        status_map = {
            "done": (theme["success"], "VERIFIED DONE"),
            "unverified": (theme["warning"], "DISPATCHED"),
            "failed": (theme["danger"], "FAILED")
        }
        status_col, status_label = status_map.get(result.status.lower(), (theme["text_dim"], result.status.upper()))
        safe_msg = html.escape(result.message).replace("\n", "<br>")

        card_html = f"""
        <table width="100%" cellspacing="0" cellpadding="6" style="margin: 6px 0px; background-color: rgba(0,0,0,0.45); border: 1px solid {status_col}; border-radius: 6px;">
            <tr>
                <td style="font-size: 11px; font-weight: bold; color: {theme['text_dim']};">
                    TOOL: <span style="color: {theme['primary']};">{html.escape(tool_name)}</span>
                </td>
                <td align="right" style="font-size: 11px; font-weight: bold; color: {status_col};">
                    [{status_label}]
                </td>
            </tr>
            <tr>
                <td colspan="2" style="color: {theme['text_main']}; font-size: 12px; padding-top: 2px;">
                    {safe_msg}
                </td>
            </tr>
        </table>
        """
        self.browser.append(card_html)
        self.browser.moveCursor(QTextCursor.MoveOperation.End)

    def append_system_banner(self, text: str) -> None:
        theme = get_current_theme()
        banner_html = f"""
        <div style="margin: 10px 0px; padding: 8px; text-align: center; border-bottom: 1px dashed {theme['border']}; color: {theme['text_dim']}; font-size: 11px;">
            {text}
        </div>
        """
        self.browser.append(banner_html)

    def clear_chat(self) -> None:
        self.browser.clear()
        GLOBAL_LLM.clear_history()
        self.append_system_banner("Chat and conversation memory cleared. J.A.R.V.I.S. standing by.")
