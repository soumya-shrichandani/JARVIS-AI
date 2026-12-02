#!/usr/bin/env python3
"""
JARVIS - Interactive CLI Repository Navigator & Terminal Dashboard
=========================================================================================
>> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
=========================================================================================

An interactive command-line companion for inspecting system health, testing audio/voice,
reviewing architectural specifications, and launching JARVIS subroutines.
"""

from __future__ import annotations

import os
import platform
import subprocess
import sys
import time
from pathlib import Path

# Force UTF-8 on Windows console
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parent

BANNER = r"""
     ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
     ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
     ██║███████║██████╔╝██║   ██║██║███████╗
     ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
██╗  ██║██║  ██║██║  ██║ ╚████╔╝ ██║███████║
╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
"""

WATERMARK = """
=========================================================================================
>> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
=========================================================================================
"""


def clear_screen() -> None:
    os.system("cls" if platform.system() == "Windows" else "clear")


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def run_diagnostics() -> None:
    """Performs pre-flight inspection of dependencies and environment."""
    print("\n🔍 EXECUTING SYSTEM DIAGNOSTICS & PRE-FLIGHT CHECKLIST...")
    print("-" * 70)

    # 1. Python Version
    py_ver = sys.version.split()[0]
    print(f"  [✓] Python Interpreter: {py_ver} ({platform.system()} {platform.architecture()[0]})")

    # 2. Check Core Modules
    modules = [
        ("PyQt6", "Futuristic Holographic GUI Framework"),
        ("sounddevice", "Low-latency Acoustic Audio I/O"),
        ("speech_recognition", "Speech-to-Text Audio Recognition"),
        ("pyttsx3", "Offline Native Speech Synthesis"),
        ("fastapi", "Remote Smartphone Command Dashboard"),
        ("psutil", "Hardware Telemetry Probes"),
        ("PIL", "Optical Screen Vision (Pillow)"),
        ("requests", "Web Intelligence & API Gateway"),
        ("bs4", "Web Scraper & Citation Verifier (BeautifulSoup)")
    ]

    for mod_name, desc in modules:
        try:
            __import__(mod_name)
            print(f"  [✓] {mod_name:<20} : Ready ({desc})")
        except ImportError:
            print(f"  [✗] {mod_name:<20} : MISSING (pip install {mod_name})")

    # 3. Check Hardware Telemetry
    try:
        from actions.system_telemetry import get_telemetry_snapshot
        snap = get_telemetry_snapshot()
        print(f"\n  [⚡] Live Telemetry   : CPU {snap['cpu_percent']}% | RAM {snap['ram_percent']}% | Disk C: {snap['disk_percent']}%")
        print(f"  [⚡] Dedicated GPU    : {snap['gpu']['name']} (Load: {snap['gpu']['load']}%)")
    except Exception as exc:
        print(f"  [!] Telemetry probe notice: {exc}")

    # 4. Check Action Registry
    try:
        from core.action_registry import GLOBAL_REGISTRY
        count = GLOBAL_REGISTRY.discover_all()
        print(f"  [⚡] Tool Registry    : {count} Autonomous Actions & Plugins Armed")
    except Exception as exc:
        print(f"  [!] Registry discovery notice: {exc}")

    print("-" * 70)
    print("Diagnostics complete. Systems operational.\n")


def test_speech() -> None:
    """Tests vocal speech synthesis."""
    print("\n🔊 Testing speech synthesis engine...")
    try:
        from core.voice_engine import GLOBAL_VOICE
        print("Speaking: 'All systems verified. J.A.R.V.I.S. JARVIS online, Sir.'")
        GLOBAL_VOICE.speak("All systems verified. J.A.R.V.I.S. JARVIS online, Sir.", priority=True)
        time.sleep(3.5)
        print("Speech test concluded successfully.")
    except Exception as exc:
        print(f"Speech test error: {exc}")


def launch_full_gui() -> None:
    """Launches the primary PyQt6 HUD application."""
    print("\n🚀 Launching JARVIS Tactical Command Deck...")
    main_py = BASE_DIR / "main.py"
    subprocess.Popen([sys.executable, str(main_py)])


def launch_mobile_bridge() -> None:
    """Launches standalone FastAPI mobile bridge server."""
    print("\n📱 Booting Remote Smartphone Web Dashboard Bridge...")
    from dashboard.server import get_local_ip, start_dashboard_server
    ip = get_local_ip()
    port = 8080
    start_dashboard_server(host="0.0.0.0", port=port)
    print(f"\n[✓] Mobile Bridge Live!")
    print(f"    Local  : http://localhost:{port}")
    print(f"    Network: http://{ip}:{port}")
    print("\nOpen this address on your smartphone or browser. Press Ctrl+C to stop.\n")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Mobile Bridge halted.")


def generate_desktop_shortcut() -> None:
    """Invokes create_shortcut.py to create Windows Desktop shortcut."""
    print("\n📌 Generating Windows Desktop Shortcut (.lnk)...")
    try:
        from create_shortcut import create_desktop_shortcut
        success, msg = create_desktop_shortcut()
        if success:
            print(f"  [✓] {msg}")
        else:
            print(f"  [✗] {msg}")
    except Exception as exc:
        print(f"  [!] Shortcut generator error: {exc}")
    input("Press Enter to continue...")


def show_architecture() -> None:
    """Displays system architecture and feature matrix."""
    print("""
=========================================================================================
🏛️ J.A.R.V.I.S. AUTONOMOUS AI - SYSTEM ARCHITECTURE MATRIX
=========================================================================================

1. ⚡ 3D GYROSCOPIC CYBER CORE HUD & COMMAND DECK
   - Real-time 60 FPS pure Qt software vector canvas (no heavy GPU/OpenGL overhead)
   - Multi-axis rotating gyroscopic perspective rings
   - Dynamic acoustic plasma core expansion reacting to microphone & TTS speech visemes
   - High-contrast neon oscilloscope waveform & 32-bar spectrum equalizer
   - Quick-action tactical dock (Listen, Mute, Gesture, Screen Scan, Optical Cam, Undo)

2. 🤖 FLOATING DESKTOP AI COMPANION ORB
   - Always-on-top translucent holographic orb (140x160 px)
   - Stays on screen when the main HUD is minimized with acoustic pulsation
   - Inline toggleable quick command bar and right-click tactical context menu
   - Double-click to instantly restore the full cyber command center

3. 🖐️ MEDIAPIPE AI HAND GESTURE & AIR-CANVAS (v3.4)
   - 21-landmark neural tracking pipeline with adaptive smoothing
   - Custom Sleep/Wake gesture (Thumbs-Up held 0.8s) for freezing/unfreezing input
   - GTA V radial color selection wheel and multi-point spline drawing
   - Desktop transparent overlay mode and keyboard hotkeys (1-5)

4. 🎨 5-PALETTE CYBER THEME ENGINE
   - Cyber Arc Cyan, Apex Titanium Gold, Neon Crimson, Quantum Violet, Matrix Emerald
   - Dynamic QSS generation with real-time switching without app restart

5. 🧠 UNIFIED MULTI-PROVIDER LLM MATRIX
   - Google Gemini 2.5 / 3.8 / Live Native Streaming
   - OpenAI (GPT-4o), Anthropic (Claude 3.5), DeepSeek (R1/V3), Groq (Llama-3.3-70b)
   - Local Edge AI: Ollama & LM Studio (100% offline, zero cloud dependency)
   - Autonomous Function Calling loop with automatic argument injection

6. 🔬 AUTONOMOUS DEEP RESEARCH LABORATORY
   - Formulates targeted research questions from open user requests
   - Multi-source web crawling via DuckDuckGo and HTML parsers
   - Quote verification engine: extracts verbatim sentences from sources
   - Generates cited executive intelligence reports in reports/

7. 🛡️ CRITICAL ACTION SAFETY GATE & UNDO ENGINE
   - Human-in-the-loop authorization modal for irreversible operations (shutdown, format, wipe)
   - Recoverable file deletions via Recycle Bin (Send2Trash)
   - In-memory rollback stack for instant command reversal ('undo last action')

8. 📊 REAL-TIME HARDWARE TELEMETRY & THREAD MONITORS
   - Circular radial gauges: CPU, RAM, Disk C:, Dedicated GPU
   - Per-core thread load monitoring, battery life, and storage capacity

9. 📱 WIRELESS SMARTPHONE REMOTE BRIDGE
   - FastAPI + WebSockets real-time server on port 8080
   - Mobile-first responsive Cyberpunk HUD (control JARVIS from your phone over Wi-Fi)

10. ⚡ 30 AUTONOMOUS TOOLS SUITE
    - Instant Zero-Network Local Engine (<1 ms) for power, files, volume, and app launches
    - Cognitive hybrid agents for coding, document inspection, and web automation

=========================================================================================
>> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
=========================================================================================
""")


def main_menu() -> None:
    while True:
        clear_screen()
        print(BANNER)
        print(WATERMARK)
        print("  [1] 🚀 Launch Primary JARVIS Holographic GUI")
        print("  [2] 🔍 Run System Diagnostics & Dependency Audit")
        print("  [3] 🔊 Test Voice Synthesis (TTS)")
        print("  [4] 📱 Launch Standalone Remote Smartphone Dashboard")
        print("  [5] 🏛️ View Architectural Documentation & Feature Matrix")
        print("  [6] 📌 Create Windows Desktop Shortcut (.lnk)")
        print("  [7] 🚪 Exit")
        print("\n" + "-" * 70)

        choice = input("Select an option [1-7]: ").strip()

        if choice == "1":
            launch_full_gui()
            break
        elif choice == "2":
            run_diagnostics()
            input("Press Enter to continue...")
        elif choice == "3":
            test_speech()
            input("Press Enter to continue...")
        elif choice == "4":
            launch_mobile_bridge()
        elif choice == "5":
            show_architecture()
            input("Press Enter to continue...")
        elif choice == "6":
            generate_desktop_shortcut()
        elif choice == "7":
            print("\nExiting. At your service, Sir.\n")
            break


if __name__ == "__main__":
    main_menu()
