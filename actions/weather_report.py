"""
JARVIS - Live Weather Intelligence & Forecast Engine
Fetches real-time meteorological conditions and forecasts without browser clutter.

# =========================================================================================
# >> WATERMARK: Made by - Soumya shrichandani | JARVIS Autonomous System <<
# =========================================================================================
"""

from __future__ import annotations

from urllib.parse import quote_plus

import requests

from config import get_user_name
from core.action_registry import ToolExecutionResult


def _fetch_wttr(city: str) -> dict | None:
    """Fetches live weather JSON from wttr.in (auto-detects location if city is empty)."""
    query = quote_plus(city) if city else ""
    url = f"https://wttr.in/{query}?format=j1"
    resp = requests.get(url, timeout=6, headers={"User-Agent": "curl/8.0"})
    if resp.status_code == 200:
        return resp.json()
    return None


def _fetch_open_meteo(city: str) -> str | None:
    """Fallback weather lookup via Open-Meteo geocoding + forecast API."""
    if not city:
        return None
    geo = requests.get(
        f"https://geocoding-api.open-meteo.com/v1/search?name={quote_plus(city)}&count=1",
        timeout=5
    )
    if geo.status_code != 200:
        return None
    results = geo.json().get("results") or []
    if not results:
        return None
    loc = results[0]
    lat, lon = loc["latitude"], loc["longitude"]
    resolved_name = loc.get("name", city)

    wx = requests.get(
        f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}"
        "&current=temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m,weather_code"
        "&daily=temperature_2m_max,temperature_2m_min&timezone=auto&forecast_days=1",
        timeout=5
    )
    if wx.status_code != 200:
        return None
    data = wx.json()
    cur = data.get("current", {})
    daily = data.get("daily", {})
    temp = cur.get("temperature_2m", "?")
    feels = cur.get("apparent_temperature", temp)
    hum = cur.get("relative_humidity_2m", "?")
    wind = cur.get("wind_speed_10m", "?")
    hi = (daily.get("temperature_2m_max") or ["?"])[0]
    lo = (daily.get("temperature_2m_min") or ["?"])[0]
    return (
        f"In {resolved_name}, it's currently {temp}°C (feels like {feels}°C), "
        f"humidity {hum}%, wind {wind} km/h. Today's high is {hi}°C and low is {lo}°C."
    )


def weather_action(
    city: str = "",
    parameters: dict | None = None,
    **kwargs
) -> ToolExecutionResult:
    """Fetches and reports real-time weather for a city (or local IP location if omitted)."""
    if isinstance(city, dict):
        parameters = city
        city = ""
    if parameters and isinstance(parameters, dict):
        city = parameters.get("city", city) or ""

    city = str(city).strip()
    user = get_user_name()

    try:
        data = _fetch_wttr(city)
        if data and data.get("current_condition"):
            cur = data["current_condition"][0]
            area_info = (data.get("nearest_area") or [{}])[0]
            area_name = (area_info.get("areaName") or [{}])[0].get("value") or city or "your location"
            temp_c = cur.get("temp_C", "?")
            feels_c = cur.get("FeelsLikeC", temp_c)
            desc = (cur.get("weatherDesc") or [{}])[0].get("value", "Clear")
            humidity = cur.get("humidity", "?")
            wind_kmph = cur.get("windspeedKmph", "?")

            weather_days = data.get("weather") or []
            range_str = ""
            if weather_days:
                hi = weather_days[0].get("maxtempC", "?")
                lo = weather_days[0].get("mintempC", "?")
                range_str = f" High {hi}°C, low {lo}°C."

            msg = (
                f"{user}, in {area_name} it's currently {temp_c}°C ({desc}), "
                f"feels like {feels_c}°C, with {humidity}% humidity and {wind_kmph} km/h wind.{range_str}"
            )
            return ToolExecutionResult(status="done", message=msg, data={"city": area_name, "temp_c": temp_c})
    except Exception as exc:
        print(f"[Weather] wttr.in fallback triggered: {exc}")

    try:
        fallback_msg = _fetch_open_meteo(city)
        if fallback_msg:
            return ToolExecutionResult(status="done", message=f"{user}, {fallback_msg}")
    except Exception as exc:
        print(f"[Weather] open-meteo error: {exc}")

    return ToolExecutionResult(
        status="failed",
        message=f"Sorry {user}, I couldn't reach the weather service right now. Check your internet connection."
    )


TOOL = {
    "name": "weather_report",
    "description": "Gets live weather conditions, temperature, humidity, wind, and forecast for any city (or current location if city is omitted).",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "city": {
                "type": "STRING",
                "description": "City name (optional; leave empty for current location)"
            }
        },
        "required": []
    },
    "handler": weather_action,
}

TOOL_DEFINITION = TOOL
