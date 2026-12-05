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


def generate_jarvis_icon(icon_path: Path) -> bool:
    """Generates a futuristic glowing Arc Reactor .ico icon for the desktop shortcut."""
    try:
        from PIL import Image, ImageDraw
        icon_path.parent.mkdir(parents=True, exist_ok=True)
        size = 256
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        cx, cy = size // 2, size // 2

        # Outer dark cyber disc
        draw.ellipse((8, 8, size - 8, size - 8), fill=(4, 14, 24, 255), outline=(0, 243, 255, 255), width=6)
        # Secondary segmented ring
        draw.ellipse((28, 28, size - 28, size - 28), outline=(0, 168, 204, 220), width=4)
        # 8 glowing reactor coils
        import math
        for i in range(8):
            ang = i * (math.pi / 4.0)
            x1 = cx + 48 * math.cos(ang)
            y1 = cy + 48 * math.sin(ang)
            x2 = cx + 88 * math.cos(ang)
            y2 = cy + 88 * math.sin(ang)
            draw.line((x1, y1, x2, y2), fill=(0, 243, 255, 240), width=10)
        # Inner core ring & white-hot plasma center
        draw.ellipse((68, 68, size - 68, size - 68), fill=(0, 119, 182, 230), outline=(0, 243, 255, 255), width=5)
        draw.ellipse((94, 94, size - 94, size - 94), fill=(224, 252, 255, 255))

        img.save(str(icon_path), format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
        return icon_path.exists()
    except Exception:
        return False


def create_desktop_shortcut() -> tuple[bool, str]:
    """Creates a Windows Desktop .lnk shortcut for JARVIS with a custom Arc Reactor icon."""
    try:
        desktop = get_desktop_dir()
        lnk_path = desktop / "JARVIS.lnk"
        base_dir = Path(__file__).resolve().parent
        main_py = base_dir / "main.py"
        icon_path = base_dir / "assets" / "jarvis_icon.ico"
        has_icon = icon_path.exists() or generate_jarvis_icon(icon_path)

        # Use pythonw.exe if available so no command prompt window flashes
        py_exe = sys.executable
        pyw_exe = Path(py_exe).parent / "pythonw.exe"
        target_exe = str(pyw_exe) if pyw_exe.exists() else py_exe

        icon_line = f"$Shortcut.IconLocation = '{str(icon_path)},0'" if has_icon else ""

        # PowerShell WScript.Shell command
        ps_script = f"""
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut('{str(lnk_path)}')
$Shortcut.TargetPath = '{target_exe}'
$Shortcut.Arguments = '"{str(main_py)}"'
$Shortcut.WorkingDirectory = '{str(base_dir)}'
$Shortcut.Description = 'JARVIS Autonomous AI Assistant (By Soumya Shrichandani)'
{icon_line}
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
