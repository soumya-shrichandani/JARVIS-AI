"""
JARVIS - Autonomous Routines & Briefings Engine
Coordinates daily morning briefings, automated system diagnostics, and proactive check-ins.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import time
from datetime import datetime
from typing import Any, Dict

from actions.system_telemetry import get_telemetry_snapshot
from actions.web_intel import get_live_weather, search_web
from core.action_registry import ToolExecutionResult


def generate_morning_briefing(city: str = "") -> ToolExecutionResult:
    """Compiles an elegant executive morning briefing."""
    now = datetime.now()
    time_str = now.strftime("%I:%M %p")
    date_str = now.strftime("%A, %B %d")

    # Fetch weather
    weather = get_live_weather(city)
    w_desc = f"{weather['condition']}, {weather['temp_c']}°C"

    # Fetch top headlines
    news_items = search_web("top global news today", max_results=3)
    headlines = [f"• {item['title']}" for item in news_items] if news_items else ["• Global communications nominal."]

    # Telemetry snapshot
    tele = get_telemetry_snapshot()
    cpu_p = tele["cpu_percent"]
    ram_p = tele["ram_percent"]

    briefing = (
        f"Good day, Sir. The current time is {time_str} on {date_str}.\n\n"
        f"🌤️ Weather in {weather['location']}: {w_desc}.\n\n"
        f"📰 Executive News Briefing:\n" + "\n".join(headlines) + "\n\n"
        f"⚡ Hardware Status: CPU load is at {cpu_p}%, memory allocation is at {ram_p}%. "
        f"All JARVIS subroutines are online and standing by."
    )

    return ToolExecutionResult(
        status="done",
        message=briefing,
        data={"time": time_str, "weather": weather, "headlines": headlines}
    )


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def routines(routine_type: str, city: str = "") -> ToolExecutionResult:
    """
    Executes automated routines: 'morning_briefing', 'health_check'
    """
    r_type = routine_type.lower().strip()
    if r_type in ("morning_briefing", "briefing", "daily_summary"):
        return generate_morning_briefing(city)
    elif r_type in ("health_check", "diagnostic"):
        tele = get_telemetry_snapshot()
        msg = f"System Diagnostic: CPU {tele['cpu_percent']}%, RAM {tele['ram_percent']}%, Disk free {tele['disk_free_gb']} GB. Systems fully optimal, Sir."
        return ToolExecutionResult(status="done", message=msg, data=tele)

    return ToolExecutionResult(status="failed", message=f"Unknown routine type: '{routine_type}'")


TOOL_DEFINITION = {
    "name": "routines",
    "description": "Runs daily executive morning briefings, schedules, or comprehensive system health checks.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "routine_type": {
                "type": "STRING",
                "description": "Routine to trigger: 'morning_briefing' or 'health_check'"
            },
            "city": {
                "type": "STRING",
                "description": "Optional city for weather forecast"
            }
        },
        "required": ["routine_type"]
    },
    "handler": routines
}
