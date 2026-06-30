"""Google Directions API service with haversine fallback."""

from __future__ import annotations

from typing import Dict, List, Tuple

import httpx

from app.config.settings import settings
from app.core.pipeline import PlaceCandidate
from app.utils.geo import estimate_travel_minutes, haversine_km


async def get_distance_matrix(places: List[PlaceCandidate]) -> Dict[Tuple[str, str], dict]:
    """
    Return distance/duration between consecutive place pairs.
    Keys: (place_id_a, place_id_b) -> {distance_km, duration_min}
    """
    matrix: Dict[Tuple[str, str], dict] = {}

    if len(places) < 2:
        return matrix

    if settings.google_maps_api_key:
        try:
            return await _google_directions(places)
        except Exception:
            pass

    for i in range(len(places) - 1):
        a, b = places[i], places[i + 1]
        dist = haversine_km(a.lat, a.lng, b.lat, b.lng)
        matrix[(a.id, b.id)] = {
            "distance_km": round(dist, 2),
            "duration_min": estimate_travel_minutes(dist),
        }
    return matrix


async def _google_directions(places: List[PlaceCandidate]) -> Dict[Tuple[str, str], dict]:
    matrix: Dict[Tuple[str, str], dict] = {}
    async with httpx.AsyncClient(timeout=15.0) as client:
        for i in range(len(places) - 1):
            a, b = places[i], places[i + 1]
            params = {
                "origin": f"{a.lat},{a.lng}",
                "destination": f"{b.lat},{b.lng}",
                "mode": "driving",
                "key": settings.google_maps_api_key,
            }
            response = await client.get(
                "https://maps.googleapis.com/maps/api/directions/json",
                params=params,
            )
            response.raise_for_status()
            routes = response.json().get("routes", [])
            if routes:
                leg = routes[0]["legs"][0]
                matrix[(a.id, b.id)] = {
                    "distance_km": round(leg["distance"]["value"] / 1000, 2),
                    "duration_min": max(5, leg["duration"]["value"] // 60),
                }
            else:
                dist = haversine_km(a.lat, a.lng, b.lat, b.lng)
                matrix[(a.id, b.id)] = {
                    "distance_km": round(dist, 2),
                    "duration_min": estimate_travel_minutes(dist),
                }
    return matrix
