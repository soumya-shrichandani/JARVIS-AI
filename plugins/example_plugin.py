"""
JARVIS - Custom Protocol Plugin Example
Demonstrates how drop-in Python files expand JARVIS with new autonomous capabilities.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

from typing import Any, Dict

from core.action_registry import ToolExecutionResult


def system_protocol(protocol_name: str) -> ToolExecutionResult:
    """Executes high-level autonomous mode presets."""
    p_name = protocol_name.lower().strip()

    responses = {
        "focus_mode": "Focus mode active. Notifications silenced and workspace streamlined, Sir.",
        "clean_slate": "Clean Slate engaged. Temporary scratch caches cleared and sessions reset.",
        "stealth": "Stealth mode active. Luminescence minimized and audio level lowered to whispers.",
        "overclock": "Performance mode engaged. Background telemetry frequency increased across all cores."
    }

    message = responses.get(p_name, f"Protocol '{protocol_name}' recognized and standing by, Sir.")
    return ToolExecutionResult(
        status="done",
        message=message,
        data={"protocol": protocol_name}
    )


TOOL_DEFINITION = {
    "name": "system_protocol",
    "description": "Executes system protocol presets like 'focus_mode', 'clean_slate', 'stealth', 'overclock'.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "protocol_name": {
                "type": "STRING",
                "description": "Protocol name (e.g. 'focus_mode', 'clean_slate', 'stealth', 'overclock')"
            }
        },
        "required": ["protocol_name"]
    },
    "handler": system_protocol
}
