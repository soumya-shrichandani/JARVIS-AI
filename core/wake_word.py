"""
JARVIS - Wake Word & Attention State Engine
Manages autonomous awake/sleep states, voice trigger activations, and inactivity timeouts.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import re
import threading
import time
from typing import Callable, List, Optional


class WakeWordEngine:
    """Controls awake/sleep state machine, responding to 'Hey Jarvis' or vocal triggers."""

    WAKE_TRIGGERS = [
        r"\bhey\s+jarvis\b",
        r"\bok\s+jarvis\b",
        r"\bhi\s+jarvis\b",
        r"\bhello\s+jarvis\b",
        r"\bjarvis\b",
        r"\bjervis\b",
        r"\bjarvish\b",
        r"\bwake\s+up\b",
    ]

    SLEEP_TRIGGERS = [
        r"\bgo\s+to\s+sleep\b",
        r"\bstandby\b",
        r"\bsleep\s+mode\b",
        r"\bgoodnight\b"
    ]

    def __init__(self, timeout_seconds: float = 300.0):
        try:
            from config import load_config
            v_cfg = load_config().get("voice", {})
            timeout_seconds = float(v_cfg.get("wake_timeout_seconds", timeout_seconds))
            self._wake_word_enabled = bool(v_cfg.get("wake_word_enabled", True))
        except Exception:
            self._wake_word_enabled = True

        self.timeout_seconds = max(60.0, timeout_seconds)
        self._is_awake = True  # Defaults to awake on launch
        self._last_interaction_time = time.time()
        self._state_callbacks: List[Callable[[bool], None]] = []
        self._lock = threading.Lock()
        self._timer_thread: Optional[threading.Thread] = None
        self._running = True
        self._init_timer()

    def add_state_callback(self, cb: Callable[[bool], None]) -> None:
        """Register listener for awake (True) / sleep (False) state changes."""
        self._state_callbacks.append(cb)

    @property
    def is_awake(self) -> bool:
        return self._is_awake

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def wake(self, reason: str = "vocal_trigger") -> None:
        """Awakens JARVIS into active listening mode."""
        with self._lock:
            self._is_awake = True
            self._last_interaction_time = time.time()
        self._notify_state(True)

    def sleep(self, reason: str = "timeout") -> None:
        """Puts JARVIS into low-power standby mode."""
        with self._lock:
            self._is_awake = False
        self._notify_state(False)

    def touch(self) -> None:
        """Resets the inactivity auto-sleep countdown."""
        with self._lock:
            self._last_interaction_time = time.time()

    def process_utterance(self, text: str) -> tuple[bool, str]:
        """
        Analyzes spoken text against wake/sleep patterns.
        Returns: (is_command_active, stripped_clean_command)
        """
        clean = text.strip().lower()

        # Check sleep triggers
        for pattern in self.SLEEP_TRIGGERS:
            if re.search(pattern, clean):
                self.sleep("vocal_command")
                return False, ""

        # Check wake triggers
        matched_wake = False
        command_body = clean
        for pattern in self.WAKE_TRIGGERS:
            match = re.search(pattern, clean)
            if match:
                matched_wake = True
                # Extract text after wake word
                end_pos = match.end()
                command_body = clean[end_pos:].strip(",. ")
                break

        if matched_wake:
            self.wake("trigger_word")
            return True, command_body

        # If already awake (or wake-word gating disabled), process directly and reset timer
        if self._is_awake or not self._wake_word_enabled:
            self.touch()
            return True, clean

        return False, ""

    def _notify_state(self, awake: bool) -> None:
        for cb in self._state_callbacks:
            try:
                cb(awake)
            except Exception:
                pass

    def _init_timer(self) -> None:
        """Inactivity monitor background thread."""
        def _check_inactivity():
            while self._running:
                time.sleep(3.0)
                if self._is_awake:
                    idle = time.time() - self._last_interaction_time
                    if idle > self.timeout_seconds:
                        self.sleep("inactivity_timeout")

        self._timer_thread = threading.Thread(target=_check_inactivity, daemon=True)
        self._timer_thread.start()

    def shutdown(self) -> None:
        self._running = False


# Global Singleton instance
GLOBAL_WAKE = WakeWordEngine()
