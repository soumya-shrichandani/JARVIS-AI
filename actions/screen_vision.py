"""
JARVIS - Optical Vision & Screen Inspection Engine
Multi-source visual sensor capture for desktop screen, active window inspection, and webcam snapshots.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import base64
import os
import platform
import time
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from PIL import Image

from core.action_registry import ToolExecutionResult

TEMP_DIR = Path(__file__).resolve().parent.parent / "config" / "temp"
TEMP_DIR.mkdir(parents=True, exist_ok=True)


def capture_screen_image() -> Optional[str]:
    """Captures primary desktop display and saves to local temporary file."""
    try:
        import mss
        with mss.mss() as sct:
            monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
            sct_img = sct.grab(monitor)
            img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
            out_path = TEMP_DIR / "screen_capture.png"
            img.save(out_path, format="PNG")
            return str(out_path)
    except Exception:
        try:
            from PIL import ImageGrab
            img = ImageGrab.grab()
            out_path = TEMP_DIR / "screen_capture.png"
            img.save(out_path, format="PNG")
            return str(out_path)
        except Exception as exc:
            print(f"[ScreenVision] Screen capture error: {exc}")
            return None


def capture_webcam_image() -> Optional[str]:
    """Captures a single frame from the primary optical camera."""
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return None
        time.sleep(0.3)  # Camera warm up
        ret, frame = cap.read()
        cap.release()
        if ret and frame is not None:
            out_path = TEMP_DIR / "webcam_capture.jpg"
            cv2.imwrite(str(out_path), frame)
            return str(out_path)
    except Exception as exc:
        print(f"[ScreenVision] Webcam error: {exc}")
    return None


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def screen_vision(source: str = "screen") -> ToolExecutionResult:
    """
    Captures visual frame from desktop screen or optical webcam.
    source: 'screen' or 'camera'
    """
    src = source.lower().strip()
    if src in ("screen", "desktop", "display"):
        path = capture_screen_image()
        if path and os.path.exists(path):
            size_kb = round(os.path.getsize(path) / 1024, 1)
            return ToolExecutionResult(
                status="done",
                message=f"Screen frame captured ({size_kb} KB) and queued for visual analysis, Sir.",
                data={"image_path": path, "type": "screen"}
            )
        return ToolExecutionResult(status="failed", message="Failed to capture desktop screen image.")

    elif src in ("camera", "webcam"):
        path = capture_webcam_image()
        if path and os.path.exists(path):
            size_kb = round(os.path.getsize(path) / 1024, 1)
            return ToolExecutionResult(
                status="done",
                message=f"Optical webcam frame captured ({size_kb} KB), Sir.",
                data={"image_path": path, "type": "camera"}
            )
        return ToolExecutionResult(status="failed", message="Unable to initialize optical webcam sensor.")

    return ToolExecutionResult(status="failed", message=f"Unknown vision sensor: '{source}'")


TOOL_DEFINITION = {
    "name": "screen_vision",
    "description": "Captures optical frames from the user's screen or webcam for visual analysis.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "source": {
                "type": "STRING",
                "description": "Visual input source: 'screen' or 'camera'"
            }
        },
        "required": ["source"]
    },
    "handler": screen_vision
}
