"""
JARVIS - Critical Action Safety Gate
Provides human-in-the-loop authorization gates for irreversible or high-risk computer operations.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import threading
import time
from typing import Callable, Dict, Optional, Tuple


class SafetyGate:
    """Security verification engine preventing unauthorized destructive operations."""

    CRITICAL_KEYWORDS = {
        "shutdown", "restart", "reboot", "format", "delete_all",
        "wipe_memory", "kill_process", "disconnect_wifi", "factory_reset"
    }

    def __init__(self):
        self._lock = threading.Lock()
        self._pending_id: Optional[str] = None
        self._pending_title: str = ""
        self._pending_details: str = ""
        self._pending_event: threading.Event = threading.Event()
        self._pending_result: bool = False
        self._gui_callback: Optional[Callable[[str, str], None]] = None
        self._gui_hide_callback: Optional[Callable[[], None]] = None

    def register_gui_callbacks(
        self,
        show_cb: Callable[[str, str], None],
        hide_cb: Callable[[], None]
    ) -> None:
        """Connects GUI modal banner callbacks."""
        self._gui_callback = show_cb
        self._gui_hide_callback = hide_cb

    def is_action_critical(self, action_name: str, params: Dict) -> bool:
        """Determines if an action poses irreversible system changes."""
        act = action_name.lower()
        if any(kw in act for kw in self.CRITICAL_KEYWORDS):
            return True
        if act == "file_operation" and params.get("mode") in ("delete", "purge", "wipe"):
            return True
        if act == "computer_control" and params.get("command") in ("shutdown", "restart", "logoff"):
            return True
        return False

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def request_authorization(self, title: str, details: str, timeout_seconds: float = 20.0) -> bool:
        """
        Pauses caller execution until user explicitly accepts or rejects through GUI or voice.
        Returns True if granted, False if denied or timed out.
        """
        with self._lock:
            self._pending_title = title
            self._pending_details = details
            self._pending_event.clear()
            self._pending_result = False

            if self._gui_callback:
                try:
                    self._gui_callback(title, details)
                except Exception as exc:
                    print(f"[SafetyGate] GUI prompt error: {exc}")

        # Wait for user action
        confirmed = self._pending_event.wait(timeout=timeout_seconds)

        with self._lock:
            result = self._pending_result if confirmed else False
            if self._gui_hide_callback:
                try:
                    self._gui_hide_callback()
                except Exception:
                    pass
            self._pending_title = ""
            self._pending_details = ""
            return result

    def respond(self, approved: bool) -> None:
        """Invoked by UI button click or voice override confirmation."""
        with self._lock:
            self._pending_result = approved
            self._pending_event.set()


# Global Singleton instance
GLOBAL_SAFETY_GATE = SafetyGate()
