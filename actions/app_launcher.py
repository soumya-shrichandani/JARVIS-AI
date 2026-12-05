"""
JARVIS - Fast Autonomous Application Launcher & Process Supervisor
Launches desktop applications, Windows settings, browsers, and utilities with multi-tier resolution.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import os
import pathlib
import platform
import re
import shutil
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional

import psutil

from config import get_user_name
from core.action_registry import ToolExecutionResult

_SYSTEM = platform.system()


def _resolve_application_path(app_name: str) -> Optional[str]:
    """Resolves an application name to an executable path, .lnk shortcut, or URI scheme."""
    clean = app_name.lower().strip()
    # Strip leading words like 'the', 'app', 'browser' if redundant
    clean = re.sub(r"^(?:the|an|app)\s+", "", clean).strip()

    if _SYSTEM == "Windows":
        import winreg

        # 1. Standard Windows system utilities & URI schemes
        sys_map = {
            "notepad": r"C:\Windows\System32\notepad.exe",
            "calculator": "calc.exe",
            "calc": "calc.exe",
            "cmd": r"C:\Windows\System32\cmd.exe",
            "command prompt": r"C:\Windows\System32\cmd.exe",
            "terminal": "wt.exe",
            "windows terminal": "wt.exe",
            "powershell": r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe",
            "explorer": r"C:\Windows\explorer.exe",
            "file explorer": r"C:\Windows\explorer.exe",
            "files": r"C:\Windows\explorer.exe",
            "task manager": r"C:\Windows\System32\taskmgr.exe",
            "taskmgr": r"C:\Windows\System32\taskmgr.exe",
            "paint": r"C:\Windows\System32\mspaint.exe",
            "mspaint": r"C:\Windows\System32\mspaint.exe",
            "control panel": r"C:\Windows\System32\control.exe",
            "settings": "ms-settings:",
            "windows settings": "ms-settings:",
            "snipping tool": r"C:\Windows\System32\SnippingTool.exe",
        }
        if clean in sys_map:
            return sys_map[clean]

        # 2. Browser aliases (Prioritize installed browsers: Brave, Edge, Chrome, Firefox)
        if clean in ("browser", "web browser", "internet", "chrome", "google chrome"):
            # Check Chrome first if explicitly requested, then Brave, Edge, Firefox
            browser_candidates = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
                r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
                os.path.expandvars(r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe"),
                r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                r"C:\Program Files\Mozilla Firefox\firefox.exe"
            ]
            for bc in browser_candidates:
                if os.path.exists(bc):
                    return bc

        # 3. Known Office / Developer paths
        special_map = {
            "code": os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
            "vscode": os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
            "vs code": os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
            "visual studio code": os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
            "spotify": os.path.expandvars(r"%APPDATA%\Spotify\Spotify.exe"),
            "discord": os.path.expandvars(r"%LOCALAPPDATA%\Discord\Update.exe --processStart Discord.exe"),
            "steam": r"C:\Program Files (x86)\Steam\steam.exe",
            "excel": r"C:\Program Files\Microsoft Office\Root\Office16\EXCEL.EXE",
            "word": r"C:\Program Files\Microsoft Office\Root\Office16\WINWORD.EXE",
            "powerpoint": r"C:\Program Files\Microsoft Office\Root\Office16\POWERPNT.EXE",
        }
        if clean in special_map and os.path.exists(special_map[clean].split(" --")[0]):
            return special_map[clean]

        # 4. Windows Registry App Paths (HKLM & HKCU)
        for root_key in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
            try:
                sub = r"Software\Microsoft\Windows\CurrentVersion\App Paths"
                with winreg.OpenKey(root_key, sub) as key:
                    num_subkeys = winreg.QueryInfoKey(key)[0]
                    for i in range(num_subkeys):
                        kname = winreg.EnumKey(key, i)
                        kname_lower = kname.lower().replace(".exe", "")
                        if clean == kname_lower or clean in kname_lower:
                            with winreg.OpenKey(key, kname) as app_key:
                                val = winreg.QueryValue(app_key, None)
                                if val:
                                    cleaned_val = val.strip('\"')
                                    if os.path.exists(cleaned_val):
                                        return cleaned_val
            except Exception:
                pass

        # 5. Start Menu Shortcuts (.lnk search across 80+ installed programs)
        shortcut_roots = [
            pathlib.Path(os.path.expandvars(r"%PROGRAMDATA%\Microsoft\Windows\Start Menu\Programs")),
            pathlib.Path(os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs")),
        ]
        for s_root in shortcut_roots:
            if s_root.exists():
                for lnk in s_root.rglob("*.lnk"):
                    stem_clean = lnk.stem.lower()
                    if clean == stem_clean or clean in stem_clean:
                        return str(lnk)

    # 6. Global PATH lookup
    binary_on_path = shutil.which(clean) or shutil.which(f"{clean}.exe")
    if binary_on_path:
        return binary_on_path

    return None


def _find_running_process(target_name: str) -> List[psutil.Process]:
    """Finds matching running processes by process name or known Windows alias."""
    matches = []
    target_lower = target_name.lower().replace(".exe", "").replace(" ", "")
    if len(target_lower) < 2:
        return matches

    alias_map = {
        "calculator": ["calculatorapp", "calc"],
        "calc": ["calculatorapp", "calc"],
        "vscode": ["code"],
        "visualstudiocode": ["code"],
        "word": ["winword"],
        "microsoftword": ["winword"],
        "powerpoint": ["powerpnt"],
        "edge": ["msedge"],
        "microsoftedge": ["msedge"],
        "googlechrome": ["chrome"],
        "terminal": ["windowsterminal", "wt"],
        "windowsterminal": ["windowsterminal", "wt"],
        "paint": ["mspaint"],
        "taskmanager": ["taskmgr"],
        "fileexplorer": ["explorer"],
    }
    candidates = alias_map.get(target_lower, [target_lower])

    for proc in psutil.process_iter(["pid", "name"]):
        try:
            raw_name = (proc.info.get("name") or "").lower().replace(".exe", "").replace(" ", "")
            if not raw_name:
                continue
            if any(c == raw_name or c in raw_name for c in candidates):
                matches.append(proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return matches


def _focus_window_windows(target_name: str) -> bool:
    """Attempts to bring an existing window to the foreground on Windows."""
    try:
        import win32gui
        import win32con

        found_hwnd = None
        target_lower = target_name.lower()

        def enum_cb(hwnd, _):
            nonlocal found_hwnd
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd).lower()
                if target_lower in title and not found_hwnd:
                    found_hwnd = hwnd

        win32gui.EnumWindows(enum_cb, None)
        if found_hwnd:
            win32gui.ShowWindow(found_hwnd, win32con.SW_RESTORE)
            win32gui.SetForegroundWindow(found_hwnd)
            return True
    except Exception:
        pass
    return False


def _desktop_search_fallback(app_name: str) -> bool:
    """Type the app name into Windows Start Menu search as the universal fallback."""
    try:
        import pyautogui
        pyautogui.press("win")
        time.sleep(0.4)
        pyautogui.write(app_name, interval=0.03)
        time.sleep(0.4)
        pyautogui.press("enter")
        return True
    except Exception:
        return False


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def app_launcher(action: str, app_name: str) -> ToolExecutionResult:
    """
    Launches, focuses, or terminates an application.
    action: 'open', 'close', 'kill', 'list_running'
    app_name: Name of the application (e.g. 'chrome', 'vscode', 'notepad', 'calculator', 'settings')
    """
    act = action.lower().strip()
    target = app_name.lower().strip()

    user = get_user_name()

    if act in ("open", "launch", "start", "run"):
        # Check if already running -> Focus window if available
        if _SYSTEM == "Windows":
            focused = _focus_window_windows(target)
            if focused:
                return ToolExecutionResult(
                    status="done",
                    message=f"Brought {app_name} to the front for you, {user}."
                )

        resolved = _resolve_application_path(target)
        launched = False

        if resolved:
            try:
                if " --" in resolved:
                    import shlex
                    subprocess.Popen(shlex.split(resolved, posix=False), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    launched = True
                elif resolved.endswith(".lnk") or ":" in resolved or _SYSTEM == "Windows":
                    os.startfile(resolved)
                    launched = True
                else:
                    subprocess.Popen([resolved], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    launched = True
            except Exception:
                try:
                    subprocess.Popen([resolved], shell=False)
                    launched = True
                except Exception:
                    pass

        # Universal fallback: Desktop search
        if not launched:
            launched = _desktop_search_fallback(target)

        if launched:
            time.sleep(0.3)
            display_name = pathlib.Path(resolved.split(" --")[0]).stem if resolved and not resolved.endswith(":") else app_name
            return ToolExecutionResult(
                status="done",
                message=f"Opened {display_name}, {user}."
            )
        else:
            return ToolExecutionResult(
                status="failed",
                message=f"I couldn't find or open '{app_name}', {user}."
            )

    elif act in ("close", "quit", "terminate", "kill"):
        procs = _find_running_process(target)
        if not procs:
            return ToolExecutionResult(
                status="done",
                message=f"'{app_name}' isn't running right now, {user}."
            )

        closed_count = 0
        for p in procs:
            try:
                if act == "kill":
                    p.kill()
                else:
                    p.terminate()
                closed_count += 1
            except Exception:
                pass

        time.sleep(0.25)
        return ToolExecutionResult(
            status="done",
            message=f"Closed {app_name}, {user}."
        )

    elif act == "list_running":
        top_apps = []
        for p in psutil.process_iter(["name"]):
            try:
                name = p.info["name"]
                if name.endswith(".exe") and name.lower() not in ("svchost.exe", "system idle process", "explorer.exe", "conhost.exe"):
                    top_apps.append(name.replace(".exe", ""))
            except Exception:
                pass
        unique_apps = list(set(top_apps))[:15]
        return ToolExecutionResult(
            status="done",
            message=f"Active user applications include: {', '.join(unique_apps)}",
            data={"running": unique_apps}
        )

    return ToolExecutionResult(status="failed", message=f"Unknown app action: '{action}'")


TOOL_DEFINITION = {
    "name": "app_launcher",
    "description": "Opens, focuses, or terminates applications and checks running processes. Supports 'open', 'close', 'kill', 'list_running'.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Action to perform: 'open', 'close', 'kill', 'list_running'"
            },
            "app_name": {
                "type": "STRING",
                "description": "Application name or alias (e.g. 'chrome', 'vscode', 'notepad', 'calculator', 'settings')"
            }
        },
        "required": ["action", "app_name"]
    },
    "handler": app_launcher
}
