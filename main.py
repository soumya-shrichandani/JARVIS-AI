"""
JARVIS - The Pinnacle Autonomous AI Assistant
Cross-Platform Voice, Vision, and Autonomous Computer Governance System.

=========================================================================================
>> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
=========================================================================================
"""

from __future__ import annotations

import os
import platform
import subprocess
import sys
import threading
import time
from pathlib import Path

# ── Force UTF-8 Console Streams for Unicode and Emojis ──────────────────────────
for stream_name in ("stdout", "stderr"):
    stream = getattr(sys, stream_name, None)
    if stream is not None and hasattr(stream, "reconfigure"):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

# ── Suppress Windows Subprocess Console Popups ─────────────────────────────────
if platform.system() == "Windows":
    _OrigPopen = subprocess.Popen

    class _SilentPopen(_OrigPopen):
        def __init__(self, args, **kwargs):
            kwargs["creationflags"] = kwargs.get("creationflags", 0) | subprocess.CREATE_NO_WINDOW
            kwargs.pop("startupinfo", None)
            super().__init__(args, **kwargs)

    subprocess.Popen = _SilentPopen

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication

from config import load_config
from core.engine import GLOBAL_ENGINE
from dashboard.server import get_local_ip, start_dashboard_server
from gui.app_window import MainWindow

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def print_welcome_banner() -> None:
    banner = r"""
     ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
     ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
     ██║███████║██████╔╝██║   ██║██║███████╗
     ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
██╗  ██║██║  ██║██║  ██║ ╚████╔╝ ██║███████║
╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
    """
    print(banner)
    print("  " + "=" * 65)
    print("  >> WATERMARK: Made by - Soumya shrichandani | JARVIS System <<")
    print("  " + "=" * 65 + "\n")


def main() -> None:
    print_welcome_banner()
    cfg = load_config()

    # 1. Start Remote Mobile Dashboard
    if cfg.get("remote_dashboard", {}).get("enabled", True):
        port = cfg.get("remote_dashboard", {}).get("port", 8080)
        local_ip = get_local_ip()
        start_dashboard_server(host="0.0.0.0", port=port)
        print(f"[Remote Dashboard] Live at http://localhost:{port} (LAN: http://{local_ip}:{port})")

    # 2. Initialize Qt Application
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # 3. Build & Show Holographic MainWindow
    window = MainWindow()
    window.show()

    # 4. Spin up Central Engine
    threading.Thread(target=GLOBAL_ENGINE.start, daemon=True).start()

    # 5. Execute Event Loop
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
