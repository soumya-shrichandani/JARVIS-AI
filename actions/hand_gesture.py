"""
JARVIS - AI Optical Hand Gesture & Air-Canvas Workstation Supervisor
Controls the real-time MediaPipe hand tracking, optical mouse navigation, and Air-Canvas overlay.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Optional

import psutil

from config import get_user_name
from core.action_registry import ToolExecutionResult

_GESTURE_PROCESS: Optional[subprocess.Popen] = None
_RUNNER_SCRIPT = Path(__file__).resolve().parent.parent / "gesture_runner.py"


def _is_gesture_running() -> bool:
    global _GESTURE_PROCESS
    if _GESTURE_PROCESS is not None:
        if _GESTURE_PROCESS.poll() is None:
            return True
        else:
            _GESTURE_PROCESS = None

    # Check process list for gesture_runner.py
    for p in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            cmd = " ".join(p.info.get("cmdline") or [])
            if "gesture_runner.py" in cmd:
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False


def _start_gesture_workstation() -> ToolExecutionResult:
    global _GESTURE_PROCESS
    if _is_gesture_running():
        return ToolExecutionResult(
            status="done",
            message="The Hand Gesture workstation is already active and tracking optical inputs, Sir."
        )

    try:
        # Launch gesture runner with pythonw or python
        py_exe = sys.executable
        cwd = str(_RUNNER_SCRIPT.parent)
        _GESTURE_PROCESS = subprocess.Popen(
            [py_exe, str(_RUNNER_SCRIPT)],
            cwd=cwd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        time.sleep(1.0)

        if _GESTURE_PROCESS.poll() is None:
            return ToolExecutionResult(
                status="done",
                message="Hand gesture interface activated, Sir. Optical tracking, air-mouse physics, and holographic canvas are now live."
            )
        else:
            return ToolExecutionResult(
                status="failed",
                message="The hand gesture workstation process exited unexpectedly upon startup."
            )
    except Exception as exc:
        return ToolExecutionResult(
            status="failed",
            message=f"Failed to activate hand gesture workstation: {exc}"
        )


def _kill_pid_tree(pid: int) -> None:
    """Forcefully terminates a process and any child windows/threads on Windows."""
    try:
        if sys.platform == "win32":
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=3
            )
    except Exception:
        pass


def _stop_gesture_workstation() -> ToolExecutionResult:
    global _GESTURE_PROCESS
    stopped = False
    user = get_user_name()

    if _GESTURE_PROCESS is not None:
        pid = _GESTURE_PROCESS.pid
        try:
            _GESTURE_PROCESS.terminate()
            _GESTURE_PROCESS.wait(timeout=1.5)
            stopped = True
        except Exception:
            try:
                _GESTURE_PROCESS.kill()
                stopped = True
            except Exception:
                pass
        if pid:
            _kill_pid_tree(pid)
            stopped = True
        _GESTURE_PROCESS = None

    for p in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            cmd = " ".join(p.info.get("cmdline") or [])
            if "gesture_runner.py" in cmd:
                _kill_pid_tree(p.info["pid"])
                try:
                    p.kill()
                except Exception:
                    pass
                stopped = True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if stopped:
        return ToolExecutionResult(
            status="done",
            message=f"Hand gesture workstation closed, {user}."
        )
    else:
        return ToolExecutionResult(
            status="done",
            message=f"Hand gesture workstation wasn't running, {user}."
        )


def hand_gesture(action: str = "activate", **kwargs) -> ToolExecutionResult:
    """
    Supervises the AI Hand Gesture Workstation.
    action: 'activate', 'deactivate', 'toggle', 'status'
    """
    act = action.lower().strip()

    if act in ("activate", "start", "enable", "on", "run"):
        return _start_gesture_workstation()
    elif act in ("deactivate", "stop", "disable", "off", "close", "kill"):
        return _stop_gesture_workstation()
    elif act in ("toggle", "switch"):
        if _is_gesture_running():
            return _stop_gesture_workstation()
        else:
            return _start_gesture_workstation()
    elif act in ("status", "check"):
        running = _is_gesture_running()
        st = "ACTIVE and tracking" if running else "STANDBY / INACTIVE"
        return ToolExecutionResult(
            status="done",
            message=f"Hand gesture interface is currently {st}, Sir.",
            data={"active": running}
        )
    return ToolExecutionResult(status="failed", message=f"Unknown hand gesture action: '{action}'")


TOOL_DEFINITION = {
    "name": "hand_gesture",
    "description": "Activates or deactivates the AI Hand Gesture Workstation for webcam hand tracking, air-mouse physics, and air-canvas drawing. Use when user says 'activate hand gesture', 'start hand gesture', 'stop hand gesture', etc.",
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
    "handler": hand_gesture
}

TOOL = TOOL_DEFINITION
