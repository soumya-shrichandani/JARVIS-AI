"""
JARVIS - Advanced Protection Mode (Smart Sentinel) Supervisor
Controls the real-time AI Anti-Shoulder Surfer, Frosted Privacy Blur Shield,
Thumbs-Up Companion Authorization, Intruder Snapshot Capture, and Walk-Away Auto-Lock.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

import psutil

from core.action_registry import ToolExecutionResult

_SENTINEL_PROCESS: Optional[subprocess.Popen] = None
_RUNNER_SCRIPT = Path(__file__).resolve().parent.parent / "sentinel_runner.py"


def _is_sentinel_running() -> bool:
    global _SENTINEL_PROCESS
    if _SENTINEL_PROCESS is not None:
        if _SENTINEL_PROCESS.poll() is None:
            return True
        else:
            _SENTINEL_PROCESS = None

    for p in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            cmd = " ".join(p.info.get("cmdline") or [])
            if "sentinel_runner.py" in cmd:
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False


def _start_advanced_protection() -> ToolExecutionResult:
    global _SENTINEL_PROCESS
    if _is_sentinel_running():
        return ToolExecutionResult(
            status="done",
            message="Advanced Protection (Smart Sentinel) is already active and guarding your workstation, Sir."
        )

    try:
        py_exe = sys.executable
        cwd = str(_RUNNER_SCRIPT.parent)
        _SENTINEL_PROCESS = subprocess.Popen(
            [py_exe, str(_RUNNER_SCRIPT)],
            cwd=cwd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        time.sleep(1.0)

        if _SENTINEL_PROCESS.poll() is None:
            return ToolExecutionResult(
                status="done",
                message=(
                    "Advanced Protection activated, Sir. Smart Sentinel is calibrating your face "
                    "for anti-shoulder-surfing, frosted privacy blur, and 20-second walk-away auto-lock."
                )
            )
        else:
            return ToolExecutionResult(
                status="failed",
                message="The Advanced Protection (Smart Sentinel) process exited unexpectedly upon startup."
            )
    except Exception as exc:
        return ToolExecutionResult(
            status="failed",
            message=f"Failed to activate Advanced Protection: {exc}"
        )


def _stop_advanced_protection() -> ToolExecutionResult:
    global _SENTINEL_PROCESS
    stopped = False

    if _SENTINEL_PROCESS is not None:
        try:
            _SENTINEL_PROCESS.terminate()
            _SENTINEL_PROCESS.wait(timeout=2.0)
            stopped = True
        except Exception:
            try:
                _SENTINEL_PROCESS.kill()
                stopped = True
            except Exception:
                pass
        _SENTINEL_PROCESS = None

    for p in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            cmd = " ".join(p.info.get("cmdline") or [])
            if "sentinel_runner.py" in cmd:
                p.terminate()
                stopped = True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if stopped:
        return ToolExecutionResult(
            status="done",
            message="Advanced Protection deactivated. Smart Sentinel privacy shield offline, Sir."
        )
    else:
        return ToolExecutionResult(
            status="done",
            message="Advanced Protection was not running, Sir."
        )


def advanced_protection(action: str = "activate", **kwargs) -> ToolExecutionResult:
    """
    Supervises the Smart Sentinel Advanced Protection Mode.
    action: 'activate', 'deactivate', 'toggle', 'status'
    """
    act = action.lower().strip()

    if act in ("activate", "start", "enable", "on", "run"):
        return _start_advanced_protection()
    elif act in ("deactivate", "stop", "disable", "off", "close", "kill"):
        return _stop_advanced_protection()
    elif act in ("toggle", "switch"):
        if _is_sentinel_running():
            return _stop_advanced_protection()
        else:
            return _start_advanced_protection()
    elif act in ("status", "check"):
        running = _is_sentinel_running()
        st = "ACTIVE and defending your screen" if running else "STANDBY / INACTIVE"
        return ToolExecutionResult(
            status="done",
            message=f"Advanced Protection (Smart Sentinel) is currently {st}, Sir.",
            data={"active": running}
        )
    return ToolExecutionResult(status="failed", message=f"Unknown advanced protection action: '{action}'")


TOOL_DEFINITION = {
    "name": "advanced_protection",
    "description": (
        "Activates or deactivates Smart Sentinel Advanced Protection Mode: AI anti-shoulder-surfing, "
        "100% opaque frosted privacy screen blur, intruder snapshot capture, thumbs-up companion trust, "
        "and 20-second walk-away auto-lock. Use when user says 'start advanced protection', "
        "'activate advanced protection', 'enable smart sentinel', 'stop advanced protection', etc."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Action to perform: 'activate', 'deactivate', 'toggle', 'status'"
            }
        },
        "required": ["action"]
    },
    "handler": advanced_protection
}

TOOL = TOOL_DEFINITION
