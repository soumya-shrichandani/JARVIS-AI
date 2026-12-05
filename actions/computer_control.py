"""
JARVIS - Total Computer System Governance & Control Engine
Full OS-level authority: Power operations, master volume, display brightness, window state,
media keys, screen capture, trash cleanup, and administrative system utilities.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import ctypes
import os
import platform
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from config import get_user_name
from core.action_registry import ToolExecutionResult
from core.safety_gate import GLOBAL_SAFETY_GATE
from core.undo_system import GLOBAL_UNDO


def _set_volume_windows(level_percent: int) -> bool:
    """Sets master system volume percentage (0 to 100) using pycaw or PowerShell."""
    level = max(0, min(100, int(level_percent)))
    try:
        from comtypes import CLSCTX_ALL
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = ctypes.cast(interface, ctypes.POINTER(IAudioEndpointVolume))
        volume.SetMasterVolumeLevelScalar(level / 100.0, None)
        return True
    except Exception:
        # PowerShell Fallback calculation
        try:
            cmd = f"""
            $obj = New-Object -ComObject WScript.Shell
            1..50 | ForEach-Object {{ $obj.SendKeys([char]174) }}
            1..{int(level / 2)} | ForEach-Object {{ $obj.SendKeys([char]175) }}
            """
            subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, timeout=5)
            return True
        except Exception:
            return False


def _get_volume_windows() -> int:
    """Reads current master volume percentage."""
    try:
        from comtypes import CLSCTX_ALL
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        volume = ctypes.cast(interface, ctypes.POINTER(IAudioEndpointVolume))
        return int(round(volume.GetMasterVolumeLevelScalar() * 100))
    except Exception:
        return 50


def _set_brightness_windows(level_percent: int) -> bool:
    """Sets monitor display brightness on Windows (0 to 100) via WMI PowerShell."""
    level = max(0, min(100, int(level_percent)))
    try:
        cmd = f"(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, {level})"
        res = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, timeout=5)
        return res.returncode == 0
    except Exception:
        return False


def _get_brightness_windows() -> int:
    """Gets current monitor brightness."""
    try:
        cmd = "(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightness).CurrentBrightness"
        res = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], capture_output=True, text=True, timeout=5)
        return int(res.stdout.strip())
    except Exception:
        return 75


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def computer_control(command: str, value: int = 0, delay_seconds: int = 0) -> ToolExecutionResult:
    """
    Executes total computer hardware and operating system control.

    Commands supported:
      - 'shutdown': Shuts down computer completely.
      - 'restart': Restarts computer.
      - 'cancel_shutdown': Aborts scheduled shutdown.
      - 'sleep': Puts computer to sleep.
      - 'lock_screen': Locks Windows workstation immediately.
      - 'logoff': Signs out current user.
      - 'set_volume': Sets master volume percentage (0 to 100).
      - 'volume_up': Increases master volume by 10%.
      - 'volume_down': Decreases master volume by 10%.
      - 'get_volume': Reports current volume level.
      - 'mute': Mutes audio output.
      - 'unmute': Unmutes audio output.
      - 'set_brightness': Adjusts screen brightness (0 to 100).
      - 'get_brightness': Reports screen brightness.
      - 'minimize_all': Minimizes all open windows (shows desktop).
      - 'restore_windows': Restores minimized windows.
      - 'take_screenshot': Takes desktop screenshot and saves to Desktop.
      - 'empty_recycle_bin': Empties Windows Recycle Bin.
      - 'media_play_pause': Toggles media playback.
      - 'media_next': Skips to next track.
      - 'media_prev': Returns to previous track.
    """
    cmd = command.lower().strip()
    sys_name = platform.system()

    # ── Master Audio Volume ──────────────────────────────────────────────────────
    if cmd == "set_volume":
        old_vol = _get_volume_windows()
        success = _set_volume_windows(value)
        if success:
            GLOBAL_UNDO.push("volume_change", f"Volume set to {value}%", lambda: _set_volume_windows(old_vol))
            return ToolExecutionResult(status="done", message=f"Master volume set to {value} percent, Sir.", data={"volume": value})
        return ToolExecutionResult(status="unverified", message=f"Volume adjustment to {value} percent dispatched.")

    elif cmd == "get_volume":
        cur = _get_volume_windows()
        return ToolExecutionResult(status="done", message=f"The current master volume is {cur} percent, Sir.", data={"volume": cur})

    elif cmd == "volume_up":
        cur = _get_volume_windows()
        new_vol = min(100, cur + 10)
        _set_volume_windows(new_vol)
        return ToolExecutionResult(status="done", message=f"Volume increased to {new_vol} percent, Sir.", data={"volume": new_vol})

    elif cmd == "volume_down":
        cur = _get_volume_windows()
        new_vol = max(0, cur - 10)
        _set_volume_windows(new_vol)
        return ToolExecutionResult(status="done", message=f"Volume decreased to {new_vol} percent, Sir.", data={"volume": new_vol})

    elif cmd in ("mute", "unmute"):
        try:
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = ctypes.cast(interface, ctypes.POINTER(IAudioEndpointVolume))
            volume.SetMute(1 if cmd == "mute" else 0, None)
            state_str = "muted" if cmd == "mute" else "unmuted"
            return ToolExecutionResult(status="done", message=f"System audio {state_str}, Sir.")
        except Exception:
            # Fallback media key
            ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0)
            ctypes.windll.user32.keybd_event(0xAD, 0, 2, 0)
            return ToolExecutionResult(status="done", message="Master audio mute toggled, Sir.")

    # ── Display Brightness ───────────────────────────────────────────────────────
    elif cmd == "set_brightness":
        ok = _set_brightness_windows(value)
        if ok:
            return ToolExecutionResult(status="done", message=f"Display brightness adjusted to {value} percent, Sir.", data={"brightness": value})
        return ToolExecutionResult(status="unverified", message=f"Brightness set command to {value} percent dispatched.")

    elif cmd == "get_brightness":
        b = _get_brightness_windows()
        return ToolExecutionResult(status="done", message=f"Screen brightness is currently at {b} percent, Sir.", data={"brightness": b})

    # ── Window & Desktop Control ────────────────────────────────────────────────
    elif cmd in ("minimize_all", "show_desktop"):
        if sys_name == "Windows":
            subprocess.run(["powershell", "-NoProfile", "-Command", "(New-Object -ComObject Shell.Application).MinimizeAll()"], capture_output=True)
            return ToolExecutionResult(status="done", message="All windows minimized. Showing desktop, Sir.")
        return ToolExecutionResult(status="unverified", message="Show desktop dispatched.")

    elif cmd in ("restore_windows", "unminimize_all"):
        if sys_name == "Windows":
            subprocess.run(["powershell", "-NoProfile", "-Command", "(New-Object -ComObject Shell.Application).UndoMinimizeALL()"], capture_output=True)
            return ToolExecutionResult(status="done", message="Windows restored to screen, Sir.")
        return ToolExecutionResult(status="unverified", message="Restore windows dispatched.")

    elif cmd == "lock_screen":
        if sys_name == "Windows":
            ctypes.windll.user32.LockWorkStation()
            return ToolExecutionResult(status="done", message="Workstation locked securely, Sir.")
        return ToolExecutionResult(status="failed", message="Lock screen supported on Windows.")

    elif cmd == "take_screenshot":
        desktop_dir = None
        if sys_name == "Windows":
            try:
                import winreg
                sub_key = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, sub_key) as key:
                    val, _ = winreg.QueryValueEx(key, "Desktop")
                    candidate = Path(os.path.expandvars(val))
                    if candidate.exists():
                        desktop_dir = candidate
            except Exception:
                pass
            if desktop_dir is None:
                od = Path(os.path.expandvars(r"%USERPROFILE%\OneDrive\Desktop"))
                if od.exists():
                    desktop_dir = od
        if desktop_dir is None:
            desktop_dir = Path.home() / "Desktop"
        desktop_dir.mkdir(parents=True, exist_ok=True)

        filename = f"Screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = desktop_dir / filename
        saved = False
        try:
            import mss
            from PIL import Image
            with mss.mss() as sct:
                monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
                sct_img = sct.grab(monitor)
                img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                img.save(filepath, "PNG")
                saved = True
        except Exception:
            try:
                from PIL import ImageGrab
                img = ImageGrab.grab()
                img.save(filepath, "PNG")
                saved = True
            except Exception as exc:
                return ToolExecutionResult(status="failed", message=f"Screenshot error: {exc}")

        if saved:
            user = get_user_name()
            return ToolExecutionResult(
                status="done",
                message=f"Got it {user}, screenshot saved to your Desktop as {filename}.",
                data={"path": str(filepath)}
            )
        return ToolExecutionResult(status="failed", message="Unable to capture display screenshot.")

    elif cmd == "empty_recycle_bin":
        try:
            cmd_ps = "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"
            subprocess.run(["powershell", "-NoProfile", "-Command", cmd_ps], capture_output=True)
            return ToolExecutionResult(status="done", message="Recycle Bin has been completely emptied, Sir.")
        except Exception as exc:
            return ToolExecutionResult(status="failed", message=f"Could not empty Recycle Bin: {exc}")

    # ── Power Governance ────────────────────────────────────────────────────────
    elif cmd in ("shutdown", "restart", "reboot"):
        # Confirm through Safety Gate
        action_word = "shutdown" if cmd == "shutdown" else "restart"
        confirmed = GLOBAL_SAFETY_GATE.request_authorization(
            title=f"Critical Action: System {action_word.title()}",
            details=f"JARVIS is requesting authorization to {action_word} your computer."
        )
        if not confirmed:
            return ToolExecutionResult(status="failed", message=f"System {action_word} aborted. Authorization denied or timed out.")

        flag = "/s" if cmd == "shutdown" else "/r"
        t_delay = str(delay_seconds) if delay_seconds > 0 else "0"
        subprocess.run(["shutdown", flag, "/t", t_delay], capture_output=True)
        return ToolExecutionResult(
            status="done",
            message=f"System {action_word} sequence engaged. Goodbye, Sir."
        )

    elif cmd in ("cancel_shutdown", "abort_shutdown"):
        subprocess.run(["shutdown", "/a"], capture_output=True)
        return ToolExecutionResult(status="done", message="Scheduled system shutdown sequence aborted, Sir.")

    elif cmd in ("sleep", "hibernate"):
        if sys_name == "Windows":
            subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"], capture_output=True)
            return ToolExecutionResult(status="done", message="System entering sleep state, Sir.")
        return ToolExecutionResult(status="unverified", message="Sleep dispatched.")

    elif cmd in ("logoff", "signout"):
        subprocess.run(["shutdown", "/l"], capture_output=True)
        return ToolExecutionResult(status="done", message="Signing out current user session, Sir.")

    # ── Media Player Keys ───────────────────────────────────────────────────────
    elif cmd == "media_play_pause":
        if sys_name == "Windows":
            ctypes.windll.user32.keybd_event(0xB3, 0, 0, 0)
            ctypes.windll.user32.keybd_event(0xB3, 0, 2, 0)
            return ToolExecutionResult(status="done", message="Media playback toggled, Sir.")
        return ToolExecutionResult(status="unverified", message="Media play/pause dispatched.")

    elif cmd == "media_next":
        if sys_name == "Windows":
            ctypes.windll.user32.keybd_event(0xB0, 0, 0, 0)
            ctypes.windll.user32.keybd_event(0xB0, 0, 2, 0)
            return ToolExecutionResult(status="done", message="Track skipped to next, Sir.")
        return ToolExecutionResult(status="unverified", message="Media next dispatched.")

    elif cmd == "media_prev":
        if sys_name == "Windows":
            ctypes.windll.user32.keybd_event(0xB1, 0, 0, 0)
            ctypes.windll.user32.keybd_event(0xB1, 0, 2, 0)
            return ToolExecutionResult(status="done", message="Returning to previous track, Sir.")
        return ToolExecutionResult(status="unverified", message="Media previous dispatched.")

    return ToolExecutionResult(status="failed", message=f"Unrecognized computer control command: '{command}'")


TOOL_DEFINITION = {
    "name": "computer_control",
    "description": (
        "Controls complete computer hardware, power, audio volume, display brightness, screen lock, "
        "media controls, desktop windows, recycle bin, and screenshots. "
        "Commands: 'shutdown', 'restart', 'cancel_shutdown', 'sleep', 'lock_screen', 'logoff', "
        "'set_volume', 'volume_up', 'volume_down', 'get_volume', 'mute', 'unmute', "
        "'set_brightness', 'get_brightness', 'minimize_all', 'restore_windows', 'take_screenshot', "
        "'empty_recycle_bin', 'media_play_pause', 'media_next', 'media_prev'."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "command": {
                "type": "STRING",
                "description": "Command to execute (e.g. 'shutdown', 'set_volume', 'lock_screen', 'minimize_all', 'take_screenshot')"
            },
            "value": {
                "type": "INTEGER",
                "description": "Target percentage level (0-100) when command is 'set_volume' or 'set_brightness'"
            },
            "delay_seconds": {
                "type": "INTEGER",
                "description": "Delay in seconds before shutdown or restart"
            }
        },
        "required": ["command"]
    },
    "handler": computer_control
}
