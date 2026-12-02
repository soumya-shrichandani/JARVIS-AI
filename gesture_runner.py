"""
JARVIS - AI Hand Gesture Workstation Runner
Standalone launcher for the MediaPipe + OpenCV Hand Tracking & Air-Canvas Workstation.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

import sys
import os
from pathlib import Path

# Set up paths
base_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(base_dir))

from gesture_v3.core.system import SystemController

if __name__ == "__main__":
    try:
        app = SystemController()
        app.run()
    except Exception as exc:
        print(f"[HandGesture] Fatal error: {exc}")
        sys.exit(1)
