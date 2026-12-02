"""
JARVIS - Smart Sentinel (Advanced Protection Mode) Runner
Standalone launcher for the AI Anti-Shoulder Surfer, Frosted Privacy Shield & Walk-Away Auto-Locker.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

import sys
from pathlib import Path

# Set up paths
base_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(base_dir))

from sentinel.controller import SentinelController

if __name__ == "__main__":
    try:
        app = SentinelController()
        app.run()
    except Exception as exc:
        print(f"[AdvancedProtection] Fatal error: {exc}")
        sys.exit(1)
