"""
JARVIS - Optical Vision & Screen Interaction Engine
Multimodal screen inspection (Gemini Vision) + GUI automation (click, type, hotkey, scroll)
capable of seeing elements on the screen and interacting with them directly.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from PIL import Image

from config import get_user_name, load_config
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
        time.sleep(0.3)
        ret, frame = cap.read()
        cap.release()
        if ret and frame is not None:
            out_path = TEMP_DIR / "webcam_capture.jpg"
            cv2.imwrite(str(out_path), frame)
            return str(out_path)
    except Exception as exc:
        print(f"[ScreenVision] Webcam error: {exc}")
    return None


def _compress_image_to_jpeg(image_path: str) -> bytes:
    """Compresses image to 1280x720 JPEG for fast multimodal Vision API calls."""
    with Image.open(image_path) as im:
        rgb = im.convert("RGB")
        rgb.thumbnail((1280, 720), Image.BILINEAR)
        import io
        buf = io.BytesIO()
        rgb.save(buf, format="JPEG", quality=82)
        return buf.getvalue()


def _get_open_windows_fallback() -> str:
    """Returns active and visible window titles on Windows when offline/no API key."""
    try:
        import win32gui
        fg = win32gui.GetWindowText(win32gui.GetForegroundWindow()).strip()
        titles = []
        def _cb(hwnd, _):
            if win32gui.IsWindowVisible(hwnd):
                t = win32gui.GetWindowText(hwnd).strip()
                if t and t not in titles and len(t) > 1:
                    titles.append(t)
        win32gui.EnumWindows(_cb, None)
        top = ", ".join(titles[:6]) if titles else "Desktop"
        if fg:
            return f"Currently focused on '{fg}'. Visible windows: {top}."
        return f"Visible windows on screen: {top}."
    except Exception:
        return "Screen captured, but no Vision API key is configured to read it."


def _analyze_image_with_vision(image_path: str, prompt: str) -> Optional[str]:
    """Sends a compressed JPEG frame to Gemini Vision for fast multimodal analysis."""
    cfg = load_config()
    api_key = cfg.get("providers", {}).get("gemini_api_key") or os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        return None

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        img_bytes = _compress_image_to_jpeg(image_path)

        for model_name in ("gemini-2.5-flash", "gemini-2.0-flash", "gemini-flash-latest"):
            try:
                res = client.models.generate_content(
                    model=model_name,
                    contents=[
                        types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg"),
                        prompt,
                    ],
                )
                if res.text:
                    return res.text.strip()
            except Exception as exc:
                print(f"[ScreenVision] Vision model {model_name} failed: {exc}")
                continue
    except Exception as exc:
        print(f"[ScreenVision] Vision client error: {exc}")
    return None


def _locate_element_on_screen(target: str) -> Optional[Tuple[int, int, str]]:
    """
    Captures screen and asks Gemini Vision for normalized [x, y] (0-1000) of `target`.
    Returns (pixel_x, pixel_y, reason) or None.
    """
    img_path = capture_screen_image()
    if not img_path:
        return None

    prompt = (
        f"Look at this desktop screenshot. Find the UI element described as: '{target}'.\n"
        "Respond ONLY with a valid JSON object using 0-1000 normalized coordinates where "
        "(0,0) is top-left and (1000,1000) is bottom-right:\n"
        '{"found": true, "x": <0-1000>, "y": <0-1000>, "label": "<what you found>"}\n'
        'If it is not visible on screen, respond: {"found": false, "label": "not visible"}'
    )
    raw = _analyze_image_with_vision(img_path, prompt)
    if not raw:
        return None

    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
        if not data.get("found"):
            return None
        nx = float(data["x"])
        ny = float(data["y"])
        with Image.open(img_path) as im:
            sw, sh = im.size
        px = int(max(0, min(sw - 1, (nx / 1000.0) * sw)))
        py = int(max(0, min(sh - 1, (ny / 1000.0) * sh)))
        return (px, py, str(data.get("label", target)))
    except Exception as exc:
        print(f"[ScreenVision] Coordinate parse error: {exc}")
        return None


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def screen_vision(source: str = "screen", question: str = "") -> ToolExecutionResult:
    """
    Captures and visually analyzes the desktop screen or webcam using multimodal AI.
    """
    user = get_user_name()
    src = source.lower().strip()

    if src in ("screen", "desktop", "display"):
        path = capture_screen_image()
        if not path or not os.path.exists(path):
            return ToolExecutionResult(status="failed", message="Failed to capture desktop screen.")

        prompt = question.strip() or (
            "Briefly describe what is currently open and visible on this computer screen "
            "in 2-3 natural, helpful sentences."
        )
        analysis = _analyze_image_with_vision(path, prompt)
        if analysis:
            return ToolExecutionResult(
                status="done",
                message=analysis,
                data={"image_path": path, "type": "screen", "analysis": analysis}
            )
        fallback_info = _get_open_windows_fallback()
        return ToolExecutionResult(
            status="done",
            message=f"{fallback_info} (Add your Gemini API key in Settings for full visual reading, {user}.)",
            data={"image_path": path, "type": "screen"}
        )

    elif src in ("camera", "webcam"):
        path = capture_webcam_image()
        if not path or not os.path.exists(path):
            return ToolExecutionResult(status="failed", message="Could not access the webcam.")
        if question.strip():
            analysis = _analyze_image_with_vision(path, question.strip())
            if analysis:
                return ToolExecutionResult(
                    status="done",
                    message=analysis,
                    data={"image_path": path, "type": "camera", "analysis": analysis}
                )
        size_kb = round(os.path.getsize(path) / 1024, 1)
        return ToolExecutionResult(
            status="done",
            message=f"Webcam snapshot captured ({size_kb} KB), {user}.",
            data={"image_path": path, "type": "camera"}
        )

    return ToolExecutionResult(status="failed", message=f"Unknown vision sensor: '{source}'")


def screen_interact(
    action: str = "click",
    target: str = "",
    text: str = "",
    x: Optional[int] = None,
    y: Optional[int] = None,
    keys: str = "",
    amount: int = 0,
    press_enter: bool = False
) -> ToolExecutionResult:
    """
    Sees the screen and performs direct mouse/keyboard interactions:
      - 'click', 'double_click', 'right_click': clicks on `target` (via Gemini Vision) or (x, y).
      - 'type': optionally clicks `target` first, then types `text` (and Enter if `press_enter=True`).
      - 'hotkey' / 'press': presses key or combo like 'ctrl+c', 'alt+tab', 'enter'.
      - 'scroll': scrolls up (positive amount) or down (negative amount).
    """
    import pyautogui
    pyautogui.FAILSAFE = False
    user = get_user_name()
    act = action.lower().strip()

    if act in ("click", "left_click", "double_click", "right_click"):
        px, py, label = None, None, target
        if x is not None and y is not None:
            px, py = int(x), int(y)
        elif target.strip():
            loc = _locate_element_on_screen(target.strip())
            if not loc:
                return ToolExecutionResult(
                    status="failed",
                    message=f"I looked at the screen but couldn't spot '{target}', {user}."
                )
            px, py, label = loc
        else:
            return ToolExecutionResult(status="failed", message="Tell me what to click on screen.")

        pyautogui.moveTo(px, py, duration=0.2)
        if act == "double_click":
            pyautogui.doubleClick(px, py)
        elif act == "right_click":
            pyautogui.rightClick(px, py)
        else:
            pyautogui.click(px, py)

        return ToolExecutionResult(
            status="done",
            message=f"Clicked on {label} at ({px}, {py}), {user}.",
            data={"x": px, "y": py, "target": label}
        )

    elif act in ("type", "write", "input"):
        if not text:
            return ToolExecutionResult(status="failed", message="No text provided to type.")
        if target.strip():
            loc = _locate_element_on_screen(target.strip())
            if loc:
                pyautogui.click(loc[0], loc[1])
                time.sleep(0.15)
        pyautogui.write(text, interval=0.02)
        if press_enter:
            pyautogui.press("enter")
        return ToolExecutionResult(
            status="done",
            message=f"Typed '{text}' on screen, {user}.",
            data={"text": text}
        )

    elif act in ("hotkey", "press", "key"):
        combo = (keys or target or text).lower().strip()
        if not combo:
            return ToolExecutionResult(status="failed", message="No key or hotkey specified.")
        parts = [p.strip() for p in re.split(r"[+\s]+", combo) if p.strip()]
        if len(parts) > 1:
            pyautogui.hotkey(*parts)
        else:
            pyautogui.press(parts[0])
        return ToolExecutionResult(
            status="done",
            message=f"Pressed {combo}, {user}."
        )

    elif act == "scroll":
        scroll_amt = int(amount) if amount != 0 else -400
        pyautogui.scroll(scroll_amt)
        direction = "up" if scroll_amt > 0 else "down"
        return ToolExecutionResult(
            status="done",
            message=f"Scrolled {direction}, {user}."
        )

    return ToolExecutionResult(status="failed", message=f"Unknown screen action: '{action}'")


TOOL_DEFINITION = [
    {
        "name": "screen_vision",
        "description": "Captures and visually reads/analyzes what is currently on the user's screen or webcam using AI vision.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "source": {
                    "type": "STRING",
                    "description": "Visual input source: 'screen' or 'camera'"
                },
                "question": {
                    "type": "STRING",
                    "description": "What to look for or answer about the screen"
                }
            },
            "required": ["source"]
        },
        "handler": screen_vision
    },
    {
        "name": "screen_interact",
        "description": (
            "Looks at the screen and clicks UI elements, types text into fields, presses hotkeys, or scrolls. "
            "Use whenever the user asks to click something on screen, type in a box, scroll, or interact with any visible window."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {
                    "type": "STRING",
                    "description": "Action: 'click', 'double_click', 'right_click', 'type', 'hotkey', 'scroll'"
                },
                "target": {
                    "type": "STRING",
                    "description": "Visual description of the button/input/element on screen to click (e.g. 'Chrome address bar', 'Play button')"
                },
                "text": {
                    "type": "STRING",
                    "description": "Text to type when action is 'type'"
                },
                "keys": {
                    "type": "STRING",
                    "description": "Key or hotkey combo (e.g. 'ctrl+c', 'enter', 'alt+tab') when action is 'hotkey'"
                },
                "amount": {
                    "type": "INTEGER",
                    "description": "Scroll amount (positive=up, negative=down) when action is 'scroll'"
                },
                "press_enter": {
                    "type": "BOOLEAN",
                    "description": "Press Enter after typing"
                }
            },
            "required": ["action"]
        },
        "handler": screen_interact
    }
]
