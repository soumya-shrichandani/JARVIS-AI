"""
JARVIS - Persistent Neural Memory Matrix
Long-term structured knowledge storage, episodic memory, personal preferences, and cross-session context.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

MEMORY_DIR = Path(__file__).resolve().parent.parent / "config"
MEMORY_FILE = MEMORY_DIR / "memory_matrix.json"


class MemoryMatrix:
    """Manages persistent facts, personal user preferences, and cross-session context."""

    def __init__(self):
        self._lock = threading.Lock()
        self._data: Dict[str, Any] = {
            "identity": {
                "user_name": "Tony Stark",
                "assistant_name": "Jarvis",
                "developer": "Soumya Shrichandani",
                "creator": "Soumya Shrichandani",
                "relationship": "Soumya Shrichandani is my developer dad who created and engineered me."
            },
            "preferences": {
                "preferred_editor": "VS Code",
                "default_browser": "Brave",
                "theme_preference": "Cyber Arc Cyan"
            },
            "projects": {
                "jarvis": "JARVIS Autonomous AI Desktop Assistant",
                "hand_gesture": "AI Hand Gesture Workstation with MediaPipe and Air-Canvas"
            },
            "user_facts": [
                {"id": 1, "fact": "Soumya Shrichandani is my creator and developer dad.", "category": "identity", "created_at": time.time()},
                {"id": 2, "fact": "User is addressed as Tony Stark (or Sir).", "category": "identity", "created_at": time.time()},
                {"id": 3, "fact": "Project is JARVIS Autonomous System engineered by Soumya Shrichandani.", "category": "system", "created_at": time.time()}
            ],
            "recent_sessions": []
        }
        self.load()

    def load(self) -> None:
        """Loads memory state from disk."""
        with self._lock:
            if MEMORY_FILE.exists():
                try:
                    loaded = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
                    if isinstance(loaded, dict):
                        for k, v in loaded.items():
                            if isinstance(v, dict) and isinstance(self._data.get(k), dict):
                                self._data[k].update(v)
                            else:
                                self._data[k] = v
                except Exception as exc:
                    print(f"[MemoryMatrix] Load error: {exc}")

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def save(self) -> None:
        """Persists current memory matrix state to disk."""
        with self._lock:
            try:
                MEMORY_DIR.mkdir(parents=True, exist_ok=True)
                MEMORY_FILE.write_text(
                    json.dumps(self._data, indent=4, ensure_ascii=False),
                    encoding="utf-8"
                )
            except Exception as exc:
                print(f"[MemoryMatrix] Save error: {exc}")

    def remember(self, key: str, value: str, category: str = "preferences") -> None:
        """Stores or updates a key-value memory item."""
        clean_key = key.lower().strip().replace(" ", "_")
        clean_val = value.strip()
        with self._lock:
            cat_dict = self._data.setdefault(category, {})
            cat_dict[clean_key] = clean_val
        self.save()

    def add_fact(self, fact: str, category: str = "general") -> int:
        """Stores a new conversational fact about the user or system."""
        clean = fact.strip()
        if not clean:
            return -1
        with self._lock:
            existing_ids = [item.get("id", 0) for item in self._data.get("user_facts", [])]
            new_id = max(existing_ids, default=0) + 1
            item = {
                "id": new_id,
                "fact": clean,
                "category": category,
                "created_at": time.time(),
                "date": datetime.now().strftime("%Y-%m-%d %H:%M")
            }
            self._data.setdefault("user_facts", []).append(item)
        self.save()
        return new_id

    def delete_fact(self, fact_id: int) -> bool:
        """Removes a fact by its identifier."""
        with self._lock:
            facts = self._data.get("user_facts", [])
            initial_len = len(facts)
            self._data["user_facts"] = [f for f in facts if f.get("id") != fact_id]
            changed = len(self._data["user_facts"]) < initial_len
        if changed:
            self.save()
        return changed

    def get_all_facts(self) -> List[Dict[str, Any]]:
        """Returns all registered facts."""
        with self._lock:
            return list(self._data.get("user_facts", []))

    def recall(self, query: str) -> List[str]:
        """Searches across all categories and facts for matches."""
        q_tokens = set(re.findall(r"\w+", query.lower()))
        matched = []
        with self._lock:
            # Check preferences and identity
            for cat in ("identity", "preferences", "projects"):
                for k, v in self._data.get(cat, {}).items():
                    text = f"{k.replace('_', ' ')}: {v}"
                    if any(t in text.lower() for t in q_tokens):
                        matched.append(text)

            # Check facts
            for item in self._data.get("user_facts", []):
                fact_str = item.get("fact", "")
                f_tokens = set(re.findall(r"\w+", fact_str.lower()))
                if q_tokens.intersection(f_tokens):
                    matched.append(fact_str)
        return matched

    def format_prompt_context(self, max_items: int = 15) -> str:
        """Formats long-term memory for insertion into LLM system prompt."""
        with self._lock:
            lines = []

            # 1. Identity & Developer
            lines.append("Developer: Soumya Shrichandani is my developer dad and creator.")
            from config import get_user_name
            lines.append(f"User: {get_user_name()}.")

            # 2. Preferences
            prefs = self._data.get("preferences", {})
            if prefs:
                pref_strs = [f"{k.replace('_', ' ').title()}: {v}" for k, v in prefs.items()]
                lines.append("User Preferences: " + ", ".join(pref_strs))

            # 3. Facts
            facts = self._data.get("user_facts", [])[-max_items:]
            if facts:
                lines.append("Known Facts:")
                for item in facts:
                    lines.append(f" - {item['fact']}")

            return "\n".join(lines)

    def log_session_summary(self, summary: str) -> None:
        """Records a recap of the last conversation."""
        with self._lock:
            sessions = self._data.setdefault("recent_sessions", [])
            sessions.append({
                "summary": summary,
                "timestamp": time.time(),
                "date": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
            if len(sessions) > 25:
                self._data["recent_sessions"] = sessions[-25:]
        self.save()


# Global Singleton instance
GLOBAL_MEMORY = MemoryMatrix()
