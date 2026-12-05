"""
JARVIS - Acoustic & Video Media Synthesizer
Instant YouTube video/song resolution & auto-play + local media file playback.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import os
import re
import sys
import webbrowser
from pathlib import Path
from urllib.parse import quote_plus

import requests

from config import get_user_name
from core.action_registry import ToolExecutionResult

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def _resolve_first_youtube_video(query: str) -> tuple[str | None, str | None]:
    """Scrapes YouTube search HTML for the top non-Shorts video URL and title."""
    search_url = f"https://www.youtube.com/results?search_query={quote_plus(query)}&sp=EgIQAQ%3D%3D"
    try:
        resp = requests.get(search_url, headers=_HEADERS, timeout=6)
        if resp.status_code != 200:
            return None, None
        html = resp.text
        video_ids = re.findall(r'"videoId":"([A-Za-z0-9_-]{11})"', html)
        seen = set()
        for vid in video_ids:
            if vid in seen:
                continue
            seen.add(vid)
            if f"/shorts/{vid}" in html:
                continue
            return f"https://www.youtube.com/watch?v={vid}&autoplay=1", query
    except Exception as exc:
        print(f"[MediaPlayer] Fast YouTube scrape failed: {exc}")
    return None, None


def play_youtube_stream(query: str) -> ToolExecutionResult:
    """Resolves the top YouTube video/song and opens it directly to play."""
    user = get_user_name()
    clean_query = re.sub(r"\s+on\s+youtube$", "", query.strip(), flags=re.IGNORECASE).strip()
    if not clean_query:
        return ToolExecutionResult(status="failed", message="Tell me which song or video to play.")

    # 1. Fast direct HTML videoId resolution (~0.4s)
    url, title = _resolve_first_youtube_video(clean_query)
    if url:
        webbrowser.open(url)
        return ToolExecutionResult(
            status="done",
            message=f"Playing '{clean_query}' on YouTube, {user}.",
            data={"title": title or clean_query, "url": url}
        )

    # 2. Fallback via yt-dlp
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
                yt_url = entry.get("webpage_url") or entry.get("url")
                yt_title = entry.get("title", clean_query)
                if yt_url:
                    webbrowser.open(yt_url)
                    return ToolExecutionResult(
                        status="done",
                        message=f"Playing '{yt_title}' on YouTube, {user}.",
                        data={"title": yt_title, "url": yt_url}
                    )
    except Exception:
        pass

    # 3. Last resort: search page
    search_url = f"https://www.youtube.com/results?search_query={quote_plus(clean_query)}"
    webbrowser.open(search_url)
    return ToolExecutionResult(
        status="unverified",
        message=f"Couldn't auto-resolve the direct stream, so I opened YouTube search for '{clean_query}', {user}."
    )


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def media_player(action: str = "youtube", query: str = "", file_path: str = "") -> ToolExecutionResult:
    """
    Controls media playback.
    action: 'youtube', 'play_file'
    """
    act = action.lower().strip()
    user = get_user_name()
    if act in ("youtube", "video", "music", "song", "play"):
        return play_youtube_stream(query)

    elif act == "play_file":
        p = Path(file_path).expanduser().resolve()
        if not p.exists():
            return ToolExecutionResult(status="failed", message=f"Media file not found: {file_path}")
        os.system(f'start "" "{p}"' if sys.platform == "win32" else f'xdg-open "{p}"')
        return ToolExecutionResult(status="done", message=f"Opening {p.name}, {user}.")

    return ToolExecutionResult(status="failed", message=f"Unknown media action: '{action}'")


TOOL_DEFINITION = {
    "name": "media_player",
    "description": "Directly plays YouTube songs/videos (auto-opens the top matching video) or opens local media files.",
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
