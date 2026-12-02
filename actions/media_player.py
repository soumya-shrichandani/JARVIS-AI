"""
JARVIS - Acoustic & Video Media Synthesizer
Audio and video playback with native YouTube resolution via yt-dlp and media controls.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import os
import subprocess
import sys
import webbrowser
from pathlib import Path
from typing import Any, Dict

from core.action_registry import ToolExecutionResult


def play_youtube_stream(query: str) -> ToolExecutionResult:
    """Searches YouTube and opens or plays target stream."""
    clean_query = query.strip()
    if not clean_query:
        return ToolExecutionResult(status="failed", message="Please provide a video title or search term.")

    # Try resolving via yt-dlp first
    try:
        import yt_dlp
        ydl_opts = {
            "format": "best",
            "noplaylist": True,
            "quiet": True,
            "default_search": "ytsearch1:"
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(clean_query, download=False)
            if "entries" in info and info["entries"]:
                entry = info["entries"][0]
                url = entry.get("webpage_url") or entry.get("url")
                title = entry.get("title", clean_query)
                webbrowser.open(url)
                return ToolExecutionResult(
                    status="done",
                    message=f"Playing '{title}' on YouTube, Sir.",
                    data={"title": title, "url": url}
                )
    except Exception:
        pass

    # Direct search fallback
    search_url = f"https://www.youtube.com/results?search_query={clean_query.replace(' ', '+')}"
    webbrowser.open(search_url)
    return ToolExecutionResult(status="done", message=f"Opened YouTube search results for '{clean_query}', Sir.")


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def media_player(action: str, query: str = "", file_path: str = "") -> ToolExecutionResult:
    """
    Controls media playback.
    action: 'youtube', 'play_file'
    """
    act = action.lower().strip()
    if act in ("youtube", "video", "music"):
        return play_youtube_stream(query)

    elif act == "play_file":
        p = Path(file_path).expanduser().resolve()
        if not p.exists():
            return ToolExecutionResult(status="failed", message=f"Media file not found: {file_path}")
        os.system(f'start "" "{p}"' if sys.platform == "win32" else f'xdg-open "{p}"')
        return ToolExecutionResult(status="done", message=f"Opening media file: {p.name}, Sir.")

    return ToolExecutionResult(status="failed", message=f"Unknown media action: '{action}'")


TOOL_DEFINITION = {
    "name": "media_player",
    "description": "Plays YouTube videos, music streams, or opens local media files.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "Media action: 'youtube' or 'play_file'"
            },
            "query": {
                "type": "STRING",
                "description": "Song title or video search keywords when action is 'youtube'"
            },
            "file_path": {
                "type": "STRING",
                "description": "Local media path when action is 'play_file'"
            }
        },
        "required": ["action"]
    },
    "handler": media_player
}
