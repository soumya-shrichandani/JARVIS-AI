"""
JARVIS - Desktop Shortcut Creator
Generates a genuine Windows Desktop .lnk shortcut pointing to pythonw.exe main.py
so the user can launch JARVIS directly like any native application with a single click.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import os
import sys
import subprocess
from pathlib import Path


def get_desktop_dir() -> Path:
    """Retrieves the authentic Windows Desktop path, handling OneDrive redirections gracefully."""
    # 1. Query Windows Registry for redirected Desktop (OneDrive, Custom paths)
    if sys.platform == "win32":
        try:
            import winreg
            sub_key = r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, sub_key) as key:
                val, _ = winreg.QueryValueEx(key, "Desktop")
                resolved = Path(os.path.expandvars(val))
                if resolved.exists():
                    return resolved
        except Exception:
            pass

    # 2. Check OneDrive Desktop
    one_drive = Path(os.path.expandvars(r"%USERPROFILE%\OneDrive\Desktop"))
    if one_drive.exists():
        return one_drive

    # 3. Standard user profile Desktop
    std_desktop = Path.home() / "Desktop"
    if std_desktop.exists():
        return std_desktop

    # Fallback to current user profile or home
    return Path.home()


def create_desktop_shortcut() -> tuple[bool, str]:
    """Creates a Windows Desktop .lnk shortcut for JARVIS."""
    try:
        desktop = get_desktop_dir()
        lnk_path = desktop / "JARVIS.lnk"
        base_dir = Path(__file__).resolve().parent
        main_py = base_dir / "main.py"

        # Use pythonw.exe if available so no command prompt window flashes
        py_exe = sys.executable
        pyw_exe = Path(py_exe).parent / "pythonw.exe"
        target_exe = str(pyw_exe) if pyw_exe.exists() else py_exe

        # PowerShell WScript.Shell command
        ps_script = f"""
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut('{str(lnk_path)}')
$Shortcut.TargetPath = '{target_exe}'
$Shortcut.Arguments = '"{str(main_py)}"'
$Shortcut.WorkingDirectory = '{str(base_dir)}'
$Shortcut.Description = 'JARVIS Autonomous AI Assistant (By Soumya Shrichandani)'
$Shortcut.Save()
"""
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            text=True
        )

        if lnk_path.exists():
            return True, f"Desktop shortcut created successfully at: {lnk_path}"
        else:
            return False, f"PowerShell returned: {res.stderr or 'File not created'}"

    except Exception as exc:
        return False, f"Error generating desktop shortcut: {exc}"


if __name__ == "__main__":
    success, msg = create_desktop_shortcut()
    print(f"[{'SUCCESS' if success else 'FAILED'}] {msg}")
