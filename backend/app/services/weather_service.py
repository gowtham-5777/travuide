"""OpenWeather API service with seasonal fallback."""

from __future__ import annotations

from typing import Dict, List

import httpx

from app.config.settings import settings
from app.services.places_service import get_city_coords


SEASONAL_DEFAULTS = {
    "Goa": ["Sunny, 32°C — great for beaches", "Partly cloudy, 30°C", "Light rain possible, 29°C"],
    "Hyderabad": ["Pleasant, 28°C", "Warm, 32°C", "Clear skies, 30°C"],
    "Bangalore": ["Mild, 26°C — perfect outdoors", "Partly cloudy, 25°C", "Light drizzle, 24°C"],
    "Delhi": ["Clear, 30°C", "Hazy, 33°C — carry water", "Pleasant evening, 28°C"],
    "Jaipur": ["Sunny, 34°C — visit forts early", "Warm, 32°C", "Clear, 30°C"],
}


async def get_forecast(destination: str, days: int) -> Dict[str, str]:
    """Return per-day weather summary keyed as day1, day2, ..."""
    if settings.openweather_api_key:
        try:
            return await _fetch_openweather(destination, days)
        except Exception:
            pass
    return _fallback_forecast(destination, days)


async def _fetch_openweather(destination: str, days: int) -> Dict[str, str]:
    lat, lng = get_city_coords(destination)
    params = {
        "lat": lat,
        "lon": lng,
        "appid": settings.openweather_api_key,
        "units": "metric",
        "cnt": min(days, 5) * 8,
    }
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            "https://api.openweathermap.org/data/2.5/forecast",
            params=params,
        )
        response.raise_for_status()
        data = response.json()

    forecasts: Dict[str, str] = {}
    daily_temps: Dict[int, List[float]] = {}
    daily_desc: Dict[int, List[str]] = {}

    for item in data.get("list", []):
        day_idx = len(daily_temps)
        if day_idx >= days:
            break
        temp = item["main"]["temp"]
        desc = item["weather"][0]["description"]
        daily_temps.setdefault(day_idx, []).append(temp)
        daily_desc.setdefault(day_idx, []).append(desc)

    for i in range(days):
        temps = daily_temps.get(i, [28])
        descs = daily_desc.get(i, ["clear sky"])
        avg = sum(temps) / len(temps)
        forecasts[f"day{i + 1}"] = f"{descs[0].capitalize()}, {avg:.0f}°C"

    return forecasts


def _fallback_forecast(destination: str, days: int) -> Dict[str, str]:
    defaults = SEASONAL_DEFAULTS.get(destination, ["Pleasant, 28°C"] * 3)
    return {f"day{i + 1}": defaults[i % len(defaults)] for i in range(days)}


def weather_suitability(forecast: Dict[str, str], places: list) -> Dict[str, float]:
    """Assign weather suitability scores to places."""
    rain_keywords = ["rain", "drizzle", "storm", "thunder"]
    scores: Dict[str, float] = {}
    avg_suitability = 1.0
    for day_weather in forecast.values():
        if any(kw in day_weather.lower() for kw in rain_keywords):
            avg_suitability = 0.7
            break

    for place in places:
        pid = place.id if hasattr(place, "id") else place["id"]
        category = place.category if hasattr(place, "category") else place.get("category", "")
        if "rain" in str(forecast).lower() and category == "beach":
            scores[pid] = 0.5
        else:
            scores[pid] = avg_suitability
    return scores
