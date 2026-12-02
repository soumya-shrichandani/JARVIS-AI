"""
JARVIS - Neural Memory Matrix Inspector
Interactive memory console for auditing remembered user facts, preferences, and long-term knowledge.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import time
from typing import Dict, List

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget
)

from core.memory_matrix import GLOBAL_MEMORY
from gui.theme_engine import get_current_theme


class MemoryView(QWidget):
    """Memory Matrix viewer and fact manager."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(12)

        # 1. Fact Addition Header
        add_frame = QFrame()
        add_frame.setProperty("class", "glassCard")
        a_layout = QHBoxLayout(add_frame)
        a_layout.setContentsMargins(12, 8, 12, 8)
        a_layout.setSpacing(10)

        lbl_icon = QLabel("🧠")
        lbl_icon.setFont(QFont("Segoe UI", 16))
        a_layout.addWidget(lbl_icon)

        self.txt_fact = QLineEdit()
        self.txt_fact.setPlaceholderText("Teach JARVIS a new personal fact (e.g. 'Prefers dark mode and Python 3.13')...")
        a_layout.addWidget(self.txt_fact, stretch=1)

        btn_add = QPushButton("💾 Store Fact")
        btn_add.clicked.connect(self._add_fact)
        a_layout.addWidget(btn_add)

        layout.addWidget(add_frame)

        # 2. Search Bar
        search_frame = QFrame()
        search_frame.setProperty("class", "glassCard")
        s_layout = QHBoxLayout(search_frame)
        s_layout.setContentsMargins(12, 6, 12, 6)

        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Filter memory facts by keyword...")
        self.txt_search.textChanged.connect(self._filter_facts)
        s_layout.addWidget(self.txt_search)

        btn_refresh = QPushButton("🔄 Refresh")
        btn_refresh.clicked.connect(self.reload_facts)
        s_layout.addWidget(btn_refresh)

        layout.addWidget(search_frame)

        # 3. Facts Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Category", "Fact / Knowledge Description", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.setProperty("class", "glassCard")
        layout.addWidget(self.table, stretch=1)

        self.reload_facts()

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def reload_facts(self) -> None:
        """Populates memory table from global memory matrix."""
        facts = GLOBAL_MEMORY.get_all_facts()
        self.table.setRowCount(len(facts))

        for row, item in enumerate(facts):
            f_id = item.get("id", row + 1)
            cat = item.get("category", "general")
            fact_str = item.get("fact", "")

            item_id = QTableWidgetItem(str(f_id))
            item_id.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_cat = QTableWidgetItem(cat.upper())
            item_fact = QTableWidgetItem(fact_str)

            self.table.setItem(row, 0, item_id)
            self.table.setItem(row, 1, item_cat)
            self.table.setItem(row, 2, item_fact)

            # Delete button
            btn_del = QPushButton("Delete")
            btn_del.setStyleSheet("padding: 2px 6px; font-size: 11px;")
            btn_del.clicked.connect(lambda ch, fid=f_id: self._delete_fact(fid))
            self.table.setCellWidget(row, 3, btn_del)

    def _add_fact(self) -> None:
        text = self.txt_fact.text().strip()
        if not text:
            return
        GLOBAL_MEMORY.add_fact(text, category="user_custom")
        self.txt_fact.clear()
        self.reload_facts()

    def _delete_fact(self, fact_id: int) -> None:
        GLOBAL_MEMORY.delete_fact(fact_id)
        self.reload_facts()

    def _filter_facts(self, query: str) -> None:
        q = query.lower()
        for row in range(self.table.rowCount()):
            fact_item = self.table.item(row, 2)
            if fact_item:
                match = q in fact_item.text().lower()
                self.table.setRowHidden(row, not match)
