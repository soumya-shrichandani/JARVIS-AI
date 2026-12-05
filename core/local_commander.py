"""
JARVIS - Instant Local Command Dispatcher (Zero Network / Zero Lag)
Intercepts all operating system, file management, application control, volume, brightness,
hand gesture workstation, persistent memory, and power commands instantly without touching external networks or language models.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import re
import time
from datetime import datetime
from typing import Callable, Dict, Optional, Tuple

from config import get_user_name
from core.action_registry import GLOBAL_REGISTRY, ToolExecutionResult
from core.memory_matrix import GLOBAL_MEMORY


def try_handle_local_command(
    text: str,
    tool_cb: Optional[Callable[[str, Dict, ToolExecutionResult], None]] = None
) -> Optional[Tuple[str, str, ToolExecutionResult]]:
    """
    Checks if user text matches an offline OS or hardware task.
    Returns: (spoken_reply, tool_name, ToolExecutionResult) or None if conversational inquiry.
    """
    if not text:
        return None

    raw = text.strip()
    low = raw.lower()

    # Normalize by stripping wake phrases and conversational filler prefixes
    clean = re.sub(r"^(?:hey\s+|ok\s+|hi\s+|hello\s+)?jarvis\s*[,:\-]?\s*", "", low)
    clean = re.sub(r"^(?:can\s+you\s+|could\s+you\s+|please\s+|would\s+you\s+|kindly\s+|i\s+want\s+you\s+to\s+|i\s+want\s+to\s+|just\s+)+", "", clean)
    clean = clean.strip()

    # ── 0. CREATOR & DEVELOPER IDENTITY ──────────────────────────────────────────
    if any(p in clean for p in (
        "who made you", "who is your developer", "who is your creator",
        "who created you", "who is your father", "who is your dad",
        "who built you", "who designed you", "who programmed you"
    )):
        msg = "Soumya Shrichandani is my developer dad. He engineered my core systems, neural matrix, and autonomous capabilities."
        res = ToolExecutionResult(status="done", message=msg, data={"creator": "Soumya Shrichandani"})
        return (msg, "creator_identity", res)

    # ── 0b. INSTANT CONVERSATIONAL GREETINGS (< 1 ms) ────────────────────────────
    if clean in ("hi", "hello", "hey", "hii", "yo", "sup", "jarvis"):
        msg = f"Hey {get_user_name()}, what's on your mind?"
        return (msg, "instant_chat", ToolExecutionResult(status="done", message=msg))

    if clean in ("how are you", "how are you doing", "how r u", "whats up", "what's up", "kaise ho"):
        msg = f"All systems are running smoothly, {get_user_name()}. Ready whenever you are!"
        return (msg, "instant_chat", ToolExecutionResult(status="done", message=msg))

    if clean in ("good morning", "morning"):
        msg = f"Good morning, {get_user_name()}! Ready to get things moving."
        return (msg, "instant_chat", ToolExecutionResult(status="done", message=msg))

    if clean in ("good afternoon", "good evening", "good night"):
        msg = f"{clean.title()}, {get_user_name()}! How can I help?"
        return (msg, "instant_chat", ToolExecutionResult(status="done", message=msg))

    if clean in ("thank you", "thanks", "thnx", "ty", "shukriya"):
        msg = f"Anytime, {get_user_name()}!"
        return (msg, "instant_chat", ToolExecutionResult(status="done", message=msg))

    if clean in ("who are you", "what is your name", "what's your name"):
        msg = f"I'm Jarvis, your autonomous personal assistant, built by Soumya Shrichandani."
        return (msg, "instant_chat", ToolExecutionResult(status="done", message=msg))

    # ── 1. SYSTEM POWER & SECURITY ───────────────────────────────────────────────
    if any(p in clean for p in ("cancel shutdown", "abort shutdown", "stop shutdown")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "cancel_shutdown"})
        if tool_cb:
            tool_cb("computer_control", {"command": "cancel_shutdown"}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("shutdown", "shut down", "power off", "turn off the pc", "turn off the computer", "turn off computer")):
        sec_match = re.search(r"in\s+(\d+)\s*(?:seconds|secs|s)", clean)
        delay = int(sec_match.group(1)) if sec_match else 0
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "shutdown", "delay_seconds": delay})
        if tool_cb:
            tool_cb("computer_control", {"command": "shutdown"}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("restart", "reboot", "restart pc", "restart the computer")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "restart"})
        if tool_cb:
            tool_cb("computer_control", {"command": "restart"}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("lock screen", "lock pc", "lock the computer", "lock workstation")) or clean == "lock":
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "lock_screen"})
        if tool_cb:
            tool_cb("computer_control", {"command": "lock_screen"}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("sleep", "hibernate", "standby mode", "put computer to sleep")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "sleep"})
        if tool_cb:
            tool_cb("computer_control", {"command": "sleep"}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("log off", "sign out", "sign off")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "logoff"})
        if tool_cb:
            tool_cb("computer_control", {"command": "logoff"}, res)
        return (res.message, "computer_control", res)

    # ── 2. AUDIO & VOLUME CONTROL ───────────────────────────────────────────────
    vol_num_match = re.search(r"(?:volume|sound)\s+(?:to\s+)?(\d{1,3})", clean)
    if vol_num_match:
        val = int(vol_num_match.group(1))
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "set_volume", "value": val})
        if tool_cb:
            tool_cb("computer_control", {"command": "set_volume", "value": val}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("volume up", "increase volume", "raise volume", "louder")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "volume_up"})
        if tool_cb:
            tool_cb("computer_control", {"command": "volume_up"}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("volume down", "decrease volume", "lower volume", "quieter")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "volume_down"})
        if tool_cb:
            tool_cb("computer_control", {"command": "volume_down"}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("what is the volume", "current volume", "get volume", "check volume")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "get_volume"})
        if tool_cb:
            tool_cb("computer_control", {"command": "get_volume"}, res)
        return (res.message, "computer_control", res)

    if "unmute" in clean:
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "unmute"})
        if tool_cb:
            tool_cb("computer_control", {"command": "unmute"}, res)
        return (res.message, "computer_control", res)

    if "mute" in clean:
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "mute"})
        if tool_cb:
            tool_cb("computer_control", {"command": "mute"}, res)
        return (res.message, "computer_control", res)

    # ── 3. DISPLAY BRIGHTNESS ───────────────────────────────────────────────────
    bright_match = re.search(r"brightness\s+(?:to\s+)?(\d{1,3})", clean)
    if bright_match:
        val = int(bright_match.group(1))
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "set_brightness", "value": val})
        if tool_cb:
            tool_cb("computer_control", {"command": "set_brightness", "value": val}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("what is the brightness", "current brightness", "check brightness")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "get_brightness"})
        if tool_cb:
            tool_cb("computer_control", {"command": "get_brightness"}, res)
        return (res.message, "computer_control", res)

    # ── 4. SCREENSHOTS & DESKTOP WINDOWS ────────────────────────────────────────
    if any(p in clean for p in ("screenshot", "take a screenshot", "take screenshot", "capture screen", "capture desktop")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "take_screenshot"})
        if tool_cb:
            tool_cb("computer_control", {"command": "take_screenshot"}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("minimize all", "show desktop", "hide all windows")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "minimize_all"})
        if tool_cb:
            tool_cb("computer_control", {"command": "minimize_all"}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("restore windows", "unminimize", "show windows")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "restore_windows"})
        if tool_cb:
            tool_cb("computer_control", {"command": "restore_windows"}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("empty recycle bin", "empty trash", "clean trash", "clear recycle bin")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "empty_recycle_bin"})
        if tool_cb:
            tool_cb("computer_control", {"command": "empty_recycle_bin"}, res)
        return (res.message, "computer_control", res)

    # ── 5. MEDIA CONTROLS & SONG PLAYBACK ───────────────────────────────────────
    if any(p in clean for p in ("play music", "pause music", "media play", "media pause", "toggle music")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "media_play_pause"})
        if tool_cb:
            tool_cb("computer_control", {"command": "media_play_pause"}, res)
        return (res.message, "computer_control", res)

    play_song_match = re.search(r"^(?:play|bajao)(?:\s+(?:the\s+)?(?:song|music|video|track))?\s+(.+)$", clean)
    if play_song_match:
        song_query = play_song_match.group(1).strip()
        if song_query and song_query not in ("music", "pause", "next", "previous"):
            res = GLOBAL_REGISTRY.execute_tool("media_player", {"action": "youtube", "query": song_query})
            if tool_cb:
                tool_cb("media_player", {"action": "youtube", "query": song_query}, res)
            return (res.message, "media_player", res)

    if any(p in clean for p in ("next song", "next track", "skip song")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "media_next"})
        if tool_cb:
            tool_cb("computer_control", {"command": "media_next"}, res)
        return (res.message, "computer_control", res)

    if any(p in clean for p in ("previous song", "previous track", "last song")):
        res = GLOBAL_REGISTRY.execute_tool("computer_control", {"command": "media_prev"})
        if tool_cb:
            tool_cb("computer_control", {"command": "media_prev"}, res)
        return (res.message, "computer_control", res)

    # ── 6. TIME & DATE ──────────────────────────────────────────────────────────
    if any(p in clean for p in ("what time is it", "current time", "tell me the time", "what is the time", "time right now")):
        time_str = datetime.now().strftime("%I:%M %p")
        msg = f"It's {time_str}, {get_user_name()}."
        res = ToolExecutionResult(status="done", message=msg)
        return (msg, "system_time", res)

    if any(p in clean for p in ("what is the date", "today's date", "what day is today", "what date is today")):
        date_str = datetime.now().strftime("%A, %B %d, %Y")
        msg = f"Today is {date_str}, {get_user_name()}."
        res = ToolExecutionResult(status="done", message=msg)
        return (msg, "system_date", res)

    # ── 6b. LIVE WEATHER ────────────────────────────────────────────────────────
    weather_match = re.search(r"(?:weather|temperature|forecast)(?:\s+(?:in|of|for|at))?\s*([a-zA-Z\s]*)$", clean)
    if weather_match and any(w in clean for w in ("weather", "temperature", "forecast")):
        city = weather_match.group(1).strip()
        city = re.sub(r"\b(?:today|now|right now|currently|please)\b", "", city).strip()
        res = GLOBAL_REGISTRY.execute_tool("weather_report", {"city": city})
        if tool_cb:
            tool_cb("weather_report", {"city": city}, res)
        return (res.message, "weather_report", res)

    # ── 6c. SCREEN VISION & SCREEN INTERACTION (CLICK / SCROLL) ─────────────────
    if any(p in clean for p in (
        "what is on my screen", "what's on my screen", "whats on my screen",
        "what is on the screen", "what's on the screen", "whats on the screen",
        "see my screen", "see the screen", "look at my screen", "look at the screen",
        "read my screen", "read the screen", "describe my screen", "describe the screen",
        "check my screen", "scan screen", "capture and inspect"
    )):
        res = GLOBAL_REGISTRY.execute_tool("screen_vision", {"source": "screen", "question": clean})
        if tool_cb:
            tool_cb("screen_vision", {"source": "screen"}, res)
        return (res.message, "screen_vision", res)

    if clean in ("scroll down", "scroll up", "page down", "page up"):
        amt = 500 if "up" in clean else -500
        res = GLOBAL_REGISTRY.execute_tool("screen_interact", {"action": "scroll", "amount": amt})
        if tool_cb:
            tool_cb("screen_interact", {"action": "scroll", "amount": amt}, res)
        return (res.message, "screen_interact", res)

    click_match = re.search(r"^(double\s+click|right\s+click|click)(?:\s+on)?\s+(.+)$", clean)
    if click_match:
        act_raw = click_match.group(1).replace(" ", "_")
        target = click_match.group(2).strip()
        res = GLOBAL_REGISTRY.execute_tool("screen_interact", {"action": act_raw, "target": target})
        if tool_cb:
            tool_cb("screen_interact", {"action": act_raw, "target": target}, res)
        return (res.message, "screen_interact", res)

    # ── 7. HARDWARE TELEMETRY ───────────────────────────────────────────────────
    if any(p in clean for p in ("system status", "telemetry", "hardware status", "how much ram", "cpu load", "check battery", "diagnostics")):
        res = GLOBAL_REGISTRY.execute_tool("system_telemetry", {})
        if tool_cb:
            tool_cb("system_telemetry", {}, res)
        return (res.message, "system_telemetry", res)

    # ── 8. FILE MANAGEMENT (Locate, Open, Reveal, Read) ─────────────────────────
    locate_match = re.search(r"(?:locate|find|search for|where is)\s+(?:the\s+)?(?:file\s+|document\s+)?(.+)", clean)
    if locate_match:
        target_name = locate_match.group(1).strip()
        # Avoid false positives with web search
        if not any(w in target_name for w in ("on the web", "online", "google", "youtube", "weather", "news")):
            res = GLOBAL_REGISTRY.execute_tool("file_commander", {"action": "locate", "query": target_name})
            if tool_cb:
                tool_cb("file_commander", {"action": "locate", "query": target_name}, res)
            return (res.message, "file_commander", res)

    open_file_match = re.search(r"(?:open file|open document|open pdf)\s+(.+)", clean)
    if open_file_match:
        target_name = open_file_match.group(1).strip()
        res = GLOBAL_REGISTRY.execute_tool("file_commander", {"action": "open", "query": target_name})
        if tool_cb:
            tool_cb("file_commander", {"action": "open", "query": target_name}, res)
        return (res.message, "file_commander", res)

    reveal_match = re.search(r"(?:reveal file|show file in explorer|show in explorer)\s+(.+)", clean)
    if reveal_match:
        target_name = reveal_match.group(1).strip()
        res = GLOBAL_REGISTRY.execute_tool("file_commander", {"action": "reveal", "query": target_name})
        if tool_cb:
            tool_cb("file_commander", {"action": "reveal", "query": target_name}, res)
        return (res.message, "file_commander", res)

    read_file_match = re.search(r"(?:read file|read document)\s+(.+)", clean)
    if read_file_match:
        target_name = read_file_match.group(1).strip()
        res = GLOBAL_REGISTRY.execute_tool("file_commander", {"action": "read", "query": target_name})
        if tool_cb:
            tool_cb("file_commander", {"action": "read", "query": target_name}, res)
        return (res.message, "file_commander", res)

    # ── 9. APPLICATIONS (Launch & Close) ────────────────────────────────────────
    open_app_match = re.search(r"^(?:open|launch|start|run)(?:\s+up)?(?:\s+(?:the|an|app))?\s+([a-zA-Z0-9_\-\s\.]+)$", clean)
    if open_app_match:
        app_name = open_app_match.group(1).strip()
        if app_name not in (
            "file", "document", "pdf", "camera", "screen", "desktop",
            "gesture", "gestures", "hand gesture", "hand gestures",
            "screenshot", "weather", "song", "music", "video"
        ):
            res = GLOBAL_REGISTRY.execute_tool("app_launcher", {"action": "open", "app_name": app_name})
            if tool_cb:
                tool_cb("app_launcher", {"action": "open", "app_name": app_name}, res)
            return (res.message, "app_launcher", res)

    close_app_match = re.search(r"^(?:close|quit|kill|terminate|exit)\s+(?:the\s+)?([a-zA-Z0-9_\-\s\.]+)$", clean)
    if close_app_match:
        app_name = close_app_match.group(1).strip()
        if app_name not in ("gesture", "gestures", "hand gesture"):
            res = GLOBAL_REGISTRY.execute_tool("app_launcher", {"action": "close", "app_name": app_name})
            if tool_cb:
                tool_cb("app_launcher", {"action": "close", "app_name": app_name}, res)
            return (res.message, "app_launcher", res)

    if any(p in clean for p in ("list running apps", "running tasks", "running processes")):
        res = GLOBAL_REGISTRY.execute_tool("app_launcher", {"action": "list_running", "app_name": ""})
        if tool_cb:
            tool_cb("app_launcher", {"action": "list_running"}, res)
        return (res.message, "app_launcher", res)

    # ── 10. AI HAND GESTURE WORKSTATION ─────────────────────────────────────────
    if any(p in clean for p in (
        "activate hand gesture", "start hand gesture", "turn on hand gesture",
        "enable hand gesture", "launch hand gesture", "hand gesture mode",
        "activate hand gestures", "start hand gestures", "enable hand gestures",
        "activate gesture", "activate gestures", "turn on gestures"
    )):
        res = GLOBAL_REGISTRY.execute_tool("hand_gesture", {"action": "activate"})
        if tool_cb:
            tool_cb("hand_gesture", {"action": "activate"}, res)
        return (res.message, "hand_gesture", res)

    if any(p in clean for p in (
        "stop hand gesture", "deactivate hand gesture", "turn off hand gesture",
        "disable hand gesture", "close hand gesture", "stop hand gestures",
        "deactivate hand gestures", "disable hand gestures", "stop gesture",
        "stop gestures", "deactivate gestures"
    )):
        res = GLOBAL_REGISTRY.execute_tool("hand_gesture", {"action": "deactivate"})
        if tool_cb:
            tool_cb("hand_gesture", {"action": "deactivate"}, res)
        return (res.message, "hand_gesture", res)

    if any(p in clean for p in ("toggle hand gesture", "switch hand gesture")):
        res = GLOBAL_REGISTRY.execute_tool("hand_gesture", {"action": "toggle"})
        if tool_cb:
            tool_cb("hand_gesture", {"action": "toggle"}, res)
        return (res.message, "hand_gesture", res)

    if any(p in clean for p in ("hand gesture status", "is hand gesture running", "is hand gesture active")):
        res = GLOBAL_REGISTRY.execute_tool("hand_gesture", {"action": "status"})
        if tool_cb:
            tool_cb("hand_gesture", {"action": "status"}, res)
        return (res.message, "hand_gesture", res)

    # ── 11. PERSISTENT NEURAL MEMORY ────────────────────────────────────────────
    # Inquire about memory first: "what do you remember about me", "what are my memories", "show memories"
    if any(p in clean for p in ("what do you remember", "what are my memories", "list my memories", "show my memories", "what is in your memory", "recall my memories", "what do you know about me")):
        facts = GLOBAL_MEMORY.get_all_facts()
        if facts:
            fact_lines = [f"• {f['fact']}" for f in facts[-5:]]
            msg = f"Here is what I currently retain in long-term memory, Sir:\n" + "\n".join(fact_lines)
        else:
            msg = "My long-term memory is currently clear, Sir. Tell me anything you'd like me to remember."
        res = ToolExecutionResult(status="done", message=msg)
        return (msg, "memory_manager", res)

    # Specific recall: "what is my favorite game", "what is my preferred editor"
    what_my_match = re.search(r"what\s+is\s+my\s+([a-zA-Z0-9_\s]+)", clean)
    if what_my_match:
        item_query = what_my_match.group(1).strip()
        results = GLOBAL_MEMORY.recall(item_query)
        if results:
            msg = f"According to my memory records, Sir: {results[0]}."
            res = ToolExecutionResult(status="done", message=msg, data={"results": results})
            return (msg, "memory_manager", res)

    # Remember key-value: "remember my favorite game is GTA V", "remember my car is tesla"
    rem_kv_match = re.search(r"^(?:please\s+)?remember\s+(?:that\s+)?my\s+([a-zA-Z0-9_\s]+?)\s+(?:is|to\s+be)\s+(.+)", clean)
    if rem_kv_match:
        key = rem_kv_match.group(1).strip()
        val = rem_kv_match.group(2).strip()
        GLOBAL_MEMORY.remember(key, val)
        msg = f"Understood, Sir. I will remember that your {key} is {val}."
        res = ToolExecutionResult(status="done", message=msg, data={"key": key, "value": val})
        return (msg, "memory_manager", res)

    # Remember general fact: "remember that I need to call Alex tomorrow", "remember to submit project"
    rem_fact_match = re.search(r"^(?:please\s+)?remember\s+(?:that\s+)?(.+)", clean)
    if rem_fact_match:
        fact = rem_fact_match.group(1).strip()
        if fact and not any(w in fact for w in ("what", "where", "who", "why")):
            GLOBAL_MEMORY.add_fact(fact)
            msg = f"I have committed that to long-term memory, Sir: '{fact}'."
            res = ToolExecutionResult(status="done", message=msg, data={"fact": fact})
            return (msg, "memory_manager", res)

    # ── 12. VOICE SYNTHESIS SETTINGS ────────────────────────────────────────────
    change_voice_match = re.search(r"(?:change|switch|set)\s+voice\s+(?:to\s+)?([a-zA-Z0-9_\s]+)", clean)
    if change_voice_match:
        v_target = change_voice_match.group(1).strip().lower().replace(" ", "_")
        from core.voice_engine import GLOBAL_VOICE
        if v_target in GLOBAL_VOICE.ALT_VOICES:
            resolved_voice = GLOBAL_VOICE.ALT_VOICES[v_target]
            GLOBAL_VOICE.set_voice(resolved_voice)
            msg = f"Vocal profile adjusted to {v_target.replace('_', ' ').title()}, Sir."
            res = ToolExecutionResult(status="done", message=msg, data={"voice": resolved_voice, "alias": v_target})
            return (msg, "voice_control", res)
        else:
            for k, v in GLOBAL_VOICE.ALT_VOICES.items():
                if v_target in k:
                    GLOBAL_VOICE.set_voice(v)
                    msg = f"Vocal profile adjusted to {k.replace('_', ' ').title()}, Sir."
                    res = ToolExecutionResult(status="done", message=msg, data={"voice": v, "alias": k})
                    return (msg, "voice_control", res)

    if any(p in clean for p in ("list voices", "available voices", "show voices")):
        from core.voice_engine import GLOBAL_VOICE
        v_list = [f"• {label}" for label, _ in GLOBAL_VOICE.get_available_voices()]
        msg = "Available neural vocal models, Sir:\n" + "\n".join(v_list) + "\nYou can say 'change voice to Sonia' or 'change voice to American' at any time."
        res = ToolExecutionResult(status="done", message=msg)
        return (msg, "voice_control", res)

    # ── 13. DESKTOP SHORTCUT CREATOR ────────────────────────────────────────────
    if any(p in clean for p in ("create desktop shortcut", "add desktop shortcut", "make desktop shortcut", "create shortcut", "pin to desktop")):
        from create_shortcut import create_desktop_shortcut
        ok, msg = create_desktop_shortcut()
        if ok:
            reply = "Desktop shortcut created successfully, Sir. You can now launch JARVIS with a single click from your desktop."
        else:
            reply = f"Could not create desktop shortcut: {msg}"
        res = ToolExecutionResult(status="done" if ok else "failed", message=reply)
        return (reply, "desktop_shortcut", res)

    # Not a local offline task -> delegate to LLM / cognitive matrix
    return None
