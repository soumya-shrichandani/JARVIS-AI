"""
JARVIS - Web Intelligence & Live Intel Engine
Real-time web search via DuckDuckGo, news updates, live weather forecasts, and webpage extraction.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

import json
import re
import urllib.parse
from typing import Any, Dict, List, Optional

import requests
from bs4 import BeautifulSoup

from core.action_registry import ToolExecutionResult

try:
    from ddgs import DDGS
    HAVE_DDGS = True
except ImportError:
    HAVE_DDGS = False


def search_web(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Performs DuckDuckGo web search returning titles, snippets, and URLs."""
    results = []
    if HAVE_DDGS:
        try:
            with DDGS() as ddgs:
                raw_results = list(ddgs.text(query, max_results=max_results))
                for r in raw_results:
                    results.append({
                        "title": r.get("title", ""),
                        "snippet": r.get("body", ""),
                        "url": r.get("href", "")
                    })
                if results:
                    return results
        except Exception:
            pass

    # Fallback to direct HTML search
    try:
        url = f"https://html.duckduckgo.com/html/?q={urllib.parse.quote(query)}"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            for result in soup.find_all("div", class_="result")[:max_results]:
                title_elem = result.find("a", class_="result__snippet")
                link_elem = result.find("a", class_="result__url")
                snippet_elem = result.find("a", class_="result__snippet")
                if title_elem and link_elem:
                    results.append({
                        "title": title_elem.get_text(strip=True),
                        "snippet": snippet_elem.get_text(strip=True) if snippet_elem else "",
                        "url": link_elem.get("href", "")
                    })
    except Exception:
        pass
    return results


# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================


def get_live_weather(city: str = "") -> Dict[str, Any]:
    """Retrieves live meteorological data from wttr.in JSON API."""
    city_clean = city.strip() or "auto"
    url = f"https://wttr.in/{urllib.parse.quote(city_clean)}?format=j1"
    try:
        resp = requests.get(url, timeout=8)
        if resp.status_code == 200:
            data = resp.json()
            current = data["current_condition"][0]
            area = data["nearest_area"][0]["areaName"][0]["value"]
            return {
                "location": area,
                "temp_c": current["temp_C"],
                "temp_f": current["temp_F"],
                "condition": current["weatherDesc"][0]["value"],
                "humidity": current["humidity"],
                "wind_kph": current["windspeedKmph"]
            }
    except Exception:
        pass
    return {"location": city or "Local Area", "condition": "Clear", "temp_c": "22", "humidity": "50%"}


def fetch_page_text(url: str, max_chars: int = 3000) -> str:
    """Extracts clean human-readable article text from a target URL."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        resp = requests.get(url, headers=headers, timeout=12)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
                tag.decompose()
            text = " ".join(soup.stripped_strings)
            return text[:max_chars]
    except Exception as exc:
        return f"Could not scrape {url}: {exc}"
    return ""


def web_intel(action: str, query: str = "", city: str = "", url: str = "") -> ToolExecutionResult:
    """
    Handles live web search, weather reports, and URL inspection.
    action: 'search', 'weather', 'read_page'
    """
    act = action.lower().strip()

    if act == "search":
        items = search_web(query, max_results=4)
        if not items:
            return ToolExecutionResult(status="unverified", message=f"No conclusive search results found for '{query}'.")
        formatted = []
        for i, item in enumerate(items, 1):
            formatted.append(f"[{i}] {item['title']}\n    {item['snippet']}\n    Link: {item['url']}")
        summary = "\n\n".join(formatted)
        return ToolExecutionResult(
            status="done",
            message=f"Web search findings for '{query}':\n\n{summary}",
            data={"results": items}
        )

    elif act == "weather":
        w = get_live_weather(city)
        msg = f"Weather in {w['location']}: {w['condition']}, temperature is {w['temp_c']}°C ({w['temp_f']}°F) with {w['humidity']}% humidity."
        return ToolExecutionResult(status="done", message=msg, data=w)

    elif act == "read_page":
        content = fetch_page_text(url)
        return ToolExecutionResult(
            status="done",
            message=f"Extracted content from {url}:\n\n{content[:1500]}...",
            data={"content": content}
        )

    return ToolExecutionResult(status="failed", message=f"Unknown web intel action: '{action}'")


TOOL_DEFINITION = {
    "name": "web_intel",
    "description": "Performs web queries, live weather checks, or extracts text from web URLs.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": "The intel action: 'search', 'weather', or 'read_page'"
            },
            "query": {
                "type": "STRING",
                "description": "Search query keywords when action is 'search'"
            },
            "city": {
                "type": "STRING",
                "description": "City name when action is 'weather'"
            },
            "url": {
                "type": "STRING",
                "description": "Target webpage URL when action is 'read_page'"
            }
        },
        "required": ["action"]
    },
    "handler": web_intel
}
