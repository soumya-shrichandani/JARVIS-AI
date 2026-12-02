"""
JARVIS - Rollback & Undo Stack Engine
Tracks reversible assistant operations and executes rollback procedures on demand.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import os
import shutil
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, List, Optional


@dataclass
class UndoAction:
    action_type: str
    description: str
    timestamp: float
    undo_handler: Callable[[], bool]


class UndoSystem:
    """Manages an undo stack of recent operations that can be reversed."""

    def __init__(self, max_history: int = 50):
        self._stack: List[UndoAction] = []
        self._max_history = max_history

    def push(self, action_type: str, description: str, undo_handler: Callable[[], bool]) -> None:
        """Pushes an undoable action to the stack."""
        item = UndoAction(
            action_type=action_type,
            description=description,
            timestamp=time.time(),
            undo_handler=undo_handler
        )
        self._stack.append(item)
        if len(self._stack) > self._max_history:
            self._stack.pop(0)

    # =========================================================================================
    # >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
    # =========================================================================================

    def pop_and_undo(self) -> tuple[bool, str]:
        """Reverses the most recent action on the stack."""
        if not self._stack:
            return False, "Undo stack is empty, Sir. No recent operations to revert."
        last_action = self._stack.pop()
        try:
            success = last_action.undo_handler()
            if success:
                return True, f"Successfully reversed: {last_action.description}"
            else:
                return False, f"Failed to revert: {last_action.description}"
        except Exception as exc:
            return False, f"Exception during undo of '{last_action.description}': {exc}"

    def peek_last(self) -> Optional[str]:
        """Returns the description of the top undo item."""
        if self._stack:
            return self._stack[-1].description
        return None

    def clear(self) -> None:
        """Clears all pending undo operations."""
        self._stack.clear()


# Global Singleton instance
GLOBAL_UNDO = UndoSystem()
