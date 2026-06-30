"""Google Places API service with knowledge-base fallback."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

import httpx

from app.config.settings import settings
from app.core.pipeline import PlaceCandidate
from app.services.knowledge_base import get_destination, resolve_destination


async def enrich_places(places: List[PlaceCandidate]) -> List[PlaceCandidate]:
    """Validate and enrich places with Google Places data when API key is set."""
    if not settings.google_maps_api_key:
        return places

    enriched: List[PlaceCandidate] = []
    async with httpx.AsyncClient(timeout=15.0) as client:
        for place in places:
            try:
                data = await _find_place(client, place.name, place.lat, place.lng)
                if data:
                    place.rating = data.get("rating", place.rating)
            except Exception:
                pass
            enriched.append(place)
    return enriched


async def discover_places(
    destination: str,
    preferences: Optional[List[str]] = None,
    k: int = 15,
) -> List[PlaceCandidate]:
    """Discover tourist attractions via Google Places Text Search."""
    if not settings.google_maps_api_key:
        return []

    prefs = preferences or []
    pref_text = " ".join(prefs) if prefs else "tourist"
    query = f"{pref_text} attractions in {destination}, India"
    lat, lng = await geocode_destination(destination)

    async with httpx.AsyncClient(timeout=20.0) as client:
        params = {
            "query": query,
            "key": settings.google_maps_api_key,
        }
        if lat and lng:
            params["location"] = f"{lat},{lng}"
            params["radius"] = "50000"

        response = await client.get(
            "https://maps.googleapis.com/maps/api/place/textsearch/json",
            params=params,
        )
        response.raise_for_status()
        results = response.json().get("results", [])

    candidates: List[PlaceCandidate] = []
    resolved = resolve_destination(destination)
    for idx, result in enumerate(results[:k]):
        location = result.get("geometry", {}).get("location", {})
        name = result.get("name", f"Attraction {idx + 1}")
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
        types = result.get("types", [])
        category = _infer_category(types)
        tags = _infer_tags(types, prefs)

        candidates.append(
            PlaceCandidate(
                id=f"places_{slug}_{idx}",
                name=name,
                city=resolved,
                category=category,
                lat=location.get("lat", lat or 20.5937),
                lng=location.get("lng", lng or 78.9629),
                rating=result.get("rating", 4.0),
                popularity=max(0.5, 1.0 - idx * 0.05),
                avg_cost_inr=500,
                duration_hours=2.0,
                tags=tags,
                recommendation_score=1.0 - idx * 0.05,
            )
        )
    return candidates


async def geocode_destination(destination: str) -> tuple[float, float]:
    """Geocode a destination name to lat/lng."""
    dest = get_destination(destination)
    if dest:
        return dest["lat"], dest["lng"]

    if not settings.google_maps_api_key:
        return get_city_coords(destination)

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            "https://maps.googleapis.com/maps/api/geocode/json",
            params={
                "address": f"{destination}, India",
                "key": settings.google_maps_api_key,
            },
        )
        response.raise_for_status()
        results = response.json().get("results", [])
        if results:
            loc = results[0]["geometry"]["location"]
            return loc["lat"], loc["lng"]
    return get_city_coords(destination)


async def _find_place(
    client: httpx.AsyncClient,
    name: str,
    lat: float,
    lng: float,
) -> Optional[Dict[str, Any]]:
    params = {
        "input": name,
        "inputtype": "textquery",
        "fields": "rating,formatted_address,opening_hours",
        "locationbias": f"circle:5000@{lat},{lng}",
        "key": settings.google_maps_api_key,
    }
    response = await client.get(
        "https://maps.googleapis.com/maps/api/place/findplacefromtext/json",
        params=params,
    )
    response.raise_for_status()
    candidates = response.json().get("candidates", [])
    return candidates[0] if candidates else None


def _infer_category(types: List[str]) -> str:
    mapping = {
        "museum": "museum",
        "park": "nature",
        "natural_feature": "nature",
        "beach": "beach",
        "hindu_temple": "temple",
        "mosque": "temple",
        "church": "temple",
        "restaurant": "food",
        "shopping_mall": "shopping",
        "amusement_park": "entertainment",
        "tourist_attraction": "attraction",
    }
    for t in types:
        if t in mapping:
            return mapping[t]
    return "attraction"


def _infer_tags(types: List[str], preferences: List[str]) -> List[str]:
    tags = list(preferences) if preferences else []
    type_tags = {
        "beach": "beaches",
        "park": "nature",
        "natural_feature": "nature",
        "hindu_temple": "spiritual",
        "mosque": "spiritual",
        "museum": "culture",
        "restaurant": "food",
        "shopping_mall": "shopping",
    }
    for t in types:
        if t in type_tags and type_tags[t] not in tags:
            tags.append(type_tags[t])
    if not tags:
        tags.append("culture")
    return tags


def get_city_coords(city: str) -> tuple[float, float]:
    dest = get_destination(city)
    if dest:
        return dest["lat"], dest["lng"]
    return 20.5937, 78.9629
